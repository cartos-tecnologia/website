# site-cartografo

Landing page for Cartógrafo, a product that maps healthcare across municipalities and regions of Brazil.

Audience: Organizações Sociais de Saúde, public health officials, private healthcare institutions — anyone who needs an overview of a municipality or region.

## Stack

- Plain HTML + CSS, no build step
- Index page has a tiny inline scroll-spy script for the nav highlight; the demo card swap is CSS-only and works with JS disabled
- Content in Brazilian Portuguese (pt-BR)

## Pages

- `index.html`: product landing page, with a static map demo of Itirapina, SP
- `contact.html`: contact form mockup

## Structure

```
index.html          landing page
contact.html        contact page
styles.css          global styles
assets/
  map-itirapina.svg regional map demo
  sp-locator.svg    São Paulo locator inset
  favicon.svg
  sources/          institution logos (sus, sinan, datasus, ibge, cnes) for the sources marquee
```

Map assets come from the IBGE Malhas API. Details in `assets/README.md`.

## Development

Open `index.html` directly, or serve the directory:

```sh
python3 -m http.server 8000
```

## Mockup notes

- The map demo is static. It has no live data or interactivity.
- The report preview uses real Itirapina data: SINASC/SINAN/DATASUS (2014–2026) and IBGE.
- The report card is a three-section deck (each section plus its sources view), swapped with CSS-only radio inputs; no JS. Folder tabs on the card top switch sections.
- The contact form has no backend yet. Its action is `#`.
- `contato@cartografo.com.br` is a placeholder address.
- IBM Plex Sans and IBM Plex Serif load from Google Fonts, with system fallbacks.
