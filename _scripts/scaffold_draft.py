#!/usr/bin/env python3
"""Scaffold a new blog draft from issue-form inputs.

Workflow 1 of the authoring pipeline (issue -> draft scaffold). This module is
the entry point only: it computes the next blog index (NN) and writes the
shared draft-file skeleton that the separate draft-to-post generator (Workflow
2) later consumes. It does NOT do draft-to-post generation, image copying,
reference rewriting, or tag suggestion.

The logic is deliberately free of any GitHub-event dependency so it can be unit
tested locally: pass title / slug / categories / tags as plain inputs. The NN
computation and the skeleton rendering are exposed as standalone callables.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# Repo root = parent of this _scripts/ directory.
REPO_ROOT = Path(__file__).resolve().parent.parent

DRAFTS_DIR_NAME = "_drafts-source"
IMAGES_DIR_NAME = "assets/images"

# Leading "NN-" prefix on a per-post folder name, e.g. "124-deploy-node-js".
_NN_PREFIX = re.compile(r"^(\d+)-")


def slugify(text: str) -> str:
    """Turn a working title into a URL/folder-safe slug.

    Lowercase, non-alphanumeric runs collapse to single hyphens, and leading or
    trailing hyphens are trimmed.
    """
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def _indexed_folder_names(repo_root: Path) -> list[str]:
    """Collect every folder name that could carry a leading NN- blog index.

    The blog index for existing content is encoded as the leading "NN-" prefix
    on per-post image folders under assets/images/YYYY/MM/<NN-slug>/, plus any
    folders already created under _drafts-source/.
    """
    names: list[str] = []

    images_root = repo_root / IMAGES_DIR_NAME
    if images_root.is_dir():
        # assets/images/YYYY/MM/<folder>
        for year in images_root.iterdir():
            if not year.is_dir():
                continue
            for month in year.iterdir():
                if not month.is_dir():
                    continue
                for post in month.iterdir():
                    if post.is_dir():
                        names.append(post.name)

    drafts_root = repo_root / DRAFTS_DIR_NAME
    if drafts_root.is_dir():
        for draft in drafts_root.iterdir():
            if draft.is_dir():
                names.append(draft.name)

    return names


def max_existing_index(repo_root: Path = REPO_ROOT) -> int:
    """Return the highest blog index found in the repo, or 0 if none."""
    highest = 0
    for name in _indexed_folder_names(repo_root):
        match = _NN_PREFIX.match(name)
        if match:
            highest = max(highest, int(match.group(1)))
    return highest


def compute_next_index(repo_root: Path = REPO_ROOT) -> int:
    """Next blog index = (max existing blog index) + 1."""
    return max_existing_index(repo_root) + 1


def _as_list(value) -> list[str]:
    """Normalize categories/tags input into a clean list of strings.

    Accepts a list already, or a comma/newline-separated string (as it would
    arrive from an issue-form textarea/input).
    """
    if value is None:
        return []
    if isinstance(value, str):
        parts = re.split(r"[,\n]", value)
    else:
        parts = list(value)
    return [p.strip() for p in parts if p and p.strip()]


def _yaml_list(key: str, items: list[str]) -> str:
    """Render a YAML list block, or an empty key when there are no items."""
    if not items:
        return f"{key}:"
    lines = [f"{key}:"]
    for item in items:
        lines.append(f'  - "{item}"')
    return "\n".join(lines)


def render_skeleton(title: str, nn: int, categories=None, tags=None,
                    slug: str = "", date: str = "") -> str:
    """Render the shared draft-file contract for blog.md.

    Front matter holds only what automation cannot derive (slug, categories,
    tags, date). The body starts with the H1 working title (the title source
    for Workflow 2, which strips it), then a feature-image placeholder using
    the real computed NN, then a short prose stub.
    """
    categories = _as_list(categories)
    tags = _as_list(tags)

    front_matter = "\n".join([
        "---",
        f"slug: {slug}".rstrip(),
        _yaml_list("categories", categories),
        _yaml_list("tags", tags),
        f"date: {date}".rstrip(),
        "---",
    ])

    body = "\n".join([
        f"# {title}",
        "",
        f"![feature image]({nn}-image-0.png)",
        "",
        "<!--more-->",
        "",
        (
            "Write the post body here. Colocate images in this folder named "
            f"`{nn}-image-0.png` (feature) through `{nn}-image-k.png` (body), "
            "and reference them by filename only."
        ),
        "",
    ])

    return f"{front_matter}\n\n{body}"


def write_draft(title: str, categories=None, tags=None, slug_override: str = "",
                front_matter_slug: str = "", date: str = "",
                repo_root: Path = REPO_ROOT) -> tuple[Path, str, int]:
    """Create _drafts-source/<NN-slug>/blog.md and return (path, branch, nn).

    The folder/branch slug is the slug override if given, else slugify(title).
    The optional front_matter_slug is the final URL slug written into the front
    matter; it is normally left blank so it defaults to the folder slug later.
    """
    nn = compute_next_index(repo_root)
    folder_slug = slugify(slug_override) if slug_override.strip() else slugify(title)
    branch = f"{nn}-{folder_slug}"

    draft_dir = repo_root / DRAFTS_DIR_NAME / branch
    draft_dir.mkdir(parents=True, exist_ok=True)

    content = render_skeleton(
        title=title,
        nn=nn,
        categories=categories,
        tags=tags,
        slug=front_matter_slug,
        date=date,
    )
    blog_md = draft_dir / "blog.md"
    blog_md.write_text(content, encoding="utf-8")

    return blog_md, branch, nn


def _main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Scaffold a new blog draft.")
    parser.add_argument("--title", required=True, help="Working title (H1).")
    parser.add_argument("--slug", default="", help="Optional slug override for the folder/branch.")
    parser.add_argument("--categories", default="", help="Comma or newline separated categories.")
    parser.add_argument("--tags", default="", help="Comma or newline separated tags.")
    parser.add_argument("--date", default="", help="Optional publish date.")
    args = parser.parse_args(argv)

    blog_md, branch, nn = write_draft(
        title=args.title,
        slug_override=args.slug,
        categories=args.categories,
        tags=args.tags,
        date=args.date,
    )
    # Emit values the workflow needs on stdout (GITHUB_OUTPUT-friendly).
    print(f"nn={nn}")
    print(f"branch={branch}")
    print(f"path={blog_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
