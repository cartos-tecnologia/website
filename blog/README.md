# Blog

Posts are Markdown files in `blog/posts/<slug>.md`. GitHub Actions builds the
site artifact on every push to `main` and deploys it to GitHub Pages; the
existing pages stay plain static HTML.

## Writing a post

Create `blog/posts/<slug>.md`. The slug is the file name without `.md` and must
use lowercase letters, digits and hyphens (`a-z`, `0-9`, `-`); it becomes the
post URL `https://cartos.tec.br/blog/<slug>/`.

```markdown
---
title: Título do post
description: Uma frase que resume o post; vira a meta description e o resumo no feed.
date: 2026-12-23
author: Cartos Tecnologia
---

Texto do post em Markdown.

## Um subtítulo

Parágrafo, lista, tabela, citação, código e imagem em Markdown são suportados.
```

Frontmatter fields:

- `title` (required): post title, used in the H1, the `<title>` and the feed.
- `description` (required): one-sentence summary, used as meta description, card
  excerpt and feed summary.
- `date` (required): publication date, `YYYY-MM-DD`. Posts are ordered by date,
  newest first.
- `author` (optional): shown next to the date on the post page.

Missing or invalid fields fail the build with an error naming the file.

## What the build does

`python3 tools/build_blog.py --out _site` (requires `Markdown==3.7`, see
`tools/requirements.txt`):

- copies the static site (`*.html`, `styles.css`, `assets/`, `produtos/`,
  `CNAME`) into `_site` and adds `.nojekyll`;
- injects the `Blog` nav entry (header and footer) right after `Produtos` on
  every company page;
- renders each post to `_site/blog/<slug>/index.html` with the company header
  and footer, the post H1, the date, the body and a link back to the blog;
- writes the blog index at `_site/blog/index.html` (newest first; shows a plain
  message when there are no posts);
- writes the Atom feed `_site/blog/feed.xml` and the site-wide
  `_site/sitemap.xml`;
- replaces the `<!-- blog:latest -->` marker in `index.html` (between Produtos
  and the final CTA) with a `Blog.` section listing the 3 newest posts and a
  `Ver todos os posts` link; when there are no posts the marker is removed and
  the landing stays as it is.

## Preview locally

```sh
python3 -m venv .venv && .venv/bin/pip install -r tools/requirements.txt
.venv/bin/python tools/build_blog.py --out _site
python3 -m http.server 8000 --directory _site
```

Keep `_site` out of commits (it is a build artifact).
