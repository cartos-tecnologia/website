# assets

## Cartos company brand (branding repo, kit v3.0.1, commit `c8a475b`)

- `cartos-logo-horizontal.svg`, `cartos-favicon.svg`,
  `cartos-favicon-simplified.svg`, `cartos-favicon-16.png`,
  `cartos-favicon-32.png`, `cartos-favicon-48.png`,
  `cartos-apple-touch-icon-180.png`: Cartos Tecnologia lockup and icons.
- `og-image-cartos.png` / `og-image-cartos.svg`: company Open Graph image
  (1200x630).
- `cartos-tokens.css`: brand tokens (`--cg-*`), copied verbatim from the kit.

## Carto product page (archived `carto-ai` branch)

Used only by `produtos/carto-ai.html`; styles live in `carto-ai.css` (product
rules namespaced under `.carto`, i.e. the product page `<main class="carto">`).

- `carto-ai.css`: product-page styles extracted from the archived branch
  `styles.css` (company header/footer/base rules excluded).
- `og-image-carto.png`: Carto product Open Graph image (1200x630), used by
  `produtos/carto-ai.html`.
- `hero-process.svg`: process diagram 480x420, shown in `#como-funciona`.
- `map-itirapina.svg`: São Paulo municipality mesh, cropped around Itirapina
  (IBGE code `3523602`). Itirapina is highlighted. City labels and the Itirapina
  pill are drawn inside the SVG so they stay aligned with the geometry when the
  image is cropped by `object-fit`.
- `sp-locator.svg`: full São Paulo state silhouette with Itirapina highlighted,
  used as the locator inset.
- `preco-diag-capa.png`: `#preco` page card, Itirapina diagnóstico cover p1
  (900x1272).
- `preco-diag-secao.png`: `#preco` page card, Itirapina diagnóstico p8
  (mortalidade, 900x1272).
- `preco-metodologia.png`: `#preco` page card, Itirapina Metodologia p5
  (conferências, 900x1272).
- `sources/sus.png`, `sinan.png`, `datasus.png`, `ibge.png`, `cnes.png`:
  grayed source-logo marquee under the hero (72px tall, 2x of 32px display).

The `preco-*.png` cards were rendered at 150 dpi from the Itirapina PDFs in the
product repo (`cartografo/maps/itirapina/report/itirapina-diagnostico.pdf` and
`itirapina-metodologia.pdf`, `pdftoppm`, resized to 900px wide). The source
logos are institution marks (SUS, SINAN, Meu SUS Digital/DATASUS, IBGE, CNES)
used as a source strip.

Map assets generated from the IBGE Malhas API v3, fetched on 2026-12-16.

Source:

```sh
curl 'https://servicodados.ibge.gov.br/api/v3/malhas/estados/35?formato=image/svg+xml&qualidade=intermediaria&intrarregiao=municipio'
```

Municipality code verified with:

```sh
curl 'https://servicodados.ibge.gov.br/api/v1/localidades/municipios'
```

Boundaries are IBGE data. The map is static in the demo card.
