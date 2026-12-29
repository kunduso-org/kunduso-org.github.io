#!/usr/bin/env python3
"""Generate a published Jekyll post from a ready draft folder.

Workflow 2 of the authoring pipeline (draft -> post generator). It consumes the
draft-file contract written by Workflow 1 (``_scripts/scaffold_draft.py``):
``_drafts-source/<NN-slug>/blog.md`` with YAML front matter (``slug``,
``categories``, ``tags``, ``date``), a body that starts with the ``# <Title>``
H1, then a ``![feature image](NN-image-0.png)`` line, then prose, with images
colocated as ``NN-image-k.<ext>``.

The logic is deliberately free of any GitHub-event dependency so it can be run
and unit tested locally against a draft folder path. Two callables carry the
contract:

* ``check_readiness(draft_dir)`` -> structured dict ``{ready, missing}``.
* ``generate_post(draft_dir, ...)`` -> structured dict ``{action, post_path,
  url, image, tags, ...}``.

``run(draft_dir, ...)`` combines them: it refuses to generate an unready draft
and returns ``{ready: False, missing: [...]}`` so the workflow can comment and
exit green.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

# Reuse Workflow 1's slug and skeleton logic so the two stay in sync.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scaffold_draft import render_skeleton, slugify  # noqa: E402

# Repo root = parent of this _scripts/ directory.
REPO_ROOT = Path(__file__).resolve().parent.parent

DRAFTS_DIR_NAME = "_drafts-source"
POSTS_DIR_NAME = "_posts"
IMAGES_DIR_NAME = "assets/images"

_NN_PREFIX = re.compile(r"^(\d+)-")
_H1 = re.compile(r"^#\s+(.*)$", re.M)
# The excerpt separator from _config.yml. Everything before it is the excerpt.
_EXCERPT_MARKER = "<!--more-->"
# Body lines that are not "prose" and should be skipped when locating the
# first real intro paragraph: headings, image-only lines, and HTML comments.
_HEADING_LINE = re.compile(r"^\s*#")
_IMAGE_ONLY_LINE = re.compile(r"^\s*!\[[^\]]*\]\([^)]*\)\s*$")
_HTML_COMMENT_LINE = re.compile(r"^\s*<!--.*-->\s*$")
# A markdown image whose URL is a bare "NN-image-k.<ext>" filename.
_IMG_REF = re.compile(r"\((\d+-image-\d+\.\w+)\)")
# Absolute links to the old WordPress domain -> root-relative.
_INTERNAL_LINK = re.compile(r"https?://skundunotes\.com(/\d{4}/\d{2}/\d{2}/[^)\s]*)")
# GitHub Actions expression syntax that Liquid must not evaluate.
_GHA_EXPR = "${{"
_FENCE = re.compile(r"^\s*(```|~~~)")


# --------------------------------------------------------------------------- #
# Front-matter parsing
# --------------------------------------------------------------------------- #
def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def split_front_matter(text: str) -> tuple[str, str]:
    """Split ``---`` fenced YAML front matter from the body."""
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if match:
        return match.group(1), match.group(2)
    return "", text


def parse_front_matter(fm_text: str) -> dict:
    """Parse the limited front-matter shape this pipeline writes and reads.

    Handles scalar ``key: value`` entries and simple block lists::

        categories:
          - "AWS"

    That is all the scaffold emits and all a generated post carries, so a
    targeted parser keeps this script dependency-free (no PyYAML).
    """
    data: dict = {}
    key = None
    for raw in fm_text.split("\n"):
        if not raw.strip():
            continue
        item = re.match(r"^\s*-\s*(.*)$", raw)
        if item and key is not None:
            if not isinstance(data.get(key), list):
                data[key] = []
            data[key].append(_unquote(item.group(1)))
            continue
        scalar = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", raw)
        if scalar:
            key = scalar.group(1)
            rest = scalar.group(2).strip()
            data[key] = _unquote(rest) if rest else ""
    return data


def _as_list(value) -> list[str]:
    if value is None or value == "":
        return []
    if isinstance(value, list):
        return [v for v in value if v]
    return [value]


# --------------------------------------------------------------------------- #
# Draft folder helpers
# --------------------------------------------------------------------------- #
def _folder_nn(folder_name: str) -> str:
    match = _NN_PREFIX.match(folder_name)
    return match.group(1) if match else ""


def _scaffold_stub(nn: str) -> str:
    """Reconstruct Workflow 1's starter paragraph for this NN.

    Derived from ``render_skeleton`` rather than hard-coded, so if Workflow 1
    changes the stub wording this readiness check follows automatically.
    """
    skeleton_body = render_skeleton(title="", nn=int(nn) if nn else 0)
    for para in skeleton_body.split("\n\n"):
        if para.strip().startswith("Write the post body here."):
            return para.strip()
    return ""


def _feature_file(draft_dir: Path, nn: str):
    """Return the on-disk feature image (``NN-image-0.*``) or None."""
    matches = sorted(draft_dir.glob(f"{nn}-image-0.*"))
    return matches[0] if matches else None


def _strip_feature_line(body: str, nn: str) -> tuple[str, str]:
    """Remove the feature-image line from the body.

    Returns ``(body_without_feature, referenced_filename)``. The filename is
    taken from the markdown line when present, else from the on-disk file.
    """
    pattern = re.compile(
        r"^[ \t]*!\[[^\]]*\]\(\s*(" + re.escape(nn) + r"-image-0\.\w+)\s*\)[ \t]*$\n?",
        re.M,
    )
    referenced = ""
    match = pattern.search(body)
    if match:
        referenced = match.group(1)
        body = pattern.sub("", body, count=1)
    return body, referenced


# --------------------------------------------------------------------------- #
# Body transformations
# --------------------------------------------------------------------------- #
def place_excerpt_marker(body: str) -> str:
    """Position the ``<!--more-->`` excerpt marker after the intro paragraph.

    If the body already carries an author-placed marker anywhere, it is left
    untouched. Otherwise a marker is inserted on its own line (blank line before
    and after) immediately after the first prose paragraph -- the first
    contiguous block of non-blank text, skipping leading headings, image-only
    lines, and HTML comments so the marker lands after real intro text. When no
    prose paragraph exists the body is returned unchanged.
    """
    if _EXCERPT_MARKER in body:
        return body

    lines = body.split("\n")
    n = len(lines)
    i = 0
    while i < n:
        if lines[i].strip() == "":
            i += 1
            continue
        start = i
        while i < n and lines[i].strip() != "":
            i += 1
        end = i  # exclusive index of the blank line (or end of body)
        paragraph = lines[start:end]
        is_prose = any(
            not (
                _HEADING_LINE.match(line)
                or _IMAGE_ONLY_LINE.match(line)
                or _HTML_COMMENT_LINE.match(line)
            )
            for line in paragraph
        )
        if is_prose:
            insert = ["", _EXCERPT_MARKER]
            if end >= n:
                insert.append("")
            return "\n".join(lines[:end] + insert + lines[end:])

    return body


def rewrite_image_refs(body: str, nn: str, year: str, month: str, folder_name: str) -> str:
    """Rewrite bare ``NN-image-k.<ext>`` body refs to the assets path."""
    base = f"/{IMAGES_DIR_NAME}/{year}/{month}/{folder_name}"

    def repl(match: re.Match) -> str:
        return f"({base}/{match.group(1)})"

    return _IMG_REF.sub(repl, body)


def rewrite_internal_links(body: str) -> str:
    """Rewrite absolute skundunotes.com post links to root-relative."""
    return _INTERNAL_LINK.sub(lambda m: m.group(1), body)


def _wrap_segment(seg: str) -> str:
    """Wrap fenced blocks and paragraphs that contain ``${{`` in raw tags."""
    lines = seg.split("\n")
    out: list[str] = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        if _FENCE.match(line):
            marker = line.lstrip()[:3]
            block = [line]
            i += 1
            while i < n:
                block.append(lines[i])
                closed = lines[i].lstrip().startswith(marker)
                i += 1
                if closed:
                    break
            block_text = "\n".join(block)
            if _GHA_EXPR in block_text:
                out.extend(["{% raw %}", block_text, "{% endraw %}"])
            else:
                out.append(block_text)
        elif line.strip() == "":
            out.append(line)
            i += 1
        else:
            para = [line]
            i += 1
            while i < n and lines[i].strip() != "" and not _FENCE.match(lines[i]):
                para.append(lines[i])
                i += 1
            para_text = "\n".join(para)
            if _GHA_EXPR in para_text:
                out.append("{% raw %}" + para_text + "{% endraw %}")
            else:
                out.append(para_text)
    return "\n".join(out)


def guard_raw(body: str) -> str:
    """Wrap body regions containing ``${{...}}`` in ``{% raw %}`` blocks.

    Content already inside an existing ``{% raw %}...{% endraw %}`` block is
    left untouched (no double wrapping).
    """
    parts = re.split(r"(\{%\s*raw\s*%\}.*?\{%\s*endraw\s*%\})", body, flags=re.S)
    out = []
    for idx, part in enumerate(parts):
        out.append(part if idx % 2 == 1 else _wrap_segment(part))
    return "".join(out)


# --------------------------------------------------------------------------- #
# Date handling
# --------------------------------------------------------------------------- #
def _parse_declared_date(value: str, default: datetime) -> datetime:
    """Parse the optional draft ``date``; fall back to ``default`` (run date)."""
    value = (value or "").strip()
    if not value:
        return default
    day = re.match(r"(\d{4})-(\d{2})-(\d{2})", value)
    if not day:
        return default
    year, month, dom = (int(x) for x in day.groups())
    tm = re.search(r"(\d{2}):(\d{2})(?::(\d{2}))?", value)
    if tm:
        hour, minute, sec = int(tm.group(1)), int(tm.group(2)), int(tm.group(3) or 0)
    else:
        hour, minute, sec = default.hour, default.minute, default.second
    return datetime(year, month, dom, hour, minute, sec, tzinfo=timezone.utc)


def _fmt_date(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S +0000")


# --------------------------------------------------------------------------- #
# Front-matter rendering
# --------------------------------------------------------------------------- #
def _yaml_list(key: str, items: list[str]) -> list[str]:
    if not items:
        return [f"{key}:"]
    lines = [f"{key}:"]
    lines.extend(f'  - "{item}"' for item in items)
    return lines


def _render_front_matter(title, date_str, categories, tags, image, source,
                         last_modified_at=None) -> str:
    lines = ["---", f'title: "{title}"', f"date: {date_str}"]
    if last_modified_at:
        lines.append(f"last_modified_at: {last_modified_at}")
    lines.extend(_yaml_list("categories", categories))
    lines.extend(_yaml_list("tags", tags))
    lines.append(f"image: {image}")
    lines.append(f"source: {source}")
    lines.append("---")
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# Existing-post lookup (traceability)
# --------------------------------------------------------------------------- #
def find_existing_post(source: str, repo_root: Path):
    """Find a published post whose front-matter ``source:`` equals ``source``.

    Returns ``(path, existing_date_str)`` or ``(None, None)``.
    """
    posts_root = repo_root / POSTS_DIR_NAME
    if not posts_root.is_dir():
        return None, None
    for path in sorted(posts_root.rglob("*.md")):
        fm_text, _ = split_front_matter(path.read_text(encoding="utf-8"))
        fm = parse_front_matter(fm_text)
        if fm.get("source") == source:
            return path, fm.get("date", "")
    return None, None


# --------------------------------------------------------------------------- #
# Readiness
# --------------------------------------------------------------------------- #
def check_readiness(draft_dir) -> dict:
    """Verify a draft carries real content beyond the scaffold skeleton.

    Returns ``{"ready": bool, "missing": [str, ...]}``.
    """
    draft_dir = Path(draft_dir)
    folder_name = draft_dir.name
    nn = _folder_nn(folder_name)
    blog_md = draft_dir / "blog.md"

    missing: list[str] = []
    if not blog_md.is_file():
        return {"ready": False, "missing": ["blog.md (the draft file is absent)"]}

    fm_text, body = split_front_matter(blog_md.read_text(encoding="utf-8"))
    fm = parse_front_matter(fm_text)

    if not _as_list(fm.get("categories")):
        missing.append("categories (front matter is empty)")
    if not _as_list(fm.get("tags")):
        missing.append("tags (front matter is empty)")

    # Real prose = body minus the H1, the feature-image line, the scaffold stub
    # paragraph, and the <!--more--> excerpt marker.
    remainder = _H1.sub("", body, count=1)
    remainder, _ = _strip_feature_line(remainder, nn)
    stub = _scaffold_stub(nn)
    if stub:
        remainder = remainder.replace(stub, "")
    remainder = remainder.replace("<!--more-->", "")
    if not remainder.strip():
        missing.append("body prose (the draft still has only the starter text)")

    if _feature_file(draft_dir, nn) is None:
        missing.append(f"feature image file ({nn}-image-0.*)")

    return {"ready": not missing, "missing": missing}


# --------------------------------------------------------------------------- #
# Generation
# --------------------------------------------------------------------------- #
def generate_post(draft_dir, repo_root: Path = REPO_ROOT, today: datetime = None) -> dict:
    """Generate (or update) the published post for one ready draft folder.

    Returns a structured result dict: ``action`` ("new"|"update"),
    ``post_path``, ``url``, ``image``, ``title``, ``tags``, ``date``.
    """
    draft_dir = Path(draft_dir)
    repo_root = Path(repo_root)
    today = today or datetime.now(timezone.utc)

    folder_name = draft_dir.name
    nn = _folder_nn(folder_name)
    fm_text, body = split_front_matter((draft_dir / "blog.md").read_text(encoding="utf-8"))
    fm = parse_front_matter(fm_text)

    # Title from the first H1; strip it from the body.
    h1 = _H1.search(body)
    title = h1.group(1).strip() if h1 else folder_name
    body = _H1.sub("", body, count=1)

    # URL slug: front-matter slug if set, else slugify(title). Never the folder.
    slug = fm.get("slug", "").strip() or slugify(title)

    # Traceability: an existing post with this source means UPDATE.
    existing_path, existing_date = find_existing_post(folder_name, repo_root)
    action = "update" if existing_path else "new"

    # A single date drives filename, folder, and URL. On update, preserve the
    # published post's original date and stamp last_modified_at with today.
    if action == "update":
        pub_dt = _parse_declared_date(existing_date, today)
        last_modified = _fmt_date(today)
    else:
        pub_dt = _parse_declared_date(fm.get("date", ""), today)
        last_modified = None

    year = f"{pub_dt.year:04d}"
    month = f"{pub_dt.month:02d}"
    day = f"{pub_dt.day:02d}"

    # Feature image -> front matter image: path; remove the line from the body.
    body, _referenced = _strip_feature_line(body, nn)
    # Position the excerpt marker after the first intro paragraph (respecting
    # any author-placed marker) now that the feature image line is gone.
    body = place_excerpt_marker(body)
    feature = _feature_file(draft_dir, nn)
    feature_name = feature.name if feature else _referenced or f"{nn}-image-0.png"
    image_path = f"/{IMAGES_DIR_NAME}/{year}/{month}/{folder_name}/{feature_name}"

    # Body rewrites.
    body = rewrite_image_refs(body, nn, year, month, folder_name)
    body = rewrite_internal_links(body)
    body = guard_raw(body)
    body = body.strip("\n") + "\n"

    categories = _as_list(fm.get("categories"))
    tags = _as_list(fm.get("tags"))

    # Resolve the post path.
    if action == "update":
        post_path = existing_path
        date_str = existing_date or _fmt_date(pub_dt)
    else:
        post_dir = repo_root / POSTS_DIR_NAME / year / month
        post_path = post_dir / f"{year}-{month}-{day}-{slug}.md"
        date_str = _fmt_date(pub_dt)

    front_matter = _render_front_matter(
        title=title,
        date_str=date_str,
        categories=categories,
        tags=tags,
        image=image_path,
        source=folder_name,
        last_modified_at=last_modified,
    )
    post_path.parent.mkdir(parents=True, exist_ok=True)
    post_path.write_text(f"{front_matter}\n\n{body}", encoding="utf-8")

    # Copy every colocated image into the assets path.
    assets_dir = repo_root / IMAGES_DIR_NAME / year / month / folder_name
    assets_dir.mkdir(parents=True, exist_ok=True)
    for img in sorted(draft_dir.glob(f"{nn}-image-*.*")):
        shutil.copy2(img, assets_dir / img.name)

    url = f"/{year}/{month}/{day}/{slug}/"
    return {
        "action": action,
        "post_path": str(post_path.relative_to(repo_root)),
        "url": url,
        "image": image_path,
        "title": title,
        "tags": tags,
        "date": date_str,
    }


def run(draft_dir, repo_root: Path = REPO_ROOT, today: datetime = None) -> dict:
    """Gate on readiness, then generate.

    Returns ``{ready: False, missing: [...]}`` when the draft is not ready
    (no post written), or the readiness result merged with the generation
    result when it is.
    """
    readiness = check_readiness(draft_dir)
    if not readiness["ready"]:
        return readiness
    result = generate_post(draft_dir, repo_root=repo_root, today=today)
    result["ready"] = True
    result["missing"] = []
    return result


def _main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Generate a post from a ready draft folder.")
    parser.add_argument("draft_dir", help="Path to _drafts-source/<NN-slug>/")
    parser.add_argument("--repo-root", default=str(REPO_ROOT), help="Repo root (default: inferred).")
    parser.add_argument("--check-only", action="store_true", help="Only run the readiness check.")
    args = parser.parse_args(argv)

    if args.check_only:
        result = check_readiness(args.draft_dir)
    else:
        result = run(args.draft_dir, repo_root=Path(args.repo_root))

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
