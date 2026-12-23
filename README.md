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

Company site on `main` (plain static HTML + CSS, no build step, no JS):
`index.html`, `produtos.html`, `produtos/carto-ai.html`, `sobre.html`,
`contato.html`, shared `styles.css`. Brand assets (Cartos lockup, favicons,
OG image) and tokens come from the Carto branding kit v3.0.1
(`cartos-tecnologia/branding`); company copy follows
`copy/company-positioning.md` v0.2 (approved). Still placeholders pending
operator/branding inputs: contact e-mail/phone/address/social, legal identity
(razão social, CNPJ, endereço), founding/team facts, meta descriptions without
a deck line, and the Carto product page body. Pages source stays on `carto-ai`
until the site ships and DNS is ready.
