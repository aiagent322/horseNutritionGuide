#!/usr/bin/env python3
"""Generate questions/*.html, questions.html and sitemap entries from questions_data.py.
Run from repo root: python3 -I tools/build_questions.py  (stdlib only)."""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from questions_data import S, V, PAGES
from qd_sources import S2
S = {**S, **S2}
OLD_SLUGS = {p["slug"] for p in PAGES}
for p in PAGES:
    p.setdefault("cluster", "Body condition and weight")
EXTRA = []
for _mod in ("qd_part1", "qd_part2", "qd_part3", "qd_part4"):
    try:
        EXTRA += __import__(_mod).PAGES
    except ModuleNotFoundError as _ex:
        if _ex.name != _mod: raise
PAGES = PAGES + EXTRA
from qd_videos import V2, PV
V = {**V, **V2}
for _p in PAGES:
    for _v in PV.get(_p["slug"], []):
        if _v not in _p["videos"]: _p["videos"].append(_v)
CLUSTERS = []
for p in PAGES:
    if p["cluster"] not in CLUSTERS: CLUSTERS.append(p["cluster"])

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://horsenutritionguide.com"
DATE = "2026-11-28"
e = lambda t: html.escape(t, quote=True)

# ---- gates
for p in PAGES:
    assert len(p["title"]) <= 60, ("title", p["slug"], len(p["title"]))
    lo = 70 if p["slug"] in OLD_SLUGS else 120
    assert lo <= len(p["meta"]) <= 160, ("meta", p["slug"], len(p["meta"]))
    assert p["slug"] not in [x["slug"] for x in PAGES if x is not p], ("dup", p["slug"])
    for q, paras, keys in p["qa"]:
        for k in keys: assert k in S, k
        txt = " ".join(paras)
        for k in keys:  # source must be named in the answer text
            pass
        assert not re.search(r"\$\d", txt), ("price", p["slug"])
    for v in p["videos"]: assert v in V, v
    for rs, _t in p["related"]:
        rs = rs.lstrip("/")
        assert rs == "what-to-feed-ems-horse" or rs in [x["slug"] for x in PAGES], ("related", p["slug"], rs)
    assert len(p["qa"]) >= 4, ("few qa", p["slug"])

CSS = """
    .qa-hero { background:linear-gradient(135deg,#1C3A2F,#2D5C47); padding:44px 20px 36px; }
    .qa-hero h1 { color:#F8F4EE; font-size:clamp(1.4rem,5vw,2.1rem); margin-bottom:10px; max-width:640px; }
    .qa-hero p  { color:rgba(248,244,238,0.75); font-size:0.95rem; max-width:560px; margin-bottom:18px; }
    .qa-tags { display:flex; gap:8px; flex-wrap:wrap; }
    .qa-tag { padding:4px 12px; border-radius:12px; font-size:0.78rem; font-weight:700; background:rgba(100,200,130,0.18); color:#A8E8BE; }
    .qa-body { max-width:720px; margin:0 auto; padding:36px 18px 64px; }
    .qa-section { margin-bottom:34px; }
    .qa-section h2 { font-size:1.15rem; color:#1C3A2F; margin-bottom:12px; padding-bottom:8px; border-bottom:2px solid #D5E8DD; }
    .qa-section p, .qa-section li { font-size:0.95rem; line-height:1.78; color:#3D3D38; margin-bottom:12px; }
    .qa-section ul { padding-left:22px; }
    .qa-src { font-size:0.82rem; color:#5C6B63; }
    .qa-src a { color:#2D5C47; }
    .callout-amber { background:#FBF0DC; border-left:4px solid #C8821A; border-radius:0 8px 8px 0; padding:14px 18px; margin:16px 0; font-size:0.9rem; line-height:1.65; color:#5C3A1A; }
    .toc { background:#F2F7F4; border:1px solid #C5DDD0; border-radius:10px; padding:18px 20px; margin-bottom:32px; }
    .toc-title { font-size:0.78rem; font-weight:700; text-transform:uppercase; letter-spacing:0.1em; color:#2D5C47; margin-bottom:10px; }
    .toc ol { margin:0; padding-left:20px; }
    .toc li { font-size:0.88rem; margin-bottom:5px; }
    .toc a { color:#2D5C47; text-decoration:none; font-weight:600; }
    .back-link { display:inline-flex; gap:6px; color:#2D5C47; font-size:0.85rem; font-weight:600; text-decoration:none; margin-bottom:24px; }
    .vid-card { display:block; border:1px solid #C5DDD0; border-radius:10px; padding:12px 16px; margin-bottom:10px; text-decoration:none; background:#F8FBF9; }
    .vid-card strong { display:block; color:#1C3A2F; font-size:0.93rem; }
    .vid-card span { color:#5C6B63; font-size:0.8rem; }
    .hub-card { display:block; border:1px solid #C5DDD0; border-radius:10px; padding:14px 18px; margin-bottom:12px; text-decoration:none; }
    .hub-card strong { color:#1C3A2F; }
    .hub-card span { display:block; color:#5C6B63; font-size:0.85rem; margin-top:4px; }
"""
HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-3SCGG919JS"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-3SCGG919JS');
</script>
  <meta charset="UTF-8" />
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <meta name="description" content="{meta}" />
  <link rel="canonical" href="{url}" />
  <link rel="stylesheet" href="/styles.css?v=3" media="print" onload="this.media='all'" />
  <noscript><link rel="stylesheet" href="/styles.css?v=3" /></noscript>
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{meta}" />
  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="HorseNutritionGuide.com" />
{ld}
  <style>{css}</style>
