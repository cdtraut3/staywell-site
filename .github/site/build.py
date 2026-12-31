#!/usr/bin/env python3
"""Builds the StayWell marketing pages. Run from anywhere: python3 .github/site/build.py

Edit the page bodies in .github/site/pages/ and blog posts in .github/site/blog/, then run this.
It writes the .html files at the top of the repo, blog/ and sitemap.xml. This folder isn't published.
In page bodies: {{img name|alt}} is /img/name.webp, {{stores}} is the two download buttons,
{{soon before|after}} switches on LAUNCH in assets/site.js. FAQ and breadcrumb data for search
engines is generated from what's on the page, so it always matches.
"""
import datetime, hashlib, html, json, pathlib, re, struct
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SITE = "https://staywellsharetheload.com"
IOS = "https://apps.apple.com/us/app/staywell-share-the-load/id6784473745"
PLAY = "https://play.google.com/store/apps/details?id=com.staywellsharetheload.app"
INSTA = "https://www.instagram.com/staywell2026/"
# A new address whenever the file changes, so browsers never pair a new page with old styling.
ASSET = lambda n: f"/assets/{n}?v=" + hashlib.md5((ROOT / "assets" / n).read_bytes()).hexdigest()[:8]
TODAY = datetime.date.today().isoformat()
BLOG_DATE = "2026-12-31"

POSTS = sorted((HERE / "blog").glob("*.md"))  # unpublished posts wait in drafts/; move one to blog/ to publish it
F = ("Features", "/features")
PAGES = {  # file: (path, breadcrumb trail, title, description)
 "home": ("/", [], "StayWell: Share the Load | Household Management App for iPhone & Android",
  "StayWell is the household management app for iPhone and Android. Meals, chores, calendar, groceries, pantry and deliveries in one place, shared with everyone in your home, from busy families to first apartments."),
 "features": ("/features", ["Features"], "StayWell Features: Meals, Groceries, Chores, Calendar and More",
  "Meal planning, a grocery list that builds itself, chores, one shared calendar, a pantry tracker and Village, all in one app for your household on iPhone and Android."),
 "meal-planner": ("/meal-planner", [F, "Meal planner"], "Weekly Meal Planning App for Families and Couples | StayWell",
  "Plan breakfast, lunch and dinner for the whole week from your own recipes, then turn it into a grocery list. Shared with your partner on iPhone and Android."),
 "grocery-list-app": ("/grocery-list-app", [F, "Grocery list"], "Shared Grocery List App That Builds Itself | StayWell",
  "StayWell turns your meal plan into a shared grocery list, skips what you already have, and estimates your cart. Synced on both phones, iPhone or Android."),
 "chore-app": ("/chore-app", [F, "Chores"], "Chore App for Couples, Families and Roommates | StayWell",
  "Assign chores, rotate them fairly, or leave them open for whoever grabs them first. A shared chore list for every kind of home, on iPhone and Android."),
 "family-calendar": ("/family-calendar", [F, "Family calendar"], "Shared Family Calendar App with Tentative Plans | StayWell",
  "One shared calendar for the whole house. Pencil in a plan, and your partner gets notified right away and confirms they've seen it."),
 "pantry-tracker": ("/pantry-tracker", [F, "Pantry tracker"], "Pantry Inventory App That Fills Your Grocery List | StayWell",
  "Mark essentials as stocked, low or out. Anything low or out goes straight onto your shared grocery list, so you never run out of the basics."),
 "deliveries-and-subscriptions": ("/deliveries-and-subscriptions", [F, "Deliveries & subscriptions"], "Subscription and Delivery Organizer App | StayWell",
  "Keep every delivery and subscription in one shared list. See what's coming, get reminders before it arrives and manage each one in a tap, on iPhone and Android."),
 "village": ("/village", ["Village"], "Village: A Care Card App for Sitters and Grandparents | StayWell",
  "Give sitters and grandparents one always-current care card with routines, allergies and contacts. A text link and PIN, no app needed for sitters."),
 "couples": ("/couples", ["Couples"], "The App for Couples Who Share the Household Load | StayWell",
  "Meals, groceries, chores and the calendar in one shared app, so running the house isn't one partner's job. Free for you and your partner on iPhone and Android."),
 "on-your-own": ("/on-your-own", ["On your own"], "Meal Planner and Home Organizer for One | StayWell",
  "Living alone, or keeping your own groceries and chores in a shared place? Plan your meals, shop on a budget and remember the rest, free on iPhone and Android."),
 "pricing": ("/pricing", ["Pricing"], "StayWell Pricing: Start Free, Upgrade When You're Ready",
  "StayWell is free for you and one partner. Pro is $99.99 a year ($8.33/month) or $12.99 a month, covers your whole household and starts with a one-month free trial."),
 "our-story": ("/our-story", ["Our story"], "Our Story: Why Cody and Emma Built StayWell | StayWell",
  "StayWell started as two shared notes on our phones. Meet Cody and Emma Trautman, and read why we built an app to share the load at home."),
 "faq": ("/faq", ["FAQ"], "StayWell FAQ: Pricing, Sharing, Meals and Village",
  "Answers about StayWell pricing, inviting your partner, meal planning, groceries, chores and Village for sitters and caregivers."),
}
NAV = [("Features", "/features"), ('Village <span class="nav-tag soon" data-soon="Jan 1" data-live="New">Jan 1</span>', "/village"),
       ("Couples", "/couples"), ("On your own", "/on-your-own"), ("Pricing", "/pricing"), ("Our story", "/our-story"), ("FAQ", "/faq")]
