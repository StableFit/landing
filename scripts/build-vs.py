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
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", s)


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


def faq_group(html_out):
    """Owner 13.12: FAQ cards sit in one list with a small even gap (not the 40px gap of .doc-content)."""
    return re.sub(r'(<details class="vs-faq">.*?</details>(?:\s*<details class="vs-faq">.*?</details>)*)', r'<div class="faq-list">\1</div>', html_out, flags=re.S)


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
            out.append(f'<div class="vs-table{" vs-table--3" if len(rows[0]) <= 3 else ""}" tabindex="0"><table><thead><tr>{head}</tr></thead><tbody>{trs}</tbody></table></div>')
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
            out.append(f'<details class="vs-faq"><summary><span class="fq-q">{inline(q)}</span><span class="fq-c" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg></span></summary><p>{inline(" ".join(a))}</p></details>')
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"(#|\||- |\d+\. )", lines[i]):
            para.append(lines[i]); i += 1
        txt = " ".join(para)
        cls = ' class="vs-note"' if txt.startswith(("*", "Перевірено", "Checked", "Sprawdzono", "Sprawdzone")) else ""
        out.append(f"<p{cls}>{inline(txt)}</p>")
    return h1, faq_group("\n          ".join(out))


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


# ---- SEO articles and /pricing/ (SEO 13.12, package 1) ---------------------------------------------------------
# Source: content/articles/{ua,en,pl}/<slug>.md (copied from docs/marketing/seo/articles). Only texts marked
# "отпр." (sent to the landing) in its README are listed here; drafts in progress stay out.
ART_SRC = ROOT / "content" / "articles"
ARTICLES = {
    "pricing": ("ua", "en", "pl"),
    "free-app-for-personal-trainers": ("ua", "en", "pl"),
    "personal-training-prices": ("ua", "en", "pl"),
    "how-much-personal-trainers-earn": ("ua", "en", "pl"),
    "best-apps-for-personal-trainers-2026": ("ua", "en", "pl"),
    "fop-for-personal-trainer": ("ua", "pl"),  # package 2
    "client-payments-for-trainers": ("ua", "en", "pl"),
    "personal-trainer-client-tracking-template": ("ua", "en", "pl"),
    "client-intake-form-for-personal-trainers": ("ua", "en", "pl"),
    "gym-vs-online-personal-training": ("ua", "en", "pl"),  # package 3-4
    "how-to-become-a-personal-trainer": ("ua", "en", "pl"),
    "how-to-write-a-workout-program-for-clients": ("ua", "en", "pl"),
    "how-to-get-personal-training-clients": ("ua", "en", "pl"),
    "how-to-manage-personal-training-clients": ("ua", "en", "pl"),  # package 5
    "how-to-start-online-coaching": ("ua", "en", "pl"),
    "trainer-during-blackouts": ("ua",),
}
FAQ_H = ("Часті питання", "FAQ", "Najczęstsze pytania")
DIR = {"ua": "", "en": "en/", "pl": "pl/"}
BLOG = {"ua": "Блог", "en": "Blog", "pl": "Blog"}
READ = {"ua": "Читати", "en": "Read", "pl": "Czytaj"}
MONTHS = {"ua": "січня лютого березня квітня травня червня липня серпня вересня жовтня листопада грудня",
          "en": "January February March April May June July August September October November December",
          "pl": "stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia"}


def date_label(iso, lang):
    y, m, d = iso.split("-")
    mon = MONTHS[lang].split()[int(m) - 1]
    return f"{mon} {int(d)}, {y}" if lang == "en" else f"{int(d)} {mon} {y}"


def cover(a):
    """Article cover from the og-images template (assets/images/blog/<slug>.<uk|en|pl>.jpg), None if not drawn."""
    rel = f"/assets/images/blog/{a['slug']}.{HL[a['lang']]}.jpg"
    return rel if (ROOT / rel.lstrip("/")).is_file() else None


