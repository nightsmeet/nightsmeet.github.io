#!/usr/bin/env python3
"""Build blog/en/ from the Chinese pages in blog/ and the translations in blog-tools/en/*.txt.
Also links each Chinese page to its English version. Safe to run again.  usage: python3 blog-tools/build_en.py"""
import glob, html, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from segments import load, runs, text_of
BLOG = os.path.join(os.path.dirname(HERE), "blog"); EN = os.path.join(BLOG, "en")
BASE = "https://nightsmeet.github.io/blog/"; NAME = "Lao Yanrou's Travel Blog"
SERIES = [("火舞西班牙", "Spain: Fire and Flamenco"), ("哈布斯堡荣光", "The Glory of the Habsburgs"),
          ("意大利朝圣", "An Italian Pilgrimage"), ("徜徉法兰西", "Wandering Through France"),
          ("英国大学路", "The British University Trail"), ("", "Other Writing")]
e = lambda x: html.escape(x, quote=True)
os.makedirs(os.path.join(EN, "posts"), exist_ok=True)
rd = lambda p: open(p, encoding="utf-8").read()
def wr(p, t): open(p, "w", encoding="utf-8").write(t)

def css(t):
    c = re.search(r"<style>(.*?)</style>", t, re.S).group(1)
    c = c.replace(".about+.about{margin-right:14px}\n", "")
    return c.replace('--serif:"Songti SC"', '--serif:Georgia,"Times New Roman","Songti SC"').replace("text-align:justify", "text-align:left") + \
        "\n.about+.about{margin-right:14px}\n"

def page(title, desc, path, zhpath, style, body, image=None, kind="article"):
    m = [f'<meta name="description" content="{e(desc)}">', f'<link rel="canonical" href="{BASE}{path}">',
         f'<link rel="alternate" hreflang="en" href="{BASE}{path}">', f'<link rel="alternate" hreflang="zh-CN" href="{BASE}{zhpath}">',
         f'<meta property="og:type" content="{kind}">', f'<meta property="og:site_name" content="{e(NAME)}">',
         f'<meta property="og:title" content="{e(title)}">', f'<meta property="og:description" content="{e(desc)}">',
         f'<meta property="og:url" content="{BASE}{path}">', f'<meta name="twitter:card" content="{"summary_large_image" if image else "summary"}">']
    if image: m += [f'<meta property="og:image" content="{image}">', f'<meta name="twitter:image" content="{image}">']
    t = title if title == NAME or title.endswith(NAME) else f"{title} - {NAME}"
    return f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n' + \
        "\n".join(m) + f"\n<title>{e(t)}</title><style>{style}</style></head>\n<body>{body}</body></html>\n"

posts, errors = [], []
for f in sorted(glob.glob(os.path.join(HERE, "en", "*.txt"))):
    slug = os.path.basename(f)[:-4]; raw = rd(os.path.join(BLOG, "posts", slug + ".html")); s = load(os.path.join(BLOG, "posts", slug + ".html"))
    tr = {k: v.strip() for k, v in (l.split("|", 1) for l in rd(f).splitlines() if l.strip())}
    body = s.select_one(".body"); rs = runs(body)
    want = {str(i) for i in range(len(rs))} | {"T"}
    if set(tr) != want: errors.append(f"{slug}: missing {sorted(want-set(tr))} extra {sorted(set(tr)-want)}"); continue
    for i, r in enumerate(rs):
        par = r[0].parent
        if tr[str(i)] != "[omit]": r[0].insert_before(tr[str(i)])  # [omit] = left out of the English version on purpose
        for n in r: n.extract()
        if tr[str(i)] == "[omit]" and par.name == "p" and not par.get_text(strip=True) and not par.find("img"): par.decompose()
    for g in body.select(".gone"): g.string = "(The original photo has been lost)"
    for im in body.find_all("img"):
        im["src"] = im["src"].replace("../img/", "../../img/"); c = im.find_parent("figure"); c = c and c.find("figcaption"); im["alt"] = c.get_text() if c else ""
    left = re.findall(r"[\u4e00-\u9fff]+", str(body) + tr["T"])
    if left: errors.append(f"{slug}: Chinese left {left[:5]}")
    zt = s.h1.get_text(); ser = next(n for k, n in SERIES if k in zt)
    c2 = load(os.path.join(BLOG, "posts", slug + ".html"))  # fresh copy only for meta
    meta = c2.select_one(".meta"); time = re.search(r"\d{4}-\d\d-\d\d( \d\d:\d\d)?", meta.get_text()).group(0)
    im = body.find("img"); paras = [tr[str(i)] for i in range(len(rs)) if tr[str(i)] != "[omit]"]
    long_ = [x for x in paras if len(x) > 90]
    posts.append(dict(slug=slug, title=tr["T"], body=body.decode_contents(), time=time, series=ser, sina=meta.a["href"], css=css(raw),
                      img=im and im["src"].split("/")[-1], text=" ".join(paras), desc=(long_[0] if long_ else tr["T"])))
