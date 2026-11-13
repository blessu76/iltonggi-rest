#!/usr/bin/env python3
"""Build iltonggi.ipe.rest: 12 languages x (home, privacy, terms, support, releases, blog) + 404 + sitemap.

    python3 scripts/build_site.py          # write pages (generated files are never hand-edited)
    python3 scripts/build_site.py --check  # fail if the committed pages differ from a fresh build

Sources: content/<code>.json (all copy; code = languages.legacy_code(tag)), CSS in assets/site.css.
The language list, names and browser-language rules come from ipe_web_kit.languages (vendor/, locked).
Layout follows still.ipe.rest: root (/) = English = x-default, plus /<tag>/ for every language
(en included, own canonical); hreflang + x-default on every page; language links in the footer;
a root-only hint that suggests (never redirects) the browser language. Stdlib only, Python 3.8+.
"""
import hashlib
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "vendor"))
import blog  # noqa: E402
from ipe_web_kit import languages  # noqa: E402

SITE = "https://iltonggi.ipe.rest"
MAIL = "ipe.haven@gmail.com"
LANGS = list(languages.SUPPORTED)
RETIRED = ("zh-Hans", "ru")  # 지원 종료 — 경로·파일은 그대로 두고 선택기·hreflang·sitemap 에서만 뺀다
PAGE_TAGS = LANGS + list(RETIRED)
DIR = {"zh-Hans": "zh"}  # 옛 경로 유지
NAMES = languages.NAMES
RETIRED_NAMES = {"zh-Hans": "简体中文", "ru": "Русский"}  # 선택기에서 빠진 언어 — 옛 페이지에서만 현재 언어 옵션으로 쓴다
OG = {"en": "en_US", "ko": "ko_KR", "ja": "ja_JP", "zh-Hant": "zh_TW", "es": "es_ES", "pt-BR": "pt_BR",
      "fr": "fr_FR", "de": "de_DE", "id": "id_ID", "th": "th_TH", "vi": "vi_VN", "tr": "tr_TR",
      "zh-Hans": "zh_CN", "ru": "ru_RU"}
PAGES = ["home", "privacy", "terms", "support", "releases"]
PATH = {"home": "/", "privacy": "/privacy/", "terms": "/terms/", "support": "/support/", "releases": "/releases/"}
FONT = ("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600"
        "&family=JetBrains+Mono:wght@400;500&family=Lora:wght@400;500;600&display=swap")
IMG = {"icon": "icon-512.png", "map": "shot-map-600.webp", "march": "shot-march-600.webp"}


def esc(s):
    return html.escape(s, quote=True)


def asset(name):
    """/assets/<name>?v=<8 hex of the file bytes> — cache busting that changes only when the file does."""
    v = hashlib.sha256((ROOT / "assets" / name).read_bytes()).hexdigest()[:8]
    return "/assets/%s?v=%s" % (name, v)


def dirname(tag):
    return DIR.get(tag, tag)


FILE_CODE = {"pt-BR": "pt", "zh-Hans": "zh"}  # content/<code>.json · blog/<code>/ 의 옛 코드


def content_code(tag):
    return FILE_CODE.get(tag, tag)


def blog_code(tag):
    """블로그 글 파일은 11개 언어만 있다 — 나머지(zh-Hant·th·tr)는 영어 글을 보인다."""
    c = content_code(tag)
    return c if c in blog.LANGS else "en"


def tag_of(code):
    return {v: k for k, v in FILE_CODE.items()}.get(code, code)


def load():
    return {c: json.loads((ROOT / "content" / (c + ".json")).read_text(encoding="utf-8"))
            for c in {content_code(t) for t in PAGE_TAGS}}


def rich(s):
    """strings may carry {mail} / {privacy} / {support}; everything else is escaped."""
    out = esc(s)
    out = out.replace("{mail}", '<a href="mailto:%s">%s</a>' % (MAIL, MAIL))
    return out


