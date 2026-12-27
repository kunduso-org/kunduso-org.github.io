---
layout: default
title: All Posts
permalink: /posts/
---

# All Posts

<ul class="post-list">
{% for post in site.posts %}
{% include post-card.html post=post %}
{% endfor %}
</ul>