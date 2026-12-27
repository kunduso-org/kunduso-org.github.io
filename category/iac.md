---
layout: default
title: IaC
permalink: /category/iac/
---

<h1>IaC</h1>

<ul class="post-list">
{% for post in site.categories["IaC"] %}
{% include post-card.html post=post %}
{% endfor %}
</ul>
