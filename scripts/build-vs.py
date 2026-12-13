#!/usr/bin/env python3
"""Comparison pages /vs/ (SEO 13.12, owner: honest pages on public facts).
Source texts: content/vs/*.md (copied from the meta repo docs/marketing/seo/vs, checked by the SEO session).
Writes vs/, en/vs/, pl/vs/ pages in the doc-page frame; build-story.py restyle_pages() then adds the header and footer.
sitemap_blocks() is used by build-en-pages.py. Pipeline: build-en-pages.py && build-vs.py && build-story.py"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "content" / "vs"
ORIGIN = "https://stable-fit.com"
HL = {"ua": "uk", "en": "en", "pl": "pl"}
OGL = {"ua": "uk_UA", "en": "en_US", "pl": "pl_PL"}
HUB = {"ua": ("Порівняння", "/vs/"), "en": ("Comparisons", "/en/vs/"), "pl": ("Porównania", "/pl/vs/")}


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{m.group(2)}"' + (' target="_blank" rel="noopener nofollow"' if m.group(2).startswith("http") else "") + f">{m.group(1)}</a>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", s)
    return re.sub(r"`([^`]+)`", r"\1", s)


def parse(path):
    text = path.read_text()
    meta = dict(re.findall(r"^- \*\*([^:*]+?)(?: \(≤\d+\))?:\*\* (.+)$", text, re.M))
    slug = re.search(r"`(/[^`]*)`", meta.get("Слаг") or meta.get("Slug")).group(1)
    lang = path.name.split(".")[1]
    alts = {}
    for code, p in re.findall(r"\b(uk|en|pl) `(/[^`]*)`", meta["hreflang"]):
        alts[code] = p
    alts.setdefault(HL[lang], slug)
    ld = json.loads(re.search(r"```json\n(.*?)\n```", text, re.S).group(1))  # fails loudly on bad JSON
    body = text.split("\n---\n", 1)[1].split("\n## JSON-LD", 1)[0].rstrip().rstrip("-").rstrip()
    return dict(lang=lang, slug=slug, alts=alts, ld=ld, body=body,
                title=meta["Title"].strip("`"), desc=meta["Description"].strip("`"))


def render(body):
    """The small markdown the SEO texts use: ## / ###, paragraphs, tables, lists, **Q** + answer FAQ, the CTA block."""
    out, h1, lines, i = [], "", body.split("\n"), 0
    in_faq = in_cta = False
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1; continue
        if ln.startswith("## H1: "):
            h1 = ln[7:].strip(); i += 1; continue
        if ln.startswith("## "):
            name = ln[3:].strip()
            in_cta = name == "CTA"
            in_faq = name in ("Питання", "FAQ", "Pytania", "Questions")
            if not in_cta:
                out.append(f"<h2>{inline(name)}</h2>")
            i += 1; continue
        if ln.startswith("### "):
            out.append(f"<h3>{inline(ln[4:])}</h3>"); i += 1; continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
            trs = "".join("<tr>" + "".join((f'<th scope="row">{inline(c)}</th>' if k == 0 else f"<td>{inline(c)}</td>") for k, c in enumerate(r)) + "</tr>" for r in rows[1:])
            out.append(f'<div class="vs-table" tabindex="0"><table><thead><tr>{head}</tr></thead><tbody>{trs}</tbody></table></div>')
            continue
        if re.match(r"(- |\d+\. )", ln):
            tag = "ol" if ln[0].isdigit() else "ul"
            items = []
            while i < len(lines) and re.match(r"(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i])); i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        if in_cta:
            m = re.match(r"(Кнопка|Button|Przycisk): `([^`]+)` → `([^`]+)`", ln)
            if m:
                out.append(f'<a href="{m.group(3)}" class="download-button btn btn-hover-transparent blog-cta" data-place="vs_cta">{html.escape(m.group(2))}</a>')
            elif re.match(r"(Під кнопкою|Under the button|Pod przyciskiem): ", ln):
                out.append(f'<p class="vs-under">{inline(ln.split(": ", 1)[1].strip("`"))}</p>')
            elif re.match(r"(Дрібно|Small print|Drobnym drukiem|Small): ", ln):
                out.append(f'<p class="vs-fine">{inline(ln.split(": ", 1)[1])}</p>')
            else:
                out.append(f'<p class="vs-cta-lead">{inline(ln)}</p>')
            i += 1; continue
        if in_faq and re.fullmatch(r"\*\*.+\*\*", ln.strip()):
            q = ln.strip()[2:-2]; i += 1
            a = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "**")):
                a.append(lines[i]); i += 1
            out.append(f'<details class="vs-faq"><summary>{inline(q)}</summary><p>{inline(" ".join(a))}</p></details>')
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"(#|\||- |\d+\. )", lines[i]):
            para.append(lines[i]); i += 1
        txt = " ".join(para)
        cls = ' class="vs-note"' if txt.startswith(("*", "Перевірено", "Checked", "Sprawdzono", "Sprawdzone")) else ""
        out.append(f"<p{cls}>{inline(txt)}</p>")
    return h1, "\n          ".join(out)


