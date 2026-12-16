# assets

Map assets generated from the IBGE Malhas API v3, fetched on 2026-12-16.

- `map-itirapina.svg`: São Paulo municipality mesh, cropped around Itirapina (IBGE code `3523602`). Itirapina is highlighted. City labels and the Itirapina pill are drawn inside the SVG so they stay aligned with the geometry when the image is cropped by `object-fit`.
- `sp-locator.svg`: full São Paulo state silhouette with Itirapina highlighted, used as the locator inset.

Source:

```sh
curl 'https://servicodados.ibge.gov.br/api/v3/malhas/estados/35?formato=image/svg+xml&qualidade=intermediaria&intrarregiao=municipio'
```

Municipality code verified with:

```sh
curl 'https://servicodados.ibge.gov.br/api/v1/localidades/municipios'
```

Boundaries are IBGE data. The map is static in this mockup.