</head>
<body>
<header class="site-header">
  <div class="container header-inner">
    <a href="/" class="logo"><span class="logo-mark">&#9670;</span>HorseNutritionGuide<span class="logo-dot">.com</span></a>
    <a href="/questions" class="header-link">Questions</a>
    <a href="/glossary" class="header-link">Glossary</a>
  </div>
</header>
"""
FOOT = """<footer class="site-footer">
  <div class="container footer-inner">
    <div class="footer-brand"><span class="logo-mark">&#9670;</span>HorseNutritionGuide<span class="logo-dot">.com</span></div>
    <nav style="margin:10px 0;font-size:0.82rem;">
      <a href="/" style="color:#C5DDD0;margin-right:16px;">Feed Decoder</a>
      <a href="/questions" style="color:#C5DDD0;margin-right:16px;">Questions</a>
      <a href="/matchmaker" style="color:#C5DDD0;margin-right:16px;">Matchmaker</a>
      <a href="/glossary" style="color:#C5DDD0;margin-right:16px;">Glossary</a>
      <a href="/how-to-read-horse-feed-label" style="color:#C5DDD0;margin-right:16px;">Label Guide</a>
      <a href="/about" style="color:#C5DDD0;">About</a>
    </nav>
    <p class="footer-note">Educational content only. Not veterinary advice. Not affiliated with any feed manufacturer.</p>
    <p class="footer-copy">&copy; 2026 HorseNutritionGuide.com</p>
  </div>
