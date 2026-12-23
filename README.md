# website

Public website repo for **Cartos Tecnologia** (`cartos.tec.br`, CNAME + GitHub Pages).

Cartos Tecnologia is a Brazilian data consulting firm: data organization and
migration/modernization (spreadsheets → proper databases) and corporate
training on AI applications. Public copy is in Brazilian Portuguese (pt-BR).

## Branches

- `main` — Cartos Tecnologia company website.
- `carto-ai` — Carto product site (healthcare diagnostics landing page),
  previously on `main`. Site files, assets and history live there.

## Hosting

GitHub Pages serves the built site at `https://cartos.tec.br` (`CNAME`, HTTPS
enforced). Pages source is **GitHub Actions**: `.github/workflows/pages.yml`
runs `tools/build_blog.py` and deploys the `_site` artifact (no generated HTML
committed; `main` source branch is not served directly). `carto-ai` is kept as
a reference/archive branch (not served).

## Status

Repo migrated 2026-12-23: Carto AI site moved to `carto-ai`, `main` cleaned for
the company website.

Company site on `main` (plain static HTML + CSS, no build step, no JS):
`index.html`, `produtos.html`, `produtos/carto-ai.html`, `sobre.html`,
`contato.html`, shared `styles.css`. Brand assets (Cartos lockup, favicons,
OG images) and tokens come from the Carto branding kit v3.0.5
(`cartos-tecnologia/branding`); company copy follows
`copy/company-positioning.md` v0.6 (approved); `produtos/carto-ai.html`
adapts the archived `carto-ai` site (locked `copy/positioning-copy.md`, scoped
`assets/carto-ai.css`, Carto product OG `assets/og-image-carto.png`). Contact
e-mail is `contato@cartos.tec.br` (mailto, no form) and LinkedIn
`https://www.linkedin.com/company/cartos-tecnologia/` is the only social link.
Pending inputs are tracked in issue #18 and hidden from the live pages until
they land (no visible placeholders): legal identity (razão social, CNPJ,
endereço) and founding/team facts; phone/address ruled out of the site.

## Blog

Markdown posts in `blog/posts/<slug>.md` (frontmatter `title`, `description`,
`date`, optional `author`); authoring guide in `blog/README.md`.
`tools/build_blog.py` (Python stdlib + pinned `Markdown==3.7`) renders them to
clean URLs `https://cartos.tec.br/blog/<slug>/`, generates `blog/index.html`,
`blog/feed.xml` (Atom), `sitemap.xml`, the Blog nav entry and the landing
"latest 3" section (hidden when there are no posts). Blog index/empty-state
copy is a draft pending approval (issue #19).
