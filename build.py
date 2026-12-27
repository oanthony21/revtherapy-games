#!/usr/bin/env python3
"""Rev.Therapy Games: builds one page per game from data/games/*.json.

Usage:  python3 build.py
Output: <slug>/index.html for each game, index.html (games list),
        sitemap.xml, robots.txt. Images live in img/<slug>/.
"""
import json, glob, os, html, datetime, re

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = json.load(open(os.path.join(ROOT, "site.json"), encoding="utf-8"))
E = lambda s: html.escape(str(s), quote=True)

ICONS = {
    "genre": '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="2"/><path d="M3.5 10h6M14.5 10h6M12 14v7"/></svg>',
    "view": '<svg viewBox="0 0 24 24"><path d="M12 2l9 5v10l-9 5-9-5V7z"/><path d="M12 22V12M3 7l9 5 9-5"/></svg>',
    "platform": '<svg viewBox="0 0 24 24"><rect x="2" y="3" width="20" height="13" rx="1"/><path d="M8 21h8M12 16v5"/></svg>',
}


def load_games():
    games = []
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "games", "*.json"))):
        g = json.load(open(f, encoding="utf-8"))
        g.setdefault("order", 99)
        games.append(g)
    return sorted(games, key=lambda g: (g["order"], g["title"]))


def play_link(g):
    url = g["play_url"]
    return url + ("&" if "?" in url else "?") + SITE["utm"]


def img(g, name):
    return f"/img/{g['slug']}/{name}"