def article(lang, slug):
    text = (ART_SRC / lang / f"{slug}.md").read_text()
    fm, body = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S).groups()
    meta = {k: v.strip().strip('"') for k, v in re.findall(r"^(\w+):\s*(.*)$", fm, re.M)}
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S).strip()
    faq, cur = [], None
    in_faq = False
    for ln in body.split("\n"):  # questions and answers for FAQPage, same words as the page
        if ln.startswith("## "):
            in_faq = ln[3:].strip() in FAQ_H
        elif in_faq and ln.startswith("### "):
            cur = [ln[4:].strip(), []]; faq.append(cur)
        elif in_faq and cur and ln.strip():
            cur[1].append(ln.strip())
    strip = lambda s: re.sub(r"<[^>]+>", "", inline(s))
    faq = [(strip(q), strip(" ".join(a))) for q, a in faq]
    page_type = meta.get("type") == "page"
    path = f"/{DIR[lang]}{slug}/" if page_type else f"/{DIR[lang]}blog/{slug}/"
    return dict(lang=lang, slug=slug, meta=meta, body=body, faq=faq, page=page_type, path=path)


def render_article(body):
    """Like render(), plus: ### under the FAQ heading become <details> questions; > quotes; links kept."""
    out, lines, i, in_faq = [], body.split("\n"), 0, False
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1; continue
        if ln.startswith("## "):
            in_faq = ln[3:].strip() in FAQ_H
            out.append(f"<h2>{inline(ln[3:])}</h2>"); i += 1; continue
        if ln.startswith("### "):
            if in_faq:
                q = ln[4:]; i += 1; a = []
                while i < len(lines) and not lines[i].startswith("#"):
                    if lines[i].strip():
                        a.append(lines[i].strip())
                    i += 1
                out.append(f'<details class="vs-faq"><summary><span class="fq-q">{inline(q)}</span><span class="fq-c" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg></span></summary><p>{inline(" ".join(a))}</p></details>')
                continue
            out.append(f"<h3>{inline(ln[4:])}</h3>"); i += 1; continue
        if ln.startswith("```"):  # formulas in the spreadsheet article
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            out.append("<pre><code>" + html.escape("\n".join(lines[i + 1:j]), quote=False) + "</code></pre>"); i = j + 1; continue
        if ln.startswith("> "):
            out.append(f"<blockquote><p>{inline(ln[2:])}</p></blockquote>"); i += 1; continue
        if ln.startswith("|") or re.match(r"(- |\d+\. )", ln):
            j = i
            while j < len(lines) and lines[j].strip() and (lines[j].startswith("|") == ln.startswith("|")) and (ln.startswith("|") or re.match(r"(- |\d+\. )", lines[j])):
                j += 1
            out.append(render("\n".join(lines[i:j]))[1]); i = j; continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"(#|\||- |\d+\. |> |```)", lines[i]):
            para.append(lines[i]); i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return faq_group("\n          ".join(out))