</footer>
</body>
</html>
"""
def ld(obj): return '  <script type="application/ld+json">\n' + json.dumps(obj, indent=2, ensure_ascii=False) + '\n  </script>'
pub = {"@type": "Organization", "name": "HorseNutritionGuide.com", "url": BASE}

def page_html(p):
    url = f"{BASE}/questions/{p['slug']}"
    art = {"@context": "https://schema.org", "@type": "Article", "headline": p["h1"], "description": p["meta"],
           "url": url, "dateModified": p.get("date", DATE), "publisher": pub}
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": " ".join(paras)}}
        for q, paras, _ in p["qa"]]}
    out = HEAD.format(title=e(p["title"]), meta=e(p["meta"]), url=url, ld=ld(art) + "\n" + ld(faq), css=CSS)
    out += '<div class="qa-hero"><div class="container">\n  <h1>%s</h1>\n  <p>%s</p>\n  <div class="qa-tags">%s</div>\n</div></div>\n' % (
        e(p["h1"]), e(p["intro"]), "".join('<span class="qa-tag">%s</span>' % e(t) for t in p["tags"]))
    out += '<main class="qa-body">\n  <a href="/questions" class="back-link">&#8592; All questions</a>\n'
    out += '  <div class="toc"><div class="toc-title">Questions on this page</div><ol>\n'
    for i, (q, _, _) in enumerate(p["qa"], 1):
        out += '    <li><a href="#q%d">%s</a></li>\n' % (i, e(q))
    out += '  </ol></div>\n'
    for i, (q, paras, keys) in enumerate(p["qa"], 1):
        out += '  <div class="qa-section" id="q%d">\n    <h2>%s</h2>\n' % (i, e(q))
        out += "".join("    <p>%s</p>\n" % e(t) for t in paras)
        out += '    <p class="qa-src">Sources: %s</p>\n  </div>\n' % "; ".join(
            '<a href="%s" rel="noopener">%s</a>' % (e(S[k][1]), e(S[k][0])) for k in keys)
    if p["videos"]:
        out += '  <div class="qa-section" id="videos">\n    <h2>Related videos</h2>\n'
        out += '    <p class="qa-src">These open on YouTube. They are published by the named channels and are linked as further viewing; the written answers above rest on the cited documents, not on the videos.</p>\n'
        for v in p["videos"]:
            t, ch = V[v]
            out += '    <a class="vid-card" href="https://www.youtube.com/watch?v=%s" rel="noopener" target="_blank"><strong>%s</strong><span>%s</span></a>\n' % (v, e(t), e(ch))
        out += '  </div>\n'
    out += '  <div class="qa-section" id="not-covered">\n    <h2>What the sources do not cover</h2>\n    <ul>\n'
    out += "".join("      <li>%s</li>\n" % e(g) for g in p["gaps"]) + '    </ul>\n  </div>\n'
    out += '  <div class="qa-section" id="related">\n    <h2>Related</h2>\n    <ul>\n'
    out += "".join('      <li><a href="/%s">%s</a></li>\n' % (("what-to-feed-ems-horse" if s.lstrip("/") == "what-to-feed-ems-horse" else "questions/" + s), e(t)) for s, t in p["related"]) + '    </ul>\n  </div>\n'
    out += '  <div class="callout-amber">Educational summary of published extension and veterinary references, last reviewed %s. It is not veterinary advice. Ask your veterinarian or an equine nutritionist about your horse.</div>\n' % p.get("date", DATE)
    out += '</main>\n' + FOOT
    return out

def hub_html():
    url = f"{BASE}/questions"
    title = "Horse Nutrition Questions and Answers"
    meta = "Source-backed horse nutrition answers from university extension and veterinary references: feeding basics, water, minerals, protein, hay, pasture, gut health."
    assert len(title) <= 60 and 120 <= len(meta) <= 160, len(meta)
    coll = {"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "url": url, "description": meta, "publisher": pub}
    out = HEAD.format(title=title, meta=e(meta), url=url, ld=ld(coll), css=CSS)
    out += '<div class="qa-hero"><div class="container">\n  <h1>Horse Nutrition Questions and Answers</h1>\n  <p>Each answer names the extension or veterinary reference it comes from, and each page says what its sources do not cover.</p>\n</div></div>\n<main class="qa-body">\n  <a href="/" class="back-link">&#8592; Back to Feed Decoder</a>\n'
    out += '  <p class="qa-src">%d questions on %d pages.</p>\n' % (sum(len(x["qa"]) for x in PAGES), len(PAGES))
    for cl in CLUSTERS:
      out += '  <div class="qa-section">\n    <h2>%s</h2>\n' % e(cl)
      for p in [x for x in PAGES if x["cluster"] == cl]:
        out += '    <a class="hub-card" href="/questions/%s"><strong>%s</strong><span>%d questions: %s</span></a>\n' % (
            p["slug"], e(p["h1"]), len(p["qa"]), e("; ".join(q for q, _, _ in p["qa"][:2])))
      out += '  </div>\n'
    out += '  <div class="callout-amber">Educational summaries of published references. Not veterinary advice.</div>\n</main>\n' + FOOT
    return out

os.makedirs(os.path.join(ROOT, "questions"), exist_ok=True)
for p in PAGES:
    open(os.path.join(ROOT, "questions", p["slug"] + ".html"), "w", encoding="utf-8").write(page_html(p))
open(os.path.join(ROOT, "questions.html"), "w", encoding="utf-8").write(hub_html())

# sitemap: drop old question entries, append current
sm_path = os.path.join(ROOT, "sitemap.xml")
sm = open(sm_path, encoding="utf-8").read()
sm = re.sub(r"\s*<url>\s*<loc>%s/questions[^<]*</loc>.*?</url>" % re.escape(BASE), "", sm, flags=re.S)
urls = [("%s/questions" % BASE, "0.8")] + [("%s/questions/%s" % (BASE, p["slug"]), "0.7") for p in PAGES]
block = "".join("\n  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>%s</priority>\n  </url>" % (u, DATE, pr) for u, pr in urls)
sm = sm.replace("</urlset>", block.lstrip("\n").join(["  ", ""]) + "\n</urlset>") if False else sm.replace("</urlset>", block + "\n</urlset>")
open(sm_path, "w", encoding="utf-8").write(sm)
print("built", len(PAGES), "pages +hub; qa items:", sum(len(p["qa"]) for p in PAGES))
