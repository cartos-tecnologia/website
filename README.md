# site-cartografo


Landing page for Carto, a product that maps healthcare across municipalities and regions of Brazil.

Audience: Organizações Sociais de Saúde, public health officials, private healthcare institutions — anyone who needs an overview of a municipality or region.

## Stack

- Plain HTML + CSS, no build step
- Index page has a tiny inline scroll-spy script for the nav highlight; the demo card swap is CSS-only and works with JS disabled
- Content in Brazilian Portuguese (pt-BR)

## Pages

- `index.html`: product landing page, with a static map demo of Itirapina, SP
- `contact.html`: contact page with email contact block (mailto link)

## Structure

```
index.html          landing page
contact.html        contact page
styles.css          global styles
assets/
  carto-tokens.css  Carto brand tokens v2.6.0 (colors, fonts, scale, sharp 2px radius)
  carto-logo-horizontal.svg  header/footer logo lockup
  map-itirapina.svg regional map demo
  sp-locator.svg    São Paulo locator inset
  favicon.svg
  apple-touch-icon-180.png
  og-image.png      Open Graph image 1200x630
  hero-process.svg  hero process diagram 480x420
  preco-diag-capa.png      #preco page card: Itirapina diagnóstico cover (page 1, 900x1272)
  preco-diag-secao.png     #preco page card: Itirapina diagnóstico p8 (mortalidade, 900x1272)
  preco-metodologia.png    #preco page card: Itirapina Metodologia p5 (conferências, 900x1272)
  sources/sus.png, sinan.png, datasus.png, ibge.png, cnes.png  grayed logo marquee under the hero (72px tall, 2x of 32px display)
```

The `preco-*.png` cards are rendered at 150 dpi from
`../cartografo/maps/itirapina/report/itirapina-diagnostico.pdf` and
`itirapina-metodologia.pdf` (pdftoppm, resized to 900px wide).

Map assets come from the IBGE Malhas API. Details in `assets/README.md`.

## Development

Open `index.html` directly, or serve the directory:

```sh
python3 -m http.server 8000
```

## Mockup notes

- The map demo is static. It has no live data or interactivity.
- The report preview uses real Itirapina data: SINASC/SINAN/DATASUS (2014–2026) and IBGE.
- The report card is a three-section deck (each section plus its sources view), swapped with CSS-only radio inputs; no JS. Folder tabs on the card top switch sections. One `Solicitar orçamento` CTA sits below the deck, outside the mock document.
- `contact.html` has no form: contact is by e-mail (`mailto:` link).
- `contato@cartografo.com.br` is a placeholder address.
- Archivo (text), Newsreader (display) and JetBrains Mono (data/labels) load from Google Fonts, with system fallbacks.
- Visual identity follows the Carto brand kit v2.6.0 ("Atlântico e Argila"); tokens are copied to `assets/carto-tokens.css`. v2.6.0: sharp 2px radii, type-led hero, logo-marquee sources strip, `#preco` 42px value line.