def head(title, desc, url, image, extra=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{E(url)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(url)}">
<meta property="og:image" content="{E(image)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%230d0d0d'/%3E%3Ctext x='16' y='24' font-family='Arial' font-weight='900' font-style='italic' font-size='22' fill='%23E03E2D' text-anchor='middle'%3ER%3C/text%3E%3C/svg%3E">
<link rel="stylesheet" href="/assets/style.css">
<script defer src="https://cloud.umami.is/script.js" data-website-id="{E(SITE['umami_id'])}"></script>
{extra}
</head>
<body>"""


def nav():
    s = SITE
    return f"""<nav><div class="wrap">
 <a class="logo" href="{s['home_url']}"><span class="r">R</span><span class="n it">REV.<b>THERAPY</b></span></a>
 <button class="burger" aria-label="Menu" onclick="document.querySelector('.links').classList.toggle('open')">&#9776;</button>
 <div class="links">
  <a href="{s['cars_url']}">Car Vault</a>
  <a href="{s['lab_url']}">Garage Lab</a>
  <a class="on" href="/">Games</a>
  <a href="{s['walls_url']}">Wallpapers</a>
  <a href="{s['videos_url']}">Videos</a>
  <a href="{s['blog_url']}">Blog</a>
  <a href="{s['gear_url']}">Gear</a>
 </div>
</div></nav>"""


def footer():
    return f"""<div class="wrap"><div class="sub">
 <div><h3 class="it">Join the garage</h3><p>New articles, car stories and the games worth your time.</p></div>
 <a class="btn2" href="{SITE['subscribe_url']}" data-umami-event="subscribe-open">Subscribe</a>
</div></div>
<footer><div class="wrap">
 <span>&copy; {datetime.date.today().year} Rev.Therapy &middot; Every car has a soul</span>
 <span>Games are made and hosted by their creators. Rev.Therapy links to them.</span>
</div></footer>"""


def game_page(g, games):
    url = f"{SITE['base_url']}/{g['slug']}/"
    # optional per game: seo_title, seo_desc, next (slugs shown right under Play, plus the Dream Garage), faq ([question, answer])
    title = g.get("seo_title") or f"{g['title']}: Free Browser {g['genre']} Game | Rev.Therapy Games"
    desc = g.get("seo_desc") or g["tagline"] + " Free to play in your browser, no download. Controls, screenshots and our take."
    cover = img(g, g["images"]["cover"])
    play = play_link(g)
    rel = datetime.date.fromisoformat(g["released"]).strftime("%-d %b %Y") if g.get("released") else ""

    ld = {
        "@context": "https://schema.org", "@type": "VideoGame",
        "name": g["title"], "url": url, "description": g["tagline"],
        "image": SITE["base_url"] + cover,
        "screenshot": [SITE["base_url"] + img(g, s) for s in g["images"]["shots"]],
        "genre": g["genre"], "gamePlatform": "Web browser",
        "applicationCategory": "Game", "operatingSystem": "Any (desktop browser)" if not g.get("mobile") else "Any",
        "author": {"@type": "Person", "name": g["creator"]["name"], "url": g["creator"]["url"]},
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    }
    if g.get("released"):
        ld["datePublished"] = g["released"]
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Games", "item": SITE["base_url"] + "/"},
        {"@type": "ListItem", "position": 2, "name": g["title"], "item": url}]}
    extra = (f'<script type="application/ld+json">{json.dumps(ld)}</script>\n'
             f'<script type="application/ld+json">{json.dumps(crumbs)}</script>')

    about = "\n".join(f"    <p>{E(p)}</p>" for p in g["about"])
    keys = "\n".join(f'     <div class="box key"><div class="kc">{E(k)}</div>{E(a)}</div>' for k, a in g["controls"])
    shots = "\n".join(
        f'     <button class="shot" data-src="{img(g, s)}" aria-label="Open screenshot {i+1}">'
        f'<img class="fill" src="{img(g, s)}" alt="{E(g["title"])} screenshot {i+1}" loading="lazy" width="1280" height="720"></button>'
        for i, s in enumerate(g["images"]["shots"]))
    likes = "".join(f"<li>+ {E(x)}</li>" for x in g["likes"])
    watch = "".join(f"<li>&ndash; {E(x)}</li>" for x in g["watch"])
    tips = ""
    if g.get("tips"):
        tips = '   <section class="sec">\n    <h2 class="it">Tips</h2>\n    <ul class="tips">' + \
            "".join(f"<li>{E(t)}</li>" for t in g["tips"]) + "</ul>\n   </section>"

    faq = ""
    if g.get("faq"):
        faq = '   <section class="sec">\n    <h2 class="it">Questions</h2>\n    <div class="faq">\n' + \
            "\n".join(f'     <h3>{E(q)}</h3>\n     <p>{E(a)}</p>' for q, a in g["faq"]) + "\n    </div>\n   </section>"
    nxt = ""
    if g.get("next"):
        by = {o["slug"]: o for o in games}
        row = lambda href, src, alt, name, line, to: (
            f'    <a href="{href}" data-umami-event="game-next" data-umami-event-to="{to}"><img src="{src}" alt="{E(alt)}" loading="lazy" width="640" height="360">'
            f'<span><b>{E(name)}</b><small>{E(line)}</small></span></a>')
        rows = [row(f"/{s}/", img(by[s], by[s]["images"]["cover"]), by[s]["title"] + " cover", by[s]["title"], by[s].get("card_pitch", by[s]["genre"]), s) for s in g["next"]]
        rows.append(row(SITE["cars_url"] + "/garage/", "/assets/garage-tile.webp", "Dream Garage", "Dream Garage", "You have $1M. Which cars do you buy?", "garage"))
        nxt = '   <div class="next">\n    <h2 class="it">Done driving? Try these</h2>\n    <div class="nx">\n' + "\n".join(rows) + "\n    </div>\n   </div>\n"

    others = [o for o in games if o["slug"] != g["slug"]][:4]
    if others:
        more = "\n".join(
            f'    <a class="g" href="/{o["slug"]}/"><div class="img"><img class="fill" src="{img(o, o["images"]["cover"])}" alt="{E(o["title"])}" loading="lazy"></div>'
            f'<div class="t"><div><b>{E(o["title"])}</b><small>{E(o["genre"])}</small></div><span class="arr"></span></div></a>'
            for o in others)
    else:
        more = '    <div class="soon">More games are on the way.</div>'
    mobile_warn = "" if g.get("mobile") else \
        '    <div class="mobile-warn">Desktop only: it needs a keyboard. Save this page and play it on your computer.</div>'
    dev = "&#128421; Desktop game" if not g.get("mobile") else "&#128241; Desktop &amp; mobile"

    return head(title, desc, url, SITE["base_url"] + cover, extra) + f"""
{nav()}
<header class="hero">
 <img src="/assets/hero.jpg" alt="" fetchpriority="high">
 <div class="wrap">
  <div class="crumb"><a href="/">Games</a> &nbsp;&rsaquo;&nbsp; <b>{E(g['title'])}</b></div>
  <div class="pill"><span class="it">{E(g['genre'])}</span></div>
  <h1 class="it">{E(g['title'])}</h1>
  <p>{E(g['tagline'])}</p>
 </div>
</header>

<main class="wrap">
 <div class="layout">
  <div>
   <div class="box player">
    <a class="cover" href="{E(play)}" target="_blank" rel="noopener" data-umami-event="game-play" data-umami-event-game="{g['slug']}">
     <img class="fill" src="{cover}" alt="{E(g['title'])} cover" width="1280" height="720">
     <div class="ov"><span>Play now &#8599;</span></div>
    </a>
    <div class="status"><span class="free">{E(g.get('status', g['price'] + ' · No download'))}</span><span class="dev">{dev}</span></div>
    <a class="cta" href="{E(play)}" target="_blank" rel="noopener" data-umami-event="game-play" data-umami-event-game="{g['slug']}">
     <span class="it"><svg viewBox="0 0 24 24" fill="#fff"><path d="M6 4l14 8-14 8z"/></svg>Play now</span>
    </a>
    <p class="cta-note">Opens the official game site in a new tab &middot; made by <a href="{E(g['creator']['url'])}" target="_blank" rel="noopener">{E(g['creator']['name'])}</a></p>
{mobile_warn}
   </div>
{nxt}
   <div class="tiles">
    <div class="box tile">{ICONS['genre']}<div><small>Genre</small><b>{E(g['genre'])}</b></div></div>
    <div class="box tile">{ICONS['view']}<div><small>View</small><b>{E(g['view'])}</b></div></div>
    <div class="box tile">{ICONS['platform']}<div><small>Platform</small><b>{E(g['platform'])}</b></div></div>
   </div>

   <section class="sec">
    <h2 class="it">About the game</h2>
{about}
    {f'<p style="color:var(--mut);font-size:14px">Released {rel} &middot; {E(g["price"])} in your browser</p>' if rel else ''}
   </section>

   <section class="sec">
    <h2 class="it">Controls</h2>
    {f'<p class="cnote">&#128241; {E(g["controls_note"])}</p>' if g.get("controls_note") else ''}
    <div class="keys">
{keys}
    </div>
   </section>

   <section class="sec">
    <h2 class="it">Screenshots</h2>
    <div class="shots">
{shots}
    </div>
   </section>

   <section class="sec">
    <h2 class="it">Our take</h2>
    <div class="box take">
     <p>{E(g['take'])}</p>
     <div class="verdict">
      <div class="plus"><b>We like</b><ul>{likes}</ul></div>
      <div class="minus"><b>Watch out</b><ul>{watch}</ul></div>
     </div>
    </div>
   </section>
{tips}{chr(10) + faq if faq else ""}
  </div>

  <aside>
   <div class="box more">
    <h3 class="it">More driving games</h3>
{more}
   </div>
   <div class="box explore">
    <img src="/assets/promo.jpg" alt="" loading="lazy">
    <div class="in">
     <h3 class="it">Explore<br><em>more games</em></h3>
     <p>The driving and racing games we rate, free in your browser.</p>
     <a class="btn2" href="/">Browse games &rarr;</a>
    </div>
   </div>
  </aside>
 </div>
</main>

<div id="lb"></div>
{footer()}
<script>
var lb=document.getElementById('lb');
document.querySelectorAll('.shot').forEach(function(s){{s.onclick=function(){{lb.innerHTML='<img src="'+s.dataset.src+'" alt="">';lb.classList.add('on')}}}});
lb.onclick=function(){{lb.classList.remove('on')}};
document.addEventListener('keydown',function(e){{if(e.key==='Escape')lb.classList.remove('on')}});
</script>
</body>
</html>
"""


def index_page(games):
    url = SITE["base_url"] + "/"
    title = "Free Browser Driving & Racing Games | Rev.Therapy Games"
    desc = "The free driving and racing games we actually rate. Play in your browser, no download: controls, screenshots and our honest take on each."
    cards = "\n".join(
        f'  <a class="card" href="/{g["slug"]}/"><div class="img"><img class="fill" src="{img(g, g["images"]["cover"])}" alt="{E(g["title"])}" loading="lazy" width="1280" height="720"></div>'
        f'<div class="t"><div class="tg">{E(g["genre"])} &middot; {E(g["platform"])}</div><h3 class="it">{E(g["title"])}</h3><p>{E(g.get("card_pitch", g["tagline"]))}</p></div></a>'
        for g in games)
    left = SITE.get("games_total", 0) - len(games)
    if left > 0:
        cards += f'\n  <div class="card ph">{left} more game{"s" if left > 1 else ""} landing soon</div>'
    image = SITE["base_url"] + (img(games[0], games[0]["images"]["cover"]) if games else "/assets/hero.jpg")
    return head(title, desc, url, image) + f"""
{nav()}
<header class="hero">
 <img src="/assets/hero.jpg" alt="" fetchpriority="high">
 <div class="wrap">
  <div class="pill"><span class="it">Free &middot; In your browser</span></div>
  <h1 class="it">Driving games</h1>
  <p>The browser driving and racing games we actually rate.</p>
 </div>
</header>
<main class="wrap">
 <p class="intro">Every game here is free and runs in your browser. Each page has the controls, real screenshots and our take, and Play now opens the game on its creator's site.</p>
 <div class="grid">
{cards}
 </div>
</main>
{footer()}
</body>
</html>
"""


def main():
    games = load_games()
    # sitemap dates only move for pages that really changed
    today, sm_path = datetime.date.today().isoformat(), os.path.join(ROOT, "sitemap.xml")
    dates = dict(re.findall(r"<loc>(.*?)</loc><lastmod>(.*?)</lastmod>", open(sm_path).read())) if os.path.exists(sm_path) else {}

    def write(url, path, text):
        if not os.path.exists(path) or open(path, encoding="utf-8").read() != text:
            dates[url] = today
            open(path, "w", encoding="utf-8").write(text)
    for g in games:
        out = os.path.join(ROOT, g["slug"])
        os.makedirs(out, exist_ok=True)
        write(f"{SITE['base_url']}/{g['slug']}/", os.path.join(out, "index.html"), game_page(g, games))
    write(SITE["base_url"] + "/", os.path.join(ROOT, "index.html"), index_page(games))
    urls = [SITE["base_url"] + "/"] + [f"{SITE['base_url']}/{g['slug']}/" for g in games]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
        "".join(f"  <url><loc>{u}</loc><lastmod>{dates.get(u, today)}</lastmod></url>\n" for u in urls) + "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(sm)
    open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE['base_url']}/sitemap.xml\n")
    print(f"Built {len(games)} game page(s) + index; {len(urls)} sitemap URLs")


if __name__ == "__main__":
    main()