FOOT = [("Features", [("Meal planner", "/meal-planner"), ("Grocery list", "/grocery-list-app"), ("Chores", "/chore-app"), ("Family calendar", "/family-calendar"), ("Pantry tracker", "/pantry-tracker"), ("Deliveries & subscriptions", "/deliveries-and-subscriptions"), ("Village", "/village")]),
        ("Who it's for", [("Couples", "/couples"), ("On your own", "/on-your-own"), ("Families", "/village")]),
        ("StayWell", [("Pricing", "/pricing"), ("Our story", "/our-story"), ("FAQ", "/faq")]+ ([("Blog", "/blog/")] if POSTS else [])),
        ("Help", [("Support", "/support"), ("Privacy", "/privacy"), ("Terms", "/terms"), ("Instagram", INSTA)])]
LOGO = '<svg class="logo%s" viewBox="-8 -6 140 192" fill="none" stroke="currentColor" stroke-width="%s" stroke-linecap="square" stroke-linejoin="miter" aria-hidden="true"><path d="M89.5 120.9 L89.5 69.5 L28.0 8.0 L28.0 178.3 L122.8 178.3 L122.8 63.1 L61.0 1.3 L41.1 21.1"/><path d="M0.9 178.3 L0.9 61.4 L28.0 34.3"/><path d="M48.9 178.3 L48.9 136.0 L74.2 136.0 L74.8 178.3"/></svg>'
SYMBOLS = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <symbol id="apple" viewBox="0 0 24 24"><path fill="currentColor" d="M16.4 12.6c0-2.6 2.1-3.8 2.2-3.9-1.2-1.8-3.1-2-3.7-2-1.6-.2-3.1.9-3.9.9-.8 0-2-.9-3.3-.9-1.7 0-3.3 1-4.2 2.5-1.8 3.1-.5 7.7 1.3 10.2.9 1.2 1.9 2.6 3.2 2.6 1.3-.1 1.8-.8 3.3-.8 1.6 0 2 .8 3.3.8 1.4 0 2.3-1.3 3.1-2.5 1-1.4 1.4-2.8 1.4-2.9-.1 0-2.7-1-2.7-4zM13.9 5c.7-.8 1.2-2 1-3.1-1 0-2.2.7-2.9 1.5-.6.7-1.2 1.9-1 3 1.1.1 2.2-.6 2.9-1.4z"/></symbol>
  <symbol id="play" viewBox="0 0 24 24"><path fill="currentColor" d="M5.2 2.9a1 1 0 0 0-1.5.9v16.4a1 1 0 0 0 1.5.9l14.3-8.2a1 1 0 0 0 0-1.8z"/></symbol>