if errors: sys.exit("\n".join(errors))
posts.sort(key=lambda p: p["time"])
cut = lambda t, n: t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(",.;:") + "…"

for i, p in enumerate(posts):
    nav = ""
    if i: q = posts[i-1]; nav += f'<a href="{q["slug"]}.html">← {e(q["title"])}</a>'
    if i+1 < len(posts): q = posts[i+1]; nav += f'<a class="r" href="{q["slug"]}.html">{e(q["title"])} →</a>'
    url = f"{BASE}en/posts/{p['slug']}.html"; btn = f'<button class="copy" type="button" data-url="{url}">🔗 Copy link</button>'
    js = re.search(r'<div class="toast".*</script>', rd(os.path.join(BLOG, "posts", p["slug"] + ".html")), re.S).group(0)
    js = js.replace("链接已复制", "Link copied").replace("请长按复制本文链接：", "Press and hold to copy the link:")
    b = f"""<div class="wrap">
<header class="site"><a class="name" href="../">{NAME}</a><a class="about" href="../about.html">About</a><a class="about" href="../../posts/{p['slug']}.html" hreflang="zh-CN" lang="zh-CN">中文</a></header>
<article><h1>{e(p['title'])}</h1>
<div class="meta">Lao Yanrou · {p['time'][:10]} · <a href="../../posts/{p['slug']}.html">Chinese original</a></div>
{btn}
<div class="body">{p['body']}</div>
<div class="endcopy">{btn}</div></article>
<nav class="pn">{nav}</nav>
<footer>Translated from the Chinese original with the help of AI. Prices, opening hours and transport are as they were at the time of the trip. <a href="../">All posts</a> · <a href="../about.html">About / Contact</a></footer></div>
{js}"""
    wr(os.path.join(EN, "posts", p["slug"] + ".html"), page(p["title"], cut(p["desc"], 155), f"en/posts/{p['slug']}.html", f"posts/{p['slug']}.html", p["css"], b, p["img"] and f"{BASE}img/{p['img']}"))

# index
total = len(glob.glob(os.path.join(BLOG, "posts", "*.html"))); zi = rd(os.path.join(BLOG, "index.html")); items, links = [], []
for gi, (_, n) in enumerate(SERIES):
    ps = [p for p in posts if p["series"] == n]
    if not ps: continue
    links.append(f'<a href="#s{gi}">{e(n)}</a>')
    items.append(f'<h2 class="yr" id="s{gi}">{e(n)} <small style="color:var(--muted);font-size:14px">{ps[0]["time"][:4]} · {len(ps)} post{"s" if len(ps)>1 else ""}</small></h2><ul class="list">')
    for p in ps:
        th = f'<img src="../img/{p["img"]}" alt="" loading="lazy">' if p["img"] else ""
        t = p["title"].split(", ", 1)[1] if p["title"].startswith(n + ", ") else p["title"]
        x = f'<span class="x">{e(cut(p["desc"], 110))}</span>' if p["desc"] != p["title"] else ""
        items.append(f'<li data-s="{e((p["title"]+" "+p["text"]).lower())}"><a href="posts/{p["slug"]}.html"><span class="t">{e(t)}</span>{x}</a>{th}</li>')
    items.append("</ul>")