def article_page(a, langs):
    lang, m = a["lang"], a["meta"]
    url = ORIGIN + a["path"]
    alts = {HL[l]: ORIGIN + article(l, a["slug"])["path"] for l in langs}
    alt_links = ""
    if len(alts) > 1:
        alt_links = "".join(f'\n  <link rel="alternate" hreflang="{c}" href="{u}">' for c, u in alts.items())
        alt_links += f'\n  <link rel="alternate" hreflang="x-default" href="{alts.get("uk", url)}">'
    cov = cover(a)
    og = ORIGIN + cov if cov else f"{ORIGIN}/assets/images/og/{'blog' if not a['page'] else 'home'}.{HL[lang]}.jpg"
    ogw, ogh = ("1024", "448") if cov else ("1200", "630")
    title = m["title"] if "StableFit" in m["title"] else m["title"] + " - StableFit"
    e = lambda s: html.escape(s, quote=True)
    graph = [{"@type": "WebPage" if a["page"] else "BlogPosting", "@id": url + "#page", "url": url, "inLanguage": HL[lang],
              ("name" if a["page"] else "headline"): m["title"], "description": m["description"], "image": og,
              "isPartOf": {"@id": f"{ORIGIN}/#website"}, "publisher": {"@id": f"{ORIGIN}/#organization"},
              **({} if a["page"] else {"datePublished": m["date"], "dateModified": m["date"], "author": {"@type": "Organization", "name": "StableFit", "url": ORIGIN + "/"}}),
              "about": {"@id": f"{ORIGIN}/#app"} if a["page"] else None}]
    graph[0] = {k: v for k, v in graph[0].items() if v is not None}
    crumbs = [("StableFit", f"{ORIGIN}/{DIR[lang]}")] + ([] if a["page"] else [(BLOG[lang], f"{ORIGIN}/{DIR[lang]}blog/")]) + [(m["title"], url)]
    graph.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": n + 1, "name": nm, "item": u} for n, (nm, u) in enumerate(crumbs)]})
    if a["faq"]:
        graph.append({"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": t}} for q, t in a["faq"]]})
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    crumb = "" if a["page"] else f'<p class="blog-meta"><a href="/{DIR[lang]}blog/">{BLOG[lang]}</a> · <time datetime="{m["date"]}">{date_label(m["date"], lang)}</time></p>'
    content = render_article(a["body"]).replace('href="/#download"', f'href="/{DIR[lang]}#download"')
    cls = "page-doc page-vs" + ("" if a["page"] else " page-blog")
    figure = (f'<figure class="blog-cover"><img src="{cov}" alt="{e(m.get("cover_alt", m["title"]))}" width="1024" height="448" fetchpriority="high" decoding="async"></figure>'
              if cov and not a["page"] else "")
    return f"""<!DOCTYPE html>
<html lang="{HL[lang]}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#0A0A0A">
  <meta name="color-scheme" content="dark">
  <meta name="author" content="StableFit">
  <meta name="description" content="{e(m['description'])}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <link rel="canonical" href="{url}">{alt_links}
  <meta property="og:type" content="{'website' if a['page'] else 'article'}">
  <meta property="og:site_name" content="StableFit">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{e(m['title'])}">
  <meta property="og:description" content="{e(m['description'])}">
  <meta property="og:image" content="{og}">
  <meta property="og:image:width" content="{ogw}">
  <meta property="og:image:height" content="{ogh}">
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:locale" content="{OGL[lang]}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{og}">
  <title>{e(title)}</title>
  <link rel="icon" href="/assets/favicon/favicon.ico" type="image/x-icon">
  <link rel="apple-touch-icon" sizes="180x180" href="/assets/favicon/apple-touch-icon.png">
  <link rel="preload" href="/assets/fonts/onest-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/onest-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/style/normalize.css">
  <link rel="stylesheet" href="/style/style.css">
  <link rel="stylesheet" href="/style/adaptive.css">
  <script type="application/ld+json">{ld}</script>
</head>
<body class="{cls}">
  <header class="top" data-site></header>

  <main class="doc-page">
    <div class="doc-container">
      <article class="doc-section" aria-labelledby="doc-main-title">
        <header class="doc-hero">
          <h1 id="doc-main-title" class="doc-title">{inline(m['title'])}</h1>
          {crumb}
          {figure}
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


def all_articles():
    return [article(l, s) for s, ls in ARTICLES.items() for l in ls]


def article_sitemap_blocks(lastmod):
    blocks = []
    for a in all_articles():
        langs = ARTICLES[a["slug"]]
        links = ""
        if len(langs) > 1:
            alts = {HL[l]: ORIGIN + article(l, a["slug"])["path"] for l in langs}
            links = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{c}" href="{u}"/>' for c, u in alts.items())
            links += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{alts["uk"]}"/>'
        blocks.append(f"  <url>\n    <loc>{ORIGIN + a['path']}</loc>\n    <lastmod>{lastmod(a['path'].strip('/') + '/index.html')}</lastmod>\n"
                      f"    <changefreq>monthly</changefreq>\n    <priority>{'0.8' if a['page'] else '0.7'}</priority>{links}\n  </url>")
    return blocks


def blog_cards(lang):
    """Cards for the new articles on top of the blog index (no cover yet: the plain card style)."""
    cards = []
    for a in sorted((x for x in all_articles() if x["lang"] == lang and not x["page"]), key=lambda x: x["meta"]["date"], reverse=True):
        m = a["meta"]
        cov = cover(a)
        media = (f'<span class="blog-index-card-media"><img class="blog-index-card-cover" src="{cov}" alt="" width="1024" height="448" loading="lazy" decoding="async"></span>' if cov else "")
        cards.append(f'<a class="blog-index-card{" blog-index-card--image" if cov else ""}" href="{a["path"]}" data-md>{media}<span class="blog-index-card-body">'
                     f'<h2 class="blog-index-card-title">{html.escape(m["title"])}</h2><p class="blog-index-card-lead">{html.escape(m["description"])}</p>'
                     f'<span class="blog-index-card-foot"><time class="blog-index-card-meta" datetime="{m["date"]}">{date_label(m["date"], lang)}</time>'
                     f'<span class="blog-index-card-action"><span>{READ[lang]}</span></span></span></span></a>')
    return "".join(cards)


VS_BLOCK = {  # owner 13.12: comparison pages get their own block on the blog index
    "ua": ("Порівняння", ("/vs/", "/vs/excel-telegram-crm/", "/vs/trainer-apps-ukraine/", "/vs/trainerize/")),
    "en": ("Comparisons", ("/en/vs/", "/en/vs/trainerize/", "/en/vs/truecoach/", "/en/vs/everfit/")),
    "pl": ("Porównania", ("/pl/vs/", "/pl/vs/trainerize/", "/pl/vs/everfit/", "/pl/vs/fitebo/")),
}


def vs_block(lang):
    by = {p["slug"]: p for p in pages()}
    cards = "".join(f'<a class="vs-card" href="{u}"><b>{html.escape(re.sub(r" - StableFit$", "", by[u]["title"]))}</b>'
                    f'<span>{html.escape(by[u]["desc"])}</span></a>' for u in VS_BLOCK[lang][1])
    return f'<section class="vs-block" data-vsblock><h2>{VS_BLOCK[lang][0]}</h2><div class="vs-cards">{cards}</div></section>'


def build_articles():
    for a in all_articles():
        out = ROOT / a["path"].strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        page = article_page(a, ARTICLES[a["slug"]])
        assert "—" not in page, a["path"]
        out.write_text(page)
        print("ok", out.relative_to(ROOT))
    for a in all_articles():  # links to articles not written yet stay plain text until those pages exist
        f = ROOT / a["path"].strip("/") / "index.html"
        live = lambda u: u == "/" or (ROOT / u.strip("/") / "index.html").is_file() or (ROOT / u.strip("/")).is_file()
        f.write_text(re.sub(r'<a href="(/[^"#?]*)[^"]*">(.*?)</a>', lambda m: m.group(0) if live(m.group(1)) else m.group(2), f.read_text()))
    for lang in ("ua", "en", "pl"):
        f = ROOT / DIR[lang] / "blog" / "index.html"
        h = re.sub(r'<a class="blog-index-card[^"]*" href="[^"]*" data-md>.*?</a>\n\s*', "", f.read_text(), flags=re.S)
        h = re.sub(r'\s*<section class="vs-block" data-vsblock>.*?</section>', "", h, flags=re.S)
        h = h.replace('<div class="blog-index-list">', vs_block(lang) + '\n          <div class="blog-index-list">', 1)
        first = h.find("<a\n", h.find("blog-index-card") - 300)
        assert first > 0, f
        f.write_text(h[:first] + blog_cards(lang) + "\n            " + h[first:])


if __name__ == "__main__":
    build_articles()