def prefix(lang, root):
    return "" if root else "/" + dirname(lang)


def url(lang, page, root):
    return SITE + prefix(lang, root) + PATH[page]


def head(t, lang, page, root, title, desc, extra="", robots="index,follow", canonical=None, alt=True):
    can = canonical or url(lang, page, root)
    alts = ""
    if alt:
        alts = "".join('<link rel="alternate" hreflang="%s" href="%s">\n' % (l, url(l, page, False)) for l in LANGS)
        alts += '<link rel="alternate" hreflang="x-default" href="%s">\n' % url("en", page, True)
    return f'''<!doctype html>
<html lang="{lang}" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#24312b">
<link rel="canonical" href="{can}">
{alts}<link rel="icon" type="image/png" sizes="32x32" href="{asset('favicon-32.png')}">
<link rel="icon" type="image/png" sizes="192x192" href="{asset('favicon-192.png')}">
<link rel="apple-touch-icon" href="{asset('apple-touch-icon.png')}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(t['name'])}">
<meta property="og:locale" content="{OG[lang]}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{can}">
<meta property="og:image" content="{SITE}{asset('icon-512.png')}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONT}">
<link rel="stylesheet" href="{asset('site.css')}">
{extra}</head>
<body>
'''


def header(t, lang, root):
    p = prefix(lang, root)
    return f'''<a class="skip-link" href="#content">{esc(t['skip'])}</a>
<header class="site-header">
  <div class="site-header__inner container">
    <a class="brand" href="{p}/" aria-label="{esc(t['home_aria'])}">
      <span class="seal" aria-hidden="true"></span>
      <span class="brand__text">
        <span class="brand__name">{esc(t['name'])}</span>
        <span class="brand__sub">ipe studio</span>
      </span>
    </a>
    <nav class="nav" aria-label="{esc(t['nav_aria'])}">
      <a href="{p}/blog/">{esc(blog.ui_all()[blog_code(lang)]['nav'])}</a>
      <a href="{p}/releases/">{esc(t['nav_releases'])}</a>
      <a href="{p}/support/">{esc(t['nav_support'])}</a>
    </nav>
  </div>
</header>

'''


def footer(t, lang, page, root):
    p = prefix(lang, root)
    targets = [((PATH[page] if root and l == "en" else "/" + dirname(l) + PATH[page]), l) for l in LANGS]
    options = "".join(
        '<option value="%s" lang="%s"%s>%s</option>' % (esc(href), l, " selected" if l == lang else "", esc(NAMES[l]))
        for href, l in targets)
    if lang not in LANGS:
        options = '<option value="%s" lang="%s" selected>%s</option>' % (
            esc("/" + dirname(lang) + PATH[page]), lang, esc(RETIRED_NAMES[lang])) + options
    links = "".join(
        '<a href="%s"%s hreflang="%s" lang="%s">%s</a>' % (
            esc(href), ' aria-current="true"' if l == lang else "", l, l, esc(NAMES[l]))
        for href, l in targets)
    return f'''
<footer class="site-footer">
  <div class="site-footer__inner container">
    <div>
      <p class="h3">ipe Studio</p>
      <p class="site-footer__meta"><span>iltonggi.ipe.rest</span><span>{MAIL}</span></p>
      <p class="site-footer__credit">Weather data: <a href="https://www.met.no/en" rel="noopener">MET Norway</a> (<a href="https://creativecommons.org/licenses/by/4.0/" rel="noopener">CC BY 4.0</a>)</p>
    </div>
    <nav class="footer-links" aria-label="{esc(t['legal_aria'])}">
      <a href="{p}/privacy/">{esc(t['privacy_link'])}</a>
      <a href="{p}/terms/">{esc(t['terms_link'])}</a>
      <a href="{p}/blog/">{esc(blog.ui_all()[blog_code(lang)]['nav'])}</a>
      <a href="{p}/releases/">{esc(t['nav_releases'])}</a>
      <a href="{p}/support/">{esc(t['nav_support'])}</a>
    </nav>
  </div>
  <nav class="foot-langs container" aria-label="{esc(t['lang_aria'])}">
    <label class="sr-only" for="foot-lang">{esc(t['lang_aria'])}</label>
    <select id="foot-lang" class="foot-langs__select">{options}</select>
    <noscript><div class="foot-langs__list">{links}</div></noscript>
    <script>
    (function () {{
      var s = document.getElementById('foot-lang'); if (!s) return;
      s.addEventListener('change', function () {{
        var o = s.options[s.selectedIndex];
        try {{ localStorage.setItem('iltonggi-lang', o.lang); }} catch (e) {{}}
        location.href = s.value;
      }});
    }})();
    </script>
  </nav>
</footer>
'''