js = re.search(r"<script>.*</script>", zi, re.S).group(0); js = re.sub(r"`找到 \$\{n\} 篇`", "`${n} found`", js)
part = "" if len(posts) >= total else f" · {len(posts)} of {total} posts translated so far"
b = f"""<div class="wrap">
<header class="site"><a class="about" href="about.html">About</a><a class="about" href="../" hreflang="zh-CN" lang="zh-CN">中文</a><div class="name">{NAME}</div>
<div class="sub">A Chinese traveller's journeys through Europe, 2015–2020{part}</div></header>
<input class="search" id="q" type="search" placeholder="Search titles and text…">
<div class="count" id="c"></div>
<div class="years">{''.join(links)}</div>
<div id="all">{''.join(items)}</div>
<footer>Translated from the Chinese originals with the help of AI. <a href="about.html">About / Contact</a></footer></div>
{js}"""
cov = next((f"{BASE}img/{p['img']}" for p in reversed(posts) if p["img"]), None)
wr(os.path.join(EN, "index.html"), page(NAME, "A Chinese traveller's journeys through Britain, France, Italy, Austria, the Czech Republic and Spain, in words and photographs.", "en/", "", css(zi), b, cov, "website"))

# about
za = rd(os.path.join(BLOG, "about.html")); js = re.search(r"<script>.*</script>", za, re.S).group(0)
b = f"""<div class="wrap">
<header class="site"><a class="name" href="./">{NAME}</a><a class="about" href="../about.html" hreflang="zh-CN" lang="zh-CN">中文</a></header>
<article><h1>About</h1>
<div class="body">
<p>I'm Lao Yanrou. This blog collects the travel notes I wrote on journeys through Europe between 2015 and 2020: Britain, France, Italy, the old Habsburg lands and Spain. There are {total} posts in all, first published in Chinese on Sina Blog and now kept here for good.</p>
<p>If something you read here raises a question, or you'd just like to say hello, please write to me:</p>
<p class="mail"><span id="m">(Please turn on JavaScript to see the email address)</span>
<noscript>nightsmeethy [at] gmail [dot] com</noscript></p>
</div></article>
<footer><a href="./">All posts</a></footer></div>
{js}"""
wr(os.path.join(EN, "about.html"), page("About", "About Lao Yanrou's European travel blog, and how to get in touch.", "en/about.html", "about.html", css(za), b, kind="website"))

# Chinese pages: switch link + hreflang
def patch(path, zh, en, link, anchor):
    t = rd(path); t = re.sub(r'<a class="about en"[^>]*>English</a>', "", t); t = re.sub(r'<link rel="alternate" hreflang[^>]*>\n', "", t)
    t = t.replace(".about+.about{margin-right:14px}\n", "")
    alt = f'<link rel="alternate" hreflang="zh-CN" href="{BASE}{zh}">\n<link rel="alternate" hreflang="en" href="{BASE}{en}">\n'
    assert t.count(anchor) == 1, path
    t = t.replace(anchor, anchor + f'<a class="about en" href="{link}" hreflang="en" lang="en">English</a>')
    t = t.replace('<meta property="og:type"', alt + '<meta property="og:type"', 1).replace("</style>", ".about+.about{margin-right:14px}\n</style>", 1)
    wr(path, t)
for p in posts:
    patch(os.path.join(BLOG, "posts", p["slug"] + ".html"), f"posts/{p['slug']}.html", f"en/posts/{p['slug']}.html", f"../en/posts/{p['slug']}.html", '<a class="about" href="../about.html">关于我</a>')
patch(os.path.join(BLOG, "index.html"), "", "en/", "en/", '<a class="about" href="about.html">关于我</a>')
patch(os.path.join(BLOG, "about.html"), "about.html", "en/about.html", "en/about.html", '<a class="name" href="./">老腌肉的博客</a>')

# sitemap
sp = os.path.join(BLOG, "sitemap.xml"); t = re.sub(r"<url><loc>[^<]*/blog/en/.*?</url>\n", "", rd(sp))
add = "".join(f"<url><loc>{BASE}{u}</loc></url>\n" for u in ["en/", "en/about.html"] + [f"en/posts/{p['slug']}.html" for p in posts])
wr(sp, t.replace("</urlset>", add + "</urlset>"))
print("translated", len(posts), "of", total)