</svg>'''
STORES = (f'<a class="btn btn-primary" href="{IOS}" target="_blank" rel="noopener"><svg aria-hidden="true"><use href="#apple"/></svg>Download on the App Store</a>'
          f'<a class="btn btn-primary" href="{PLAY}" target="_blank" rel="noopener"><svg aria-hidden="true"><use href="#play"/></svg>Get it on Google Play</a>')

def size(name):
    b = (ROOT / "img" / f"{name}.webp").read_bytes()
    k = b[12:16]
    if k == b"VP8X": return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
    if k == b"VP8 ": return tuple(v & 0x3FFF for v in struct.unpack("<HH", b[26:30]))
    n = int.from_bytes(b[21:25], "little"); return (n & 0x3FFF) + 1, ((n >> 14) & 0x3FFF) + 1

def expand(t):
    seen = [0]
    def img(m):
        seen[0] += 1; w, h = size(m[1])
        load = 'fetchpriority="high"' if seen[0] == 1 else 'loading="lazy"'
        return f'<img src="/img/{m[1]}.webp" width="{w}" height="{h}" {load} alt="{m[2]}">'
    t = re.sub(r"\{\{img ([\w-]+)\|([^}]*)\}\}", img, t)
    t = re.sub(r"\{\{soon ([^|}]*)\|([^}]*)\}\}", r'<span class="soon" data-soon="\1" data-live="\2">\1</span>', t)
    t = t.replace("{{stores}}", STORES)
    assert "{{" not in t, t[t.index("{{"):][:80]
    return t

plain = lambda t: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", t))).strip()
esc = lambda t: html.escape(t, quote=True)

def ld_app():
    return [{"@context": "https://schema.org", "@type": "MobileApplication", "name": "StayWell: Share the Load", "alternateName": "StayWell",
      "applicationCategory": "LifestyleApplication", "operatingSystem": "iOS, Android",
      "description": "StayWell is a household management app for iPhone and Android. Meal planning, grocery lists, chores, a shared family calendar, pantry tracking and deliveries in one place, shared with everyone in your home. It is an app, not an in-home service.",
      "url": SITE + "/", "downloadUrl": [IOS, PLAY], "installUrl": [IOS, PLAY], "author": {"@type": "Organization", "name": "StayWell", "url": SITE + "/"},
      "offers": [{"@type": "Offer", "price": "0", "priceCurrency": "USD", "description": "Free download"},
                 {"@type": "Offer", "price": "99.99", "priceCurrency": "USD", "description": "StayWell Pro, annual, with a 1-month free trial"},
                 {"@type": "Offer", "price": "12.99", "priceCurrency": "USD", "description": "StayWell Pro, monthly, with a 1-month free trial"}],
      "sameAs": [IOS, PLAY, INSTA]},
     {"@context": "https://schema.org", "@type": "Organization", "name": "StayWell", "url": SITE + "/", "logo": SITE + "/apple-touch-icon.png",
      "email": "support@staywellsharetheload.com", "founder": [{"@type": "Person", "name": "Cody Trautman"}, {"@type": "Person", "name": "Emma Trautman"}], "sameAs": [INSTA, IOS, PLAY]},
     {"@context": "https://schema.org", "@type": "WebSite", "name": "StayWell: Share the Load", "alternateName": "StayWell", "url": SITE + "/"}]

def render(path, trail, title, desc, body, og, extra=(), kind="website"):
    body = expand(body); ld = list(extra)
    crumbs = ""
    if trail:
        items = [("Home", "/")] + [t if isinstance(t, tuple) else (t, None) for t in trail]
        crumbs = '<nav class="crumbs wrap" aria-label="Breadcrumb"><ol>' + "".join(
            f'<li><a href="{u}">{n}</a></li>' if u else f'<li aria-current="page">{n}</li>' for n, u in items) + "</ol></nav>\n"
        ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": SITE + (u or path)} for i, (n, u) in enumerate(items, 1)]})
    qa = re.findall(r"(?s)<details[^>]*><summary>(.*?)</summary>(.*?)</details>", body)
    if qa: ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in qa]})
    assert len(re.findall(r"<h1[ >]", body)) == 1, path
    nav = "\n".join(f'      <li><a href="{u}"{" aria-current=" + chr(34) + "page" + chr(34) if u == path else ""}>{n}</a></li>' for n, u in NAV)
    foot = "".join(f'<div><h2>{h}</h2><ul>' + "".join(f'<li><a href="{u}"' + (' target="_blank" rel="noopener"' if u.startswith("http") else "") + f'>{n}</a></li>' for n, u in l) + "</ul></div>" for h, l in FOOT)
    data = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="apple-itunes-app" content="app-id=6784473745">
<link rel="canonical" href="{SITE}{path}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="StayWell">
<meta property="og:title" content="{esc(title.removesuffix(' | StayWell'))}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{data}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Outfit:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="{ASSET('site.css')}">
<script src="{ASSET('site.js')}" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{SYMBOLS}
<header class="nav">
  <div class="wrap">
    <a class="brand" href="/">{LOGO % ("", 5)}StayWell</a>
    <a class="btn btn-primary btn-sm" href="#get" data-get data-ios="{IOS}" data-play="{PLAY}" style="order:2">Get the app</a>
    <ul>
{nav}
    </ul>
  </div>
</header>

<main id="main">
{crumbs}{body}
<section class="closer" id="get" style="padding-top:24px">
  <div class="wrap">
    <h2>One home. One platform.<br><span class="mark">Share the load.</span></h2>
    <div class="cta-row" style="justify-content:center">{STORES}</div>
    <p class="fine">Free on iPhone and Android · Pro plans starting from $8.33/month</p>
  </div>
</section>
</main>

<footer>
  <div class="wrap foot">
    <div class="foot-brand"><a class="brand" href="/" style="font-size:1.1rem">{LOGO % (" logo-sm", 6)}StayWell</a><p>Share the load.</p><p><a href="mailto:support@staywellsharetheload.com">support@staywellsharetheload.com</a><br>© 2026 StayWell</p></div>
    {foot}
  </div>
</footer>
</body>
</html>
'''