HINT = '''<div class="lang-hint" id="langHint" hidden></div>
<script>
(function () {
  var NAMES = %s, CLOSE = %s;
  var hint = document.getElementById('langHint'); if (!hint) return;
  try { if (sessionStorage.getItem('iltonggi_hint_off') === '1') return; } catch (e) {}
  function pick(tag) {
    var p = String(tag || '').toLowerCase().split(/[-_]/).filter(Boolean);
    if (!p.length) return null;
    var c = p[0] === 'in' ? 'id' : p[0], rest = p.slice(1);
    if (c === 'zh') {
      var script = rest.filter(function (x) { return x.length === 4 && /^[a-z]+$/.test(x); })[0];
      var region = rest.filter(function (x) { return x.length === 2 && /^[a-z]+$/.test(x); })[0];
      return (script ? script === 'hant' : ['tw', 'hk', 'mo'].indexOf(region) >= 0) ? 'zh-Hant' : 'en';
    }
    if (c === 'pt') return 'pt-BR';
    for (var k in NAMES) if (k.toLowerCase() === c) return k;
    return 'en';
  }
  var found = null;
  try {
    var list = navigator.languages || [navigator.language || ''];
    for (var i = 0; i < list.length && !found; i++) {
      var got = pick(list[i]);
      if (got && (got !== 'en' || /^en([-_]|$)/i.test(String(list[i])))) found = got;
    }
  } catch (e) {}
  if (!found || found === 'en') return;
  var a = document.createElement('a'); a.href = '/' + found + '/'; a.hreflang = found; a.lang = found; a.textContent = NAMES[found] + ' \\u2192';
  var b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', CLOSE); b.textContent = '\\u00d7';
  b.addEventListener('click', function () { hint.hidden = true; try { sessionStorage.setItem('iltonggi_hint_off', '1'); } catch (e) {} });
  hint.appendChild(a); hint.appendChild(b); hint.hidden = false;
})();
</script>
'''