def page(p, h1, content):
    lang, slug = p["lang"], p["slug"]
    url = ORIGIN + slug
    alts = p["alts"]
    xdef = alts.get("en", slug)
    alt_links = "".join(f'\n  <link rel="alternate" hreflang="{c}" href="{ORIGIN + a}">' for c, a in alts.items()) if len(alts) > 1 else ""
    if alt_links:
        alt_links += f'\n  <link rel="alternate" hreflang="x-default" href="{ORIGIN + xdef}">'
    og = f"{ORIGIN}/assets/images/og/home.{HL[lang]}.jpg"
    hub_name, hub_url = HUB[lang]
    crumb = "" if slug == hub_url else f'<p class="blog-meta"><a href="{hub_url}">{hub_name}</a></p>'
    e = lambda s: html.escape(s, quote=True)
    return f"""<!DOCTYPE html>
<html lang="{HL[lang]}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#0A0A0A">
  <meta name="color-scheme" content="dark">
  <meta name="author" content="StableFit">
  <meta name="description" content="{e(p['desc'])}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <link rel="canonical" href="{url}">{alt_links}
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="StableFit">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{e(p['title'])}">
  <meta property="og:description" content="{e(p['desc'])}">
  <meta property="og:image" content="{og}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:locale" content="{OGL[lang]}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{og}">
  <title>{e(p['title'])}</title>
  <link rel="icon" href="/assets/favicon/favicon.ico" type="image/x-icon">
  <link rel="apple-touch-icon" sizes="180x180" href="/assets/favicon/apple-touch-icon.png">
  <link rel="preload" href="/assets/fonts/onest-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/onest-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/style/normalize.css">
  <link rel="stylesheet" href="/style/style.css">
  <link rel="stylesheet" href="/style/adaptive.css">
  <script type="application/ld+json">{json.dumps(p['ld'], ensure_ascii=False)}</script>
</head>
<body class="page-doc page-blog page-vs">
  <header class="top" data-site></header>

  <main class="doc-page">
    <div class="doc-container">
      <article class="doc-section" aria-labelledby="doc-main-title">
        <header class="doc-hero">
          {crumb}
          <h1 id="doc-main-title" class="doc-title">{inline(h1)}</h1>
        </header>
        <div class="doc-content">
          {content}
        </div>
      </article>
    </div>
  </main>

  <footer class="site"></footer>
  <script src="/script/main.js?v=0"></script>
</body>
</html>
"""


def pages():
    return [parse(f) for f in sorted(SRC.glob("*.*.md"))]


def sitemap_blocks(lastmod):
    blocks = []
    for p in pages():
        rel = p["slug"].strip("/") + "/index.html"
        links = ""
        if len(p["alts"]) > 1:
            links = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{c}" href="{ORIGIN + a}"/>' for c, a in p["alts"].items())
            links += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{ORIGIN + p["alts"].get("en", p["slug"])}"/>'
        blocks.append(f"  <url>\n    <loc>{ORIGIN + p['slug']}</loc>\n    <lastmod>{lastmod(rel)}</lastmod>\n"
                      f"    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>{links}\n  </url>")
    return blocks


if __name__ == "__main__":
    ps = pages()
    assert len(ps) == 15, len(ps)
    slugs = {p["slug"] for p in ps}
    for p in ps:
        for a in p["alts"].values():
            assert a in slugs, (p["slug"], a)  # hreflang only between pages that exist
        h1, content = render(p["body"])
        assert h1 and "—" not in content, p["slug"]
        out = ROOT / p["slug"].strip("/") / "index.html"
        old = out.read_text() if out.exists() else ""
        new = page(p, h1, content)
        if old:  # keep the frame restyle_pages() already put in, so a rebuild is a no-op
            for rx in (r'<header class="top" data-site>.*?</header>', r'<footer class="site">.*?</footer>'):
                m = re.search(rx, old, re.S)
                if m:
                    new = re.sub(rx, lambda _: m.group(0), new, count=1, flags=re.S)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(new)
        print("ok", out.relative_to(ROOT))
