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

GitHub Pages serves `main` at `https://cartos.tec.br` (`CNAME`, HTTPS
enforced) since 2026-12-23; source branch is `main`. `carto-ai` is kept as a
reference/archive branch (not served, no separate hosting); Carto gets its own
product page on the company site.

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
they land (no visible placeholders): phone/address, legal identity (razão
social, CNPJ, endereço), founding/team facts. Blog section pending operator
decisions (issue #19).