def home(t, lang, root):
    p = prefix(lang, root)
    feats = "".join(
        '''        <article class="feature-card">
          <span class="feature-card__tag">0%d</span>
          <h3 class="feature-card__title">%s</h3>
          <p class="feature-card__text">%s</p>%s
        </article>
''' % (i + 1, esc(f[0]), esc(f[1]), '''
          <div class="nations" aria-hidden="true">
            <span style="background:var(--color-goguryeo)"></span>
            <span style="background:var(--color-baekje)"></span>
            <span style="background:var(--color-silla)"></span>
            <span style="background:var(--color-gaya)"></span>
          </div>''' if i == 2 else "")
        for i, f in enumerate(t["features"]))
    ld = json.dumps({
        "@context": "https://schema.org", "@type": "VideoGame", "name": t["name"], "alternateName": ["Iltonggi", "일통기", "一統記"],
        "description": t["ld_desc"], "url": url(lang, "home", root), "image": SITE + asset("icon-512.png"),
        "inLanguage": lang, "gamePlatform": "iOS", "publisher": {"@type": "Organization", "name": "ipe Studio", "url": "https://ipe.rest/"},
    }, ensure_ascii=False)
    extra = '<script type="application/ld+json">%s</script>\n' % ld
    out = head(t, lang, "home", root, t["home_title"], t["desc"], extra) + header(t, lang, root)
    if root:
        out += HINT % (json.dumps(NAMES, ensure_ascii=False), json.dumps(t["hint_close"], ensure_ascii=False))
    out += f'''<main id="content">
  <section class="hero section">
    <div class="hero__grid container-wide">
      <div class="hero__copy">
        <p class="kicker">{esc(t['kicker'])}</p>
        <span class="hero__badge"><span aria-hidden="true">●</span> {esc(t['badge'])}</span>
        <h1 class="h1 hero__title">{esc(t['name'])}<small>{esc(t['name_sub'])}</small></h1>
        <p class="lead hero__intro">{esc(t['intro'])}</p>
        <div class="hero__actions">
          <span class="btn btn--store" role="button" aria-disabled="true">App Store <small>{esc(t['soon'])}</small></span>
          <a class="btn btn--secondary" href="#shots">{esc(t['see_shots'])}</a>
        </div>
      </div>
      <div class="hero__media hanji" aria-hidden="true">
        <span class="ink-wash"></span>
        <div class="icon"><img src="{asset(IMG['icon'])}" alt="" width="512" height="512"></div>
      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="features-title">
    <div class="container">
      <p class="kicker">// features</p>
      <h2 class="h2" id="features-title">{esc(t['feat_title'])}</h2>
      <div class="feature-grid">
{feats}      </div>
    </div>
  </section>

  <section class="section" id="shots" aria-labelledby="shots-title">
    <div class="container">
      <p class="kicker">// screenshots</p>
      <h2 class="h2" id="shots-title">{esc(t['shots_title'])}</h2>
      <div class="shots">
        <figure class="shot">
          <div class="shot__frame"><img loading="lazy" src="{asset(IMG['map'])}" alt="{esc(t['shot_alts'][0])}" width="600" height="277"></div>
          <figcaption>// screen 01</figcaption>
        </figure>
        <figure class="shot">
          <div class="shot__frame"><img loading="lazy" src="{asset(IMG['march'])}" alt="{esc(t['shot_alts'][1])}" width="600" height="277"></div>
          <figcaption>// screen 02</figcaption>
        </figure>
      </div>
    </div>
  </section>
</main>
'''
    return out + footer(t, lang, "home", root) + "</body>\n</html>\n"


def body_blocks(items):
    """paragraph strings; a leading '- ' makes consecutive items a list."""
    out, ul = [], []
    for s in items:
        if s.startswith("- "):
            ul.append("<li>%s</li>" % rich(s[2:]))
            continue
        if ul:
            out.append("      <ul>\n        " + "\n        ".join(ul) + "\n      </ul>")
            ul = []
        out.append("      <p>%s</p>" % rich(s))
    if ul:
        out.append("      <ul>\n        " + "\n        ".join(ul) + "\n      </ul>")
    return "\n".join(out)


def releases_page(t, lang, root):
    """Release notes: ko/en carry their own text; the other languages show the English text plus a notice."""
    tx = t if lang in ("ko", "en") else DATA["en"]
    tl = lang if lang in ("ko", "en") else "en"
    d = tx["releases"]
    p = prefix(lang, root)
    items = ""
    for e in json.loads((ROOT / "content" / "releases.json").read_text(encoding="utf-8"))["entries"]:
        badge = ' <span class="rel__badge">%s</span>' % esc(d["uploading"]) if e.get("state") == "uploading" else ""
        lis = "\n".join("          <li>%s</li>" % esc(x) for x in e[tl])
        items += f'''      <article class="rel">
        <h2 class="rel__head"><span class="rel__build">{esc(e['build'])}</span>{badge}</h2>
        <p class="rel__at">{esc(e['at'])} KST</p>
        <ul>
{lis}
        </ul>
      </article>
'''
    notice = '      <p class="meta">%s</p>\n' % esc(t["releases_en_notice"]) if t["releases_en_notice"] else ""
    title = t["nav_releases"]
    out = head(t, lang, "releases", root, "%s — %s" % (title, t["name"]), d["desc"]) + header(t, lang, root)
    out += f'''<main id="content">
  <section class="doc">
    <div class="container doc__body">
      <p class="kicker">// releases</p>
      <h1>{esc(title)}</h1>
{notice}      <p class="callout">{esc(d['lead'])}</p>
      <div class="rel-list">
{items}      </div>
      <div class="doc__links"><a href="{p}/">← {esc(t['back_home'])}</a></div>
    </div>
  </section>
</main>
'''
    return out + footer(t, lang, "releases", root) + "</body>\n</html>\n"