def markdown(t):
    def inline(x):
        x = html.escape(x, quote=False)
        x = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', x)
        return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", x)
    out = []
    for b in re.split(r"\n\s*\n", t.strip()):
        L = b.split("\n")
        if b.startswith("## "): out.append(f"<h2>{inline(b[3:])}</h2>")
        elif L[0].startswith("- "): out.append("<ul>" + "".join(f"<li>{inline(l[2:])}</li>" for l in L) + "</ul>")
        elif re.match(r"\d+\. ", L[0]): out.append("<ol>" + "".join(f"<li>{inline(re.sub(r'^\d+\. ', '', l))}</li>" for l in L) + "</ol>")
        elif L[0].startswith("**") and L[0].endswith("**") and len(L) > 1:
            out.append(f"<details open><summary>{inline(L[0][2:-2])}</summary><p>{inline(' '.join(L[1:]))}</p></details>")
        else: out.append(f"<p>{inline(' '.join(L))}</p>")
    return "\n".join(out)

def main():
    urls = []
    def write(file, path, *a, **k):
        p = ROOT / file; p.parent.mkdir(exist_ok=True); p.write_text(render(path, *a, **k)); urls.append(path)
    og = lambda n: f"/img/og/{n}.jpg" if (ROOT / f"img/og/{n}.jpg").exists() else "/og-image.jpg"
    for n, (path, trail, title, desc) in PAGES.items():
        write("index.html" if n == "home" else n + ".html", path, trail, title, desc, (HERE / "pages" / f"{n}.html").read_text(), og(n), ld_app() if n == "home" else ())
    posts = []
    for f in POSTS:
        head, text = re.match(r"(?s)---\n(.*?)\n---\n(.*)", f.read_text()).groups()
        m = dict(l.split(": ", 1) for l in head.split("\n")); text = re.sub(r"^\s*# .*\n", "", text)
        date = m.get("date", BLOG_DATE); d = datetime.date.fromisoformat(date); posts.append((date, f.stem, m))
        path = f"/blog/{f.stem}"
        body = f'''<article class="post wrap">
<p class="eyebrow">The StayWell blog</p>
<h1>{esc(m["title"])}</h1>
<p class="fine">By <a href="/our-story">{m["author"]}</a> · <time datetime="{date}">{d:%B} {d.day}, {d.year}</time></p>
{markdown(text)}
</article>
'''
        write(f"blog/{f.stem}.html", path, [("Blog", "/blog/"), m["short"]], m["title_tag"], m["meta_description"], body, og(f.stem), [
            {"@context": "https://schema.org", "@type": "BlogPosting", "headline": m["title"], "description": m["meta_description"], "datePublished": date, "dateModified": date,
             "author": [{"@type": "Person", "name": "Cody Trautman"}, {"@type": "Person", "name": "Emma Trautman"}], "publisher": {"@type": "Organization", "name": "StayWell", "url": SITE + "/"},
             "mainEntityOfPage": SITE + path, "image": SITE + og(f.stem)}], kind="article")
    cards = "\n".join(f'        <a class="teaser" href="/blog/{s}"><h2>{esc(m["title"])}</h2><p>{esc(m["summary"])}</p><span class="go">Read →</span></a>' for _, s, m in sorted(posts, reverse=True))
    if posts: write("blog/index.html", "/blog/", ["Blog"], "The StayWell Blog: Sharing the Load at Home", "Practical ideas from Cody and Emma on meals, chores and running a home together.",
          f'''  <section class="page-hero"><div class="wrap"><p class="eyebrow">Blog</p><h1>Sharing the load, <span class="mark">at home.</span></h1><p class="lede">Practical ideas from Cody and Emma on meals, chores and running a home together.</p></div></section>
  <section style="padding-top:24px"><div class="wrap"><div class="teasers two">
{cards}
  </div></div></section>
''', og("blog"))
    old = {"/privacy": "2026-12-28", "/terms": "2026-12-28", "/support": TODAY, "/delete-account": TODAY, "/community-guidelines": "2026-11-04", "/copyright": "2026-11-03"}
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in [(u, TODAY) for u in urls] + list(old.items())) + "</urlset>\n")
    print(len(urls), "pages")
main()
