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

GitHub Pages serves `main` at `cartos.tec.br` (`CNAME`). Until the company site
ships, Pages source points to `carto-ai` so the old site stays live; it moves
back to `main` when the company site is published. `carto-ai` is kept as a
reference/archive branch (no separate hosting); Carto AI gets its own page on
the company site.

## Status

Repo migrated 2026-12-23: Carto AI site moved to `carto-ai`, `main` cleaned for
the company website.

Company site scaffold on `main` (plain static HTML + CSS, no build step, no
JS): `index.html`, `produtos.html`, `produtos/carto-ai.html`,
`quem-somos.html`, `contato.html`, shared `styles.css`, brand tokens in
`assets/cartos-tokens.css`. Public copy, Cartos lockup/favicon/OG and
contact/legal data are explicit placeholders pending operator and branding
inputs; Pages source stays on `carto-ai` until the site ships.