def doc(t, lang, page, root):
    if page == "releases":
        return releases_page(t, lang, root)
    d = t[page]
    p = prefix(lang, root)
    if page == "support":
        body = "      <p class=\"lead\">%s</p>\n      <p class=\"callout\"><strong>%s</strong> · %s<br>%s</p>\n" % (
            esc(d["lead"]), esc(d["callout_label"]), rich("{mail}"), esc(d["callout_note"]))
        body += "\n      <h2>%s</h2>\n      <ul>\n%s\n      </ul>\n" % (
            esc(d["tips_h"]), "\n".join("        <li>%s</li>" % esc(x) for x in d["tips"]))
        body += "\n      <h2>%s</h2>\n" % esc(d["faq_h"])
        for q, a in d["faq"]:
            body += '      <h3 class="h3 faq-q">%s</h3>\n      <p>%s</p>\n' % (esc(q), rich(a).replace("{privacy}", ""))
        body = body.replace("[[privacy]]", '<a href="%s/privacy/">%s</a>' % (p, esc(t["privacy_link"])))
        meta = ""
    else:
        body = ""
        if d.get("callout"):
            body += '      <p class="callout"><strong>%s</strong> %s</p>\n' % (esc(d["callout_label"]), esc(d["callout"]))
        for s in d["sections"]:
            body += "\n      <h2>%s</h2>\n%s\n" % (esc(s["h"]), body_blocks(s["p"]))
        meta = '      <p class="meta">%s</p>\n' % esc(t["meta_line"])
    # [[privacy]] placeholder is raw-escaped by esc(); restore it
    body = body.replace("[[privacy]]", '<a href="%s/privacy/">%s</a>' % (p, esc(t["privacy_link"])))
    out = head(t, lang, page, root, "%s — %s" % (d["title"], t["name"]), d["desc"]) + header(t, lang, root)
    out += f'''<main id="content">
  <section class="doc">
    <div class="container doc__body">
      <p class="kicker">// {page}</p>
      <h1>{esc(d['title'])}</h1>
{meta}{body}
      <div class="doc__links"><a href="{p}/">← {esc(t['back_home'])}</a></div>
    </div>
  </section>
</main>
'''
    return out + footer(t, lang, page, root) + "</body>\n</html>\n"


def not_found(data):
    t = data["en"]
    rows = []
    for l in LANGS:
        d = data[content_code(l)]
        base = "" if l == "en" else "/" + dirname(l)
        rows.append('      <li lang="%s"><span class="msg">%s</span> <a href="%s/">%s</a> · <a href="%s/support/">%s</a></li>\n' % (
            l, esc(d["nf"]["title"]), base, esc(d["back_home"]), base, esc(d["nav_support"])))
    out = head(t, "en", "home", True, t["nf"]["title"] + " — " + t["name"], t["nf"]["desc"],
               robots="noindex, follow", canonical=SITE + "/404.html", alt=False) + header(t, "en", True)
    out += f'''<main id="content">
  <section class="doc">
    <div class="container doc__body">
      <p class="kicker">// 404</p>
      <h1>{esc(t['nf']['title'])}</h1>
      <p>{esc(t['nf']['text'])}</p>
      <ul class="nf-list">
{"".join(rows)}      </ul>
    </div>
  </section>
</main>
'''
    return out + footer(t, "en", "home", True).replace('<nav class="foot-langs', '<nav hidden class="foot-langs', 1) + "</body>\n</html>\n"


