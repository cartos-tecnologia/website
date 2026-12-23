#!/usr/bin/env python3
"""Build the Cartos Tecnologia site artifact with the markdown blog.

Usage: python3 tools/build_blog.py [--out _site]

The static site (plain HTML + CSS) stays the source of truth for the existing
pages. This script copies them into the output directory, adds the Blog nav
entry, renders `blog/posts/<slug>.md` into clean-URL pages
(`blog/<slug>/index.html`), writes the blog index, the Atom feed and the
site-wide sitemap, and injects the landing "latest posts" section when there is
at least one post.

Requires: Python 3 stdlib + Markdown (see tools/requirements.txt).
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import re
import shutil
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

try:
    import markdown
except ImportError:  # pragma: no cover - dependency error path
    sys.exit("error: Python package 'markdown' is required (pip install -r tools/requirements.txt)")

SITE_URL = "https://cartos.tec.br"
SITE_NAME = "Cartos Tecnologia"
OG_IMAGE = "https://cartos.tec.br/assets/og-image-cartos.png"
FEED_HREF = f"{SITE_URL}/blog/feed.xml"
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

ROOT = Path(__file__).resolve().parent.parent

# Directories/files of the repo root that do not belong in the artifact.
EXCLUDE = {
    ".git",
    ".github",
    ".gitignore",
    "tools",
    "lead",
    "assistants",
    "README.md",
    "blog/posts",
    "blog/README.md",
}
# Top-level entries copied from the repo root (everything else is excluded).
STATIC_FILES = ["index.html", "produtos.html", "sobre.html", "contato.html", "styles.css", "CNAME"]
STATIC_DIRS = ["assets", "produtos"]
HTML_PAGES = ["index.html", "produtos.html", "sobre.html", "contato.html", "produtos/carto-ai.html"]
PAGE_CURRENT = {
    "index.html": "inicio",
    "produtos.html": "produtos",
    "produtos/carto-ai.html": "produtos",
    "sobre.html": "sobre",
    "contato.html": "contato",
}

MONTHS_PT = [
    "janeiro",
    "fevereiro",
    "março",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
]

# Draft copy for the blog pages (pending operator approval).
BLOG_META_DESCRIPTION = (
    "Artigos da Cartos sobre consultoria de dados, automação de processos, "
    "IA aplicada e treinamento em IA."
)
BLOG_LEAD = "Textos da Cartos sobre dados, automação e IA aplicada."
BLOG_EMPTY_MESSAGE = "Ainda não há posts publicados."
LANDING_HEADING = "Blog."
LANDING_ALL_LINK = "Ver todos os posts"
POST_BACK_LINK = "Voltar para o blog"

FONTS_HTML = (
    '  <link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '  <link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600'
    "&family=JetBrains+Mono:wght@400;500"
    "&family=Newsreader:ital,opsz,wght@0,6..72,400..600;1,6..72,400..500&display=swap"
    '" rel="stylesheet">\n'
)


class BuildError(Exception):
    pass


def pt_date(d: dt.date) -> str:
    return f"{d.day} de {MONTHS_PT[d.month - 1]} de {d.year}"


def iso_date(d: dt.date) -> str:
    return d.strftime("%Y-%m-%dT00:00:00Z")


# ---- markdown posts -------------------------------------------------------


def parse_frontmatter(text: str, path: Path) -> tuple[dict, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise BuildError(f"{path}: missing frontmatter (file must start with '---')")
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        raise BuildError(f"{path}: unterminated frontmatter (missing closing '---')")
    meta: dict[str, str] = {}
    for raw in lines[1:end]:
        line = raw.strip()
        if not line:
            continue
        if ":" not in line:
            raise BuildError(f"{path}: invalid frontmatter line (expected 'key: value'): {raw!r}")
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key not in {"title", "description", "date", "author"}:
            raise BuildError(f"{path}: unknown frontmatter field {key!r}")
        meta[key] = value
    body = "\n".join(lines[end + 1 :]).strip() + "\n"
    for required in ("title", "description", "date"):
        if not meta.get(required):
            raise BuildError(f"{path}: missing required frontmatter field {required!r}")
    try:
        meta_date = dt.date.fromisoformat(meta["date"])
    except ValueError as exc:
        raise BuildError(f"{path}: invalid date {meta['date']!r} (expected YYYY-MM-DD)") from exc
    slug = path.stem
    if not SLUG_RE.match(slug):
        raise BuildError(f"{path}: invalid slug {slug!r} (use lowercase a-z, 0-9 and hyphens)")
    return {**meta, "date_obj": meta_date, "slug": slug, "source": path}, body


def load_posts(root: Path) -> list[dict]:
    posts_dir = root / "blog" / "posts"
    if not posts_dir.is_dir():
        raise BuildError(f"{posts_dir}: posts directory not found")
    posts = []
    md = markdown.Markdown(extensions=["extra", "sane_lists"])
    for path in sorted(posts_dir.glob("*.md")):
        meta, body = parse_frontmatter(path.read_text(encoding="utf-8"), path)
        md.reset()
        html_body = md.convert(body)
        assets_dir = posts_dir / meta["slug"]
        html_body = process_post_images(html_body, assets_dir, path)
        posts.append(
            {**meta, "html": html_body, "assets": assets_dir if assets_dir.is_dir() else None}
        )
    posts.sort(key=lambda p: (p["date_obj"], p["slug"]), reverse=True)
    return posts


IMG_TAG_RE = re.compile(r"<img\b([^>]*?)/?>", re.S)
ATTR_RE = re.compile(r'([a-zA-Z_:][-a-zA-Z0-9_:.]*)\s*=\s*"([^"]*)"')
LOCAL_SKIP_PREFIXES = ("http://", "https://", "//", "data:", "/")


def read_image_size(path: Path) -> tuple[int, int]:
    """Return (width, height) for a local post image (svg, png, jpeg, gif)."""
    suffix = path.suffix.lower()
    if suffix == ".svg":
        text = path.read_text(encoding="utf-8")
        if re.search(r"<script\b", text, re.I):
            raise BuildError(f"{path}: SVG must not contain scripts")
        if re.search(r"(?:xlink:)?href\s*=\s*['\"]\s*(?:https?:)?//", text, re.I):
            raise BuildError(f"{path}: SVG must be standalone (no external href references)")
        try:
            root = ET.fromstring(text)
        except ET.ParseError as exc:
            raise BuildError(f"{path}: SVG is not well-formed XML: {exc}") from exc

        def num(value: str | None) -> float | None:
            if not value:
                return None
            m = re.fullmatch(r"\s*([0-9]+(?:\.[0-9]+)?)\s*(?:px)?\s*", value)
            return float(m.group(1)) if m else None

        w = num(root.get("width"))
        h = num(root.get("height"))
        if w and h:
            return max(1, round(w)), max(1, round(h))
        view_box = root.get("viewBox")
        if view_box:
            parts = re.split(r"[\s,]+", view_box.strip())
            if len(parts) == 4:
                try:
                    vw, vh = float(parts[2]), float(parts[3])
                except ValueError:
                    vw = vh = 0.0
                if vw > 0 and vh > 0:
                    return max(1, round(vw)), max(1, round(vh))
        raise BuildError(f"{path}: SVG needs numeric width/height or viewBox for layout stability")
    data = path.read_bytes()
    if suffix == ".png":
        if data[:8] != b"\x89PNG\r\n\x1a\n" or len(data) < 24:
            raise BuildError(f"{path}: invalid PNG file")
        w, h = struct.unpack(">II", data[16:24])
        return w, h
    if suffix in (".jpg", ".jpeg"):
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", data[i + 5 : i + 9])
                return w, h
            if marker in (0xD8, 0xD9):
                i += 2
                continue
            seg_len = struct.unpack(">H", data[i + 2 : i + 4])[0]
            i += 2 + seg_len
        raise BuildError(f"{path}: could not read JPEG dimensions")
    if suffix == ".gif" and data[:6] in (b"GIF87a", b"GIF89a"):
        w, h = struct.unpack("<HH", data[6:10])
        return w, h
    raise BuildError(f"{path}: unsupported image type (use svg, png, jpg or gif)")


def process_post_images(html_body: str, assets_dir: Path, post_path: Path) -> str:
    """Validate local post images, inject width/height and turn captions into figures."""
    tokens: dict[str, dict] = {}

    def repl(match: re.Match) -> str:
        raw_attrs = match.group(1)
        attrs = {k: html.unescape(v) for k, v in ATTR_RE.findall(raw_attrs)}
        src = attrs.get("src", "")
        alt = attrs.get("alt", "")
        title = attrs.get("title", "")
        size: tuple[int, int] | None = None
        local = bool(src) and not src.startswith(LOCAL_SKIP_PREFIXES)
        if local:
            if not assets_dir.is_dir():
                raise BuildError(
                    f"{post_path}: image {src!r} referenced but "
                    f"{assets_dir.name}/ asset directory is missing"
                )
            candidate = (assets_dir / src).resolve()
            if not candidate.is_relative_to(assets_dir.resolve()) or not candidate.is_file():
                raise BuildError(f"{post_path}: image {src!r} not found in {assets_dir.name}/")
            if not alt.strip():
                raise BuildError(f"{post_path}: image {src!r} needs alt text in markdown")
            size = read_image_size(candidate)
        parts = [f'src="{html.escape(src)}"', f'alt="{html.escape(alt)}"']
        if size:
            parts += [f'width="{size[0]}"', f'height="{size[1]}"']
        img = "<img " + " ".join(parts) + ">"
        img_title = img[:-1] + f' title="{html.escape(title)}">' if title else img
        token = f"\x00IMG{len(tokens)}\x00"
        tokens[token] = {"img": img, "img_title": img_title, "caption": title}
        return token

    out = IMG_TAG_RE.sub(repl, html_body)
    for token, info in tokens.items():
        replacement = info["img_title"]
        if info["caption"]:
            figure = (
                f'<figure class="post-figure">{info["img"]}'
                f'<figcaption>{html.escape(info["caption"])}</figcaption></figure>'
            )
            pattern = re.compile(r"<p>\s*" + re.escape(token) + r"\s*</p>")
            out, count = pattern.subn(lambda _m: figure, out, count=1)
            if count:
                continue
        out = out.replace(token, replacement)
    return out


# ---- shell (company header/footer reused from index.html) -----------------


def extract_shell(root: Path) -> tuple[str, str]:
    src = (root / "index.html").read_text(encoding="utf-8")
    header = re.search(r"  <header class=\"site-header\">.*?</header>", src, re.S)
    footer = re.search(r"  <footer class=\"site-footer\">.*?</footer>", src, re.S)
    if not header or not footer:
        raise BuildError("index.html: company header/footer not found")
    return header.group(0), footer.group(0)


def rewrite_part(part: str, prefix: str) -> str:
    for name in ("index.html", "produtos.html", "sobre.html", "contato.html", "produtos/carto-ai.html"):
        part = part.replace(f'href="{name}"', f'href="{prefix}{name}"')
    part = part.replace('src="assets/', f'src="{prefix}assets/')
    part = part.replace('href="assets/', f'href="{prefix}assets/')
    return part


def inject_nav(part: str, prefix: str) -> str:
    """Insert the Blog nav item right after Produtos (header or footer nav)."""
    pattern = re.compile(
        r'(?P<indent>[ \t]*)<li><a href="' + re.escape(prefix) + r'produtos\.html"[^>]*>Produtos</a></li>\n'
    )
    match = pattern.search(part)
    if not match:
        return part
    indent = match.group("indent")
    item = f'{indent}<li><a href="{prefix}blog/">Blog</a></li>\n'
    return part[: match.end()] + item + part[match.end() :]


def make_header_footer(shell: tuple[str, str], prefix: str, current: str) -> tuple[str, str]:
    header, footer = shell
    header = inject_nav(rewrite_part(header, prefix), prefix)
    footer = inject_nav(rewrite_part(footer, prefix), prefix)
    # aria-current only in the header nav, on exactly one entry.
    header = header.replace(' aria-current="page"', "")
    targets = {
        "inicio": "index.html",
        "produtos": "produtos.html",
        "sobre": "sobre.html",
        "contato": "contato.html",
        "blog": "blog/",
    }
    if current:
        anchor = f'<a href="{prefix}{targets[current]}">'
        if anchor not in header:
            raise BuildError(f"header nav entry not found for {current!r}")
        header = header.replace(anchor, f'<a href="{prefix}{targets[current]}" aria-current="page">', 1)
    return header, footer


def render_page(
    *,
    shell: tuple[str, str],
    prefix: str,
    current: str,
    title: str,
    description: str,
    og_type: str,
    og_url: str,
    main_html: str,
    og_title: str | None = None,
) -> str:
    header, footer = make_header_footer(shell, prefix, current)
    og_title = og_title or title
    esc = html.escape
    head = (
        "<!doctype html>\n"
        '<html lang="pt-BR">\n'
        "<head>\n"
        '  <meta charset="utf-8">\n'
        '  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"  <title>{esc(title)}</title>\n"
        f'  <meta name="description" content="{esc(description)}">\n'
        f'  <meta property="og:type" content="{esc(og_type)}">\n'
        f'  <meta property="og:site_name" content="{SITE_NAME}">\n'
        '  <meta property="og:locale" content="pt_BR">\n'
        f'  <meta property="og:title" content="{esc(og_title)}">\n'
        f'  <meta property="og:description" content="{esc(description)}">\n'
        f'  <meta property="og:url" content="{esc(og_url)}">\n'
        f'  <link rel="canonical" href="{esc(og_url)}">\n'
        f'  <meta property="og:image" content="{OG_IMAGE}">\n'
        '  <meta property="og:image:width" content="1200">\n'
        '  <meta property="og:image:height" content="630">\n'
        f'  <meta property="og:image:alt" content="{esc(og_title)}">\n'
        '  <meta name="twitter:card" content="summary_large_image">\n'
        f'  <meta name="twitter:title" content="{esc(og_title)}">\n'
        f'  <meta name="twitter:description" content="{esc(description)}">\n'
        f'  <meta name="twitter:image" content="{OG_IMAGE}">\n'
        f'  <meta name="twitter:image:alt" content="{esc(og_title)}">\n'
        f'  <link rel="icon" href="{prefix}assets/cartos-favicon.svg" type="image/svg+xml">\n'
        f'  <link rel="icon" type="image/png" sizes="16x16" href="{prefix}assets/cartos-favicon-16.png">\n'
        f'  <link rel="icon" type="image/png" sizes="32x32" href="{prefix}assets/cartos-favicon-32.png">\n'
        f'  <link rel="icon" type="image/png" sizes="48x48" href="{prefix}assets/cartos-favicon-48.png">\n'
        f'  <link rel="apple-touch-icon" href="{prefix}assets/cartos-apple-touch-icon-180.png">\n'
        + FONTS_HTML
        + f'  <link rel="stylesheet" href="{prefix}assets/cartos-tokens.css">\n'
        f'  <link rel="stylesheet" href="{prefix}styles.css">\n'
        f'  <link rel="alternate" type="application/atom+xml" title="Blog da {SITE_NAME}" '
        f'href="{prefix}blog/feed.xml">\n'
        "</head>\n"
        '<body>\n'
        '  <a class="skip-link" href="#conteudo">Pular para o conteúdo</a>\n\n'
        f"{header}\n\n"
        f"{main_html}\n\n"
        f"{footer}\n"
        "</body>\n"
        "</html>\n"
    )
    return head


# ---- page bodies ----------------------------------------------------------


def post_card(post: dict, href: str, title_tag: str) -> str:
    title = html.escape(post["title"])
    desc = html.escape(post["description"])
    date = post["date_obj"]
    return (
        '          <article class="card card--post">\n'
        f'            <p class="post-date"><time datetime="{date.isoformat()}">{pt_date(date)}</time></p>\n'
        f'            <{title_tag} class="card__title"><a href="{href}">{title}</a></{title_tag}>\n'
        f'            <p class="card__body">{desc}</p>\n'
        "          </article>"
    )


def render_post_main(post: dict) -> str:
    title = html.escape(post["title"])
    date = post["date_obj"]
    author = post.get("author")
    meta = f'<time datetime="{date.isoformat()}">{pt_date(date)}</time>'
    if author:
        meta += f' <span class="post-author">{html.escape(author)}</span>'
    return (
        '  <main id="conteudo">\n'
        '    <article class="post">\n'
        '      <div class="container">\n'
        '        <header class="post-header">\n'
        f'          <h1 class="post-title">{title}</h1>\n'
        f'          <p class="post-date">{meta}</p>\n'
        "        </header>\n"
        f'        <div class="post-body">\n{post["html"]}        </div>\n'
        '        <p class="post-back"><a class="text-link" href="../">'
        f'<span aria-hidden="true">←</span> {POST_BACK_LINK}</a></p>\n'
        "      </div>\n"
        "    </article>\n"
        "  </main>"
    )


def render_blog_index_main(posts: list[dict]) -> str:
    parts = [
        "  <main id=\"conteudo\">",
        '    <section class="hero" aria-labelledby="titulo">',
        '      <div class="container hero-grid">',
        '        <h1 class="hero-title" id="titulo">Blog.</h1>',
        f'        <p class="lead">{html.escape(BLOG_LEAD)}</p>',
        "      </div>",
        "    </section>",
        "",
        '    <section class="section section--alt" aria-labelledby="posts">',
        '      <div class="container">',
        '        <h2 class="visually-hidden" id="posts">Posts</h2>',
    ]
    if posts:
        cards = "\n".join(post_card(p, f'{p["slug"]}/', "h2") for p in posts)
        parts.append('        <div class="card-grid">')
        parts.append(cards)
        parts.append("        </div>")
    else:
        parts.append(f'        <p class="post-empty">{html.escape(BLOG_EMPTY_MESSAGE)}</p>')
    parts += ["      </div>", "    </section>", "  </main>"]
    return "\n".join(parts)


def render_latest_section(posts: list[dict]) -> str:
    cards = "\n".join(post_card(p, f'blog/{p["slug"]}/', "h3") for p in posts[:3])
    return (
        '    <section class="section section--alt" aria-labelledby="blog">\n'
        '      <div class="container">\n'
        '        <div class="section-head">\n'
        f'          <h2 class="section-title" id="blog">{html.escape(LANDING_HEADING)}</h2>\n'
        "        </div>\n\n"
        '        <div class="card-grid">\n'
        f"{cards}\n"
        "        </div>\n\n"
        '        <p class="post-more"><a class="text-link" href="blog/">'
        f'{html.escape(LANDING_ALL_LINK)} <span aria-hidden="true">→</span></a></p>\n'
        "      </div>\n"
        "    </section>"
    )


# ---- feed / sitemap -------------------------------------------------------


def render_feed(posts: list[dict]) -> str:
    if posts:
        updated = iso_date(posts[0]["date_obj"])
    else:
        updated = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        '<feed xmlns="http://www.w3.org/2005/Atom">',
        f"  <title>{html.escape('Blog | ' + SITE_NAME)}</title>",
        f"  <id>{SITE_URL}/blog/</id>",
        f'  <link rel="self" type="application/atom+xml" href="{FEED_HREF}"/>',
        f'  <link rel="alternate" type="text/html" href="{SITE_URL}/blog/"/>',
        f"  <updated>{updated}</updated>",
        f"  <author><name>{html.escape(SITE_NAME)}</name></author>",
    ]
    for post in posts:
        url = f'{SITE_URL}/blog/{post["slug"]}/'
        lines += [
            "  <entry>",
            f'    <title>{html.escape(post["title"])}</title>',
            f"    <id>{url}</id>",
            f'    <link rel="alternate" type="text/html" href="{url}"/>',
            f"    <published>{iso_date(post['date_obj'])}</published>",
            f"    <updated>{iso_date(post['date_obj'])}</updated>",
            f'    <summary>{html.escape(post["description"])}</summary>',
            "  </entry>",
        ]
    lines.append("</feed>")
    return "\n".join(lines) + "\n"


def render_sitemap(posts: list[dict]) -> str:
    urls = [
        f"{SITE_URL}/",
        f"{SITE_URL}/produtos.html",
        f"{SITE_URL}/sobre.html",
        f"{SITE_URL}/contato.html",
        f"{SITE_URL}/produtos/carto-ai.html",
        f"{SITE_URL}/blog/",
    ] + [f'{SITE_URL}/blog/{p["slug"]}/' for p in posts]
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for url in urls:
        lines.append(f"  <url><loc>{url}</loc></url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def validate_xml(text: str, label: str) -> None:
    try:
        ET.fromstring(text)
    except ET.ParseError as exc:  # pragma: no cover - defensive
        raise BuildError(f"{label}: generated XML is not well-formed: {exc}") from exc


# ---- build ----------------------------------------------------------------


def copy_static(root: Path, out: Path) -> None:
    for name in STATIC_FILES:
        src = root / name
        if not src.is_file():
            raise BuildError(f"{src}: static file missing")
        shutil.copy2(src, out / name)
    for name in STATIC_DIRS:
        src = root / name
        if not src.is_dir():
            raise BuildError(f"{src}: static directory missing")
        shutil.copytree(src, out / name)
    (out / ".nojekyll").write_text("", encoding="utf-8")


def process_static_pages(out: Path, shell: tuple[str, str], posts: list[dict]) -> None:
    for page in HTML_PAGES:
        path = out / page
        text = path.read_text(encoding="utf-8")
        prefix = "../" if page.startswith("produtos/") else ""
        header, footer = make_header_footer(shell, prefix, PAGE_CURRENT[page])
        text = re.sub(r"  <header class=\"site-header\">.*?</header>", lambda _: header, text, count=1, flags=re.S)
        text = re.sub(r"  <footer class=\"site-footer\">.*?</footer>", lambda _: footer, text, count=1, flags=re.S)
        if page == "index.html":
            marker = "    <!-- blog:latest -->\n\n"
            if marker not in text:
                raise BuildError("index.html: blog marker <!-- blog:latest --> not found")
            replacement = render_latest_section(posts) + "\n\n" if posts else ""
            text = text.replace(marker, replacement, 1)
        path.write_text(text, encoding="utf-8")


def build(root: Path, out: Path) -> None:
    posts = load_posts(root)
    shell = extract_shell(root)

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    copy_static(root, out)
    process_static_pages(out, shell, posts)

    blog_dir = out / "blog"
    blog_dir.mkdir()

    # Blog index.
    (blog_dir / "index.html").write_text(
        render_page(
            shell=shell,
            prefix="../",
            current="blog",
            title=f"Blog | {SITE_NAME}",
            description=BLOG_META_DESCRIPTION,
            og_type="website",
            og_url=f"{SITE_URL}/blog/",
            main_html=render_blog_index_main(posts),
        ),
        encoding="utf-8",
    )

    # Post pages.
    for post in posts:
        post_dir = blog_dir / post["slug"]
        post_dir.mkdir()
        if post["assets"]:
            shutil.copytree(post["assets"], post_dir, dirs_exist_ok=True)
        (post_dir / "index.html").write_text(
            render_page(
                shell=shell,
                prefix="../../",
                current="blog",
                title=f'{post["title"]} | Blog | {SITE_NAME}',
                description=post["description"],
                og_type="article",
                og_url=f'{SITE_URL}/blog/{post["slug"]}/',
                og_title=post["title"],
                main_html=render_post_main(post),
            ),
            encoding="utf-8",
        )

    feed = render_feed(posts)
    validate_xml(feed, "feed.xml")
    (blog_dir / "feed.xml").write_text(feed, encoding="utf-8")

    sitemap = render_sitemap(posts)
    validate_xml(sitemap, "sitemap.xml")
    (out / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    print(f"built {out}: {len(posts)} post(s)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default="_site", help="output directory (default: _site)")
    parser.add_argument("--root", default=str(ROOT), help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    out = Path(args.out)
    if not out.is_absolute():
        out = Path(args.root) / out
    try:
        build(Path(args.root), out)
    except BuildError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