def redirect_page(target):
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex, follow">
<meta http-equiv="refresh" content="0; url={target}">
<title>Português (Brasil) — ipe Studio</title>
</head>
<body><p><a href="{target}">{target}</a></p></body>
</html>
'''


def pt_redirects(blog_extra):
    """옛 /pt/ 주소 → /pt-BR/ 같은 경로. 이미 퍼진 링크를 살린다."""
    keys = [PATH[p] for p in PAGES] + [PATH[k] for k, *_ in blog_extra]
    return {"pt" + path.rstrip("/") + "/index.html": redirect_page(SITE + "/pt-BR" + path) for path in keys}


def sitemap(extra=()):
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    entries = [("en", True)] + [(l, False) for l in LANGS]
    for page in PAGES:
        for l, root in entries:
            out.append("  <url>\n    <loc>%s</loc>" % url(l, page, root))
            for l2 in LANGS:
                out.append('    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (l2, url(l2, page, False)))
            out.append('    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % url("en", page, True))
            out.append("    <changefreq>monthly</changefreq>\n    <priority>%s</priority>\n  </url>" % ("1.0" if page == "home" and root else "0.6"))
    for key, lastmod, freq, prio in extra:
        for l, root in entries:
            out.append("  <url>\n    <loc>%s</loc>" % url(l, key, root))
            for l2 in LANGS:
                out.append('    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (l2, url(l2, key, False)))
            out.append('    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % url("en", key, True))
            if lastmod:
                out.append("    <lastmod>%s</lastmod>" % lastmod)
            out.append("  </url>")
    out.append("</urlset>")
    return "\n".join(out) + "\n"


DATA = {}


def build():
    data = load()
    DATA.clear()
    DATA.update(data)
    files = {}
    for page in PAGES:
        builder = home if page == "home" else (lambda t, l, r, pg=page: doc(t, l, pg, r))
        files[("index.html" if page == "home" else PATH[page].strip("/") + "/index.html")] = builder(data["en"], "en", True)
        for l in PAGE_TAGS:
            files["%s/%s" % (dirname(l), "index.html" if page == "home" else PATH[page].strip("/") + "/index.html")] = builder(data[content_code(l)], l, False)
    files["404.html"] = not_found(data)
    blog_files, blog_extra = blog.build(sys.modules[__name__], data, ROOT)
    files.update(blog_files)
    files.update(pt_redirects(blog_extra))
    files["sitemap.xml"] = sitemap(blog_extra)
    return files


def orphans(files):
    """Generated blog files on disk that the build no longer produces (e.g. a removed/renamed post)."""
    found = [f for f in (ROOT / "blog").rglob("*") if f.is_file()] if (ROOT / "blog").is_dir() else []
    for l in ["pt"] + [dirname(t) for t in PAGE_TAGS]:
        if (ROOT / l / "blog").is_dir():
            found += [f for f in (ROOT / l / "blog").rglob("*") if f.is_file()]
    return sorted(str(f.relative_to(ROOT)) for f in found if str(f.relative_to(ROOT)) not in files)


def main():
    files = build()
    if "--check" in sys.argv:
        stale = [f for f, s in files.items() if not (ROOT / f).exists() or (ROOT / f).read_text(encoding="utf-8") != s]
        stale += ["%s (orphan, no longer generated)" % f for f in orphans(files)]
        if stale:
            print("stale (run scripts/build_site.py):", *stale, sep="\n  ")
            return 1
        print("ok: %d files up to date" % len(files))
        return 0
    for f in orphans(files):
        (ROOT / f).unlink()
        print("removed orphan", f)
    for f, s in files.items():
        (ROOT / f).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / f).write_text(s, encoding="utf-8")
    print("wrote %d files" % len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
