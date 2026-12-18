"""
Generates the whole static site from site-data.json.
Run: python3 build.py
Outputs: index.html, <category>.html x4, bio.html, contact.html,
         sitemap.xml, robots.txt  (style.css / site.js / og-image.png are static, not generated)
"""
import json
import os
import unicodedata
from datetime import date

with open("site-data.json") as f:
    DATA = json.load(f)

SITE = DATA["site"]
CATEGORIES = DATA["categories"]
PROJECTS = DATA["projects"]
BIO = DATA["bio"]
LISTEN = DATA["listen"]
REVIEWS = DATA["reviews"]
AWARDS = DATA["awards"]

DOMAIN = SITE["domain"].rstrip("/")
NAME = SITE["name"]
ROLE = SITE["role"]
TODAY = date.today().isoformat()


def didone(text):
    """Text shown in the heading font (Antic Didone) can't contain letters that
    font lacks (e.g. the \u010d in 'namu\u010diai'). Any letter above Latin-1 is shown as its
    plain base letter (\u010d -> c) instead of falling back to a different typeface.
    Body text (Inter) keeps the real spelling. \u00df \u00f6 \u00e8 \u00e0 etc. are supported and untouched."""
    out = []
    for ch in text:
        if ch.isalpha() and ord(ch) > 255:
            base = unicodedata.normalize("NFD", ch)[0]
            out.append(base)
        else:
            out.append(ch)
    return "".join(out)

CATEGORY_LABEL = {c["key"]: c["label"] for c in CATEGORIES}


def sorted_projects(items):
    """Newest first. The year is never shown on the site (v3.11) but still drives the
    order. Optional "order" in site-data.json breaks ties between same-year projects
    (higher number = earlier in the list); otherwise the list order in the file wins.
    A project with no known "year" may carry "sort_year" (ordering only, never published)."""
    # Optional "featured" rank (1 = first): ranked projects come first in rank order,
    # then everything else newest first.
    return sorted(items, key=lambda p: (p.get("featured", 9999), -(p.get("year") or p.get("sort_year") or 0), -p.get("order", 0)))


def placeholder_svg(title, color):
    initials = "".join(w[0] for w in title.split()[:2]).upper()
    return (
        '<svg viewBox="0 0 400 300" xmlns="http://www.w3.org/2000/svg" role="img" '
        'aria-label="' + title + ' — placeholder artwork, add a real image">'
        '<rect width="400" height="300" fill="' + color + '"/>'
        '<text x="50%" y="54%" text-anchor="middle" font-family="Antic Didone, Georgia, serif" font-weight="400" font-size="64" fill="#ffffffaa">' + initials + '</text>'
        '<text x="20" y="280" font-family="Inter, sans-serif" font-size="12" letter-spacing="1" fill="#00000055">ADD IMAGE</text>'
        '</svg>'
    )


def tile_image_html(p):
    """Real photo if the project has one (site-data.json's "image" field),
    otherwise the generated color-swatch placeholder. "focal" is an optional
    CSS object-position value (default "center") for photos that need a
    crop bias when object-fit:cover forces them into the 4:3 tile box —
    e.g. a portrait photo where the subject isn't vertically centered."""
    if p.get("image"):
        focal = p.get("focal", "center")
        return (
            '<img src="' + p["image"] + '" alt="' + p["title"] + '" loading="lazy" '
            'style="width:100%;height:100%;object-fit:' + p.get("fit", "cover") + ';object-position:' + focal + ';">'
        )
    return placeholder_svg(p["title"], p["color"])


def tile_html(p):
    """Category tag only (the year is kept in the data for ordering, not displayed)."""
    cat_label = CATEGORY_LABEL[p["category"]]
    return (
        '<article class="tile" data-category="' + p["category"] + '">'
        '<div class="tile-image">' + tile_image_html(p) + '</div>'
        '<div class="tile-meta"><span class="tag">' + cat_label + '</span></div>'
        '<h3>' + didone(p["title"]) + '</h3>'
        '<p>' + p["text"] + '</p>'
        '</article>'
    )


def nav_html(current):
    def item(href, label, key):
        current_attr = ' aria-current="page"' if key == current else ''
        return '<a href="' + href + '"' + current_attr + '>' + label + '</a>'

    links = [item("listen.html", "Listen", "listen")]
    links.append(item("bio.html", "Bio", "bio"))
    links.append('<a href="' + SITE["imdb_url"] + '" target="_blank" rel="noopener">IMDb ↗</a>')
    links.append(item("contact.html", "Contact", "contact"))
    return (
        '<header>'
        '<a class="brand" href="index.html">'
        '<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="48" fill="var(--text)"/>'
        '<path d="M25 55 L38 40 L50 62 L62 35 L75 55" stroke="var(--bg)" stroke-width="6" fill="none" '
        'stroke-linecap="round" stroke-linejoin="round"/></svg>'
        '<div class="brand-name">' + NAME + '<small>' + ROLE + '</small></div>'
        '</a>'
        '<details class="menu">'
        '<summary>Menu <span class="chev">▾</span></summary>'
        '<div class="dropdown">' + "".join(links) + '</div>'
        '</details>'
        '</header>'
    )


def footer_html():
    return (
        '<footer>'
        '<span>© <span id="year">' + str(date.today().year) + '</span> ' + NAME + '</span>'
        '<div class="foot-links">'
        '<a href="listen.html">Listen</a>'
        '<a href="bio.html">Bio</a>'
        '<a href="' + SITE["imdb_url"] + '" target="_blank" rel="noopener">IMDb</a>'
        '<a href="contact.html">Contact</a>'
        '</div>'
        '</footer>'
    )


def head_html(title, description, canonical_path, schema_obj=None):
    canonical_url = DOMAIN + "/" + canonical_path
    og_image = DOMAIN + "/og-image.png"
    parts = [
        '<meta charset="UTF-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">',
        '<title>' + title + '</title>',
        '<meta name="description" content="' + description + '">',
        '<link rel="canonical" href="' + canonical_url + '">',
        '<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 100 100\'%3E%3Ccircle cx=\'50\' cy=\'50\' r=\'48\' fill=\'%23111\'/%3E%3Cpath d=\'M25 55 L38 40 L50 62 L62 35 L75 55\' stroke=\'%23fff\' stroke-width=\'6\' fill=\'none\' stroke-linecap=\'round\' stroke-linejoin=\'round\'/%3E%3C/svg%3E">',
        '<link rel="preload" href="fonts/antic-didone-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>',
        '<link rel="stylesheet" href="style.css">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="' + NAME + ' — ' + ROLE + '">',
        '<meta property="og:title" content="' + title + '">',
        '<meta property="og:description" content="' + description + '">',
        '<meta property="og:url" content="' + canonical_url + '">',
        '<meta property="og:image" content="' + og_image + '">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="twitter:title" content="' + title + '">',
        '<meta name="twitter:description" content="' + description + '">',
        '<meta name="twitter:image" content="' + og_image + '">',
    ]
    if schema_obj is not None:
        parts.append('<script type="application/ld+json">' + json.dumps(schema_obj, ensure_ascii=False) + '</script>')
    return "\n".join(parts)


def page_shell(head, body):
    return (
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n" + head + "\n</head>\n<body>\n"
        + body +
        "\n<script src=\"site.js\"></script>\n</body>\n</html>\n"
    )


def real_social_links():
    # Structured data should never ship placeholder "#" or literal PLACEHOLDER urls.
    links = [s["url"] for s in BIO["socials"] if s["url"] and s["url"] != "#" and "PLACEHOLDER" not in s["url"]]
    links += [l["url"] for l in LISTEN["links"] if l["url"] and l["url"] != "#" and "PLACEHOLDER" not in l["url"] and l["url"] not in links]
    if SITE["imdb_url"] and "PLACEHOLDER" not in SITE["imdb_url"]:
        links.append(SITE["imdb_url"])
    return links


def person_schema():
    obj = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": NAME,
        "jobTitle": ROLE.split(" | ") if " | " in ROLE else ROLE,
        "url": DOMAIN + "/index.html",
        "description": SITE["intro"],
    }
    same_as = real_social_links()
    if same_as:
        obj["sameAs"] = same_as
    return obj


# ---------------------------------------------------------------
# index.html
# ---------------------------------------------------------------
def build_index():
    all_sorted = sorted_projects(PROJECTS)
    grid = "".join(tile_html(p) for p in all_sorted)
    body = (
        nav_html("home")
        + '<main>'
        + '<div class="hero">'
        + '<h1>' + SITE["tagline"] + '</h1>'
        + '</div>'
        + '<div class="section-head"><h2>Selected Work</h2><span class="count">' + str(len(all_sorted)) + ' projects</span></div>'
        + '<div class="grid-scroll"><div class="grid">' + grid + '</div></div>'
        + '</main>'
        + footer_html()
    )
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            person_schema(),
            {
                "@type": "ItemList",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": i + 1,
                        "item": {
                            "@type": "CreativeWork",
                            "name": p["title"],
                            "genre": CATEGORY_LABEL[p["category"]],
                            **({"dateCreated": str(p["year"])} if p.get("year") else {}),
                            "description": p["text"],
                        },
                    }
                    for i, p in enumerate(all_sorted)
                ],
            },
        ],
    }
    head = head_html(
        NAME + " — " + ROLE,
        SITE["intro"],
        "index.html",
        schema,
    )
    return page_shell(head, body)


# ---------------------------------------------------------------
# listen.html  (links out to streaming profiles; edit "listen" in site-data.json)
# ---------------------------------------------------------------
def player_html():
    """Click-to-load SoundCloud playlist: nothing from SoundCloud loads (no cookies) until the visitor clicks."""
    src = LISTEN.get("playlist_embed", "")
    if not src:
        return ""
    page = LISTEN.get("playlist_page", "")
    credit = ('<p class="player-credit"><a href="https://soundcloud.com/valeriolab" target="_blank" rel="noopener">Valerio Camporini Faggioni</a> · '
              '<a href="' + page + '" target="_blank" rel="noopener">Selected Works</a> on SoundCloud</p>') if page else ""
    return (
        '<section class="player"><h2>Playlist</h2>'
        '<div class="player-box" data-src="' + src.replace("&", "&amp;") + '">'
        '<button type="button" class="player-btn">▶ Load SoundCloud player</button>'
        '<p class="player-note">Loading the player connects to SoundCloud, which may set cookies.</p>'
        '</div>' + credit + '</section>'
    )


def build_listen():
    links = "".join(
        '<a href="' + l["url"] + '" target="_blank" rel="noopener">' + l["label"] + ' ↗</a>' for l in LISTEN["links"]
    )
    has_placeholder = any("PLACEHOLDER" in l["url"] or l["url"] == "#" for l in LISTEN["links"])
    note = '<p class="contact-note">These are placeholder links — update them in site-data.json before publishing.</p>' if has_placeholder else ''
    body = (
        nav_html("listen")
        + '<main><div class="page">'
        + '<a class="back-link" href="index.html">← Back to home</a>'
        + '<div class="page-eyebrow">Records</div>'
        + '<h1>Listen</h1>'
        + '<p class="lede">' + LISTEN["intro"] + '</p>'
        + '<div class="socials">' + links + '</div>'
        + note
        + player_html()
        + reviews_html()
        + '</div></main>'
        + footer_html()
    )
    schema = {"@context": "https://schema.org", "@graph": [person_schema()]}
    head = head_html("Listen — " + NAME, LISTEN["intro"], "listen.html", schema)
    return page_shell(head, body)


# ---------------------------------------------------------------
# reviews.html  (short pull-quotes, grouped by record; edit "reviews" in site-data.json)
# ---------------------------------------------------------------
def _outlet_html(r):
    """Outlet name, linked to the full review when a url is filled in."""
    if r.get("url"):
        return '<a href="' + r["url"] + '" target="_blank" rel="noopener">' + r["outlet"] + ' ↗</a>'
    return r["outlet"]


def reviews_html():
    """Reviews + interviews section, shown on the Listen page (v3.15; no separate Reviews page)."""
    groups = ""
    for g in REVIEWS["groups"]:
        sub_t = '<div class="review-sub">' + g["subtitle"] + '</div>' if g.get("subtitle") else ''
        items = "".join(
            '<figure class="review"><blockquote>“' + r["quote"] + '”</blockquote>'
            '<figcaption>' + _outlet_html(r) + '</figcaption></figure>'
            for r in g["items"]
        )
        groups += '<section class="review-group"><h3>' + g["title"] + '</h3>' + sub_t + items + '</section>'
    interviews = ""
    if REVIEWS.get("interviews"):
        li = "".join(
            '<li><a href="' + i["url"] + '" target="_blank" rel="noopener">' + i["title"] + ' — ' + i["outlet"] + ' ↗</a></li>'
            for i in REVIEWS["interviews"]
        )
        interviews = '<section class="review-group"><h3>Interview</h3><ul class="review-links">' + li + '</ul></section>'
    missing = [r["outlet"] for g in REVIEWS["groups"] for r in g["items"] if not r.get("url")]
    if missing:
        print("Reviews: no link yet for -> " + ", ".join(missing))
    return '<section class="reviews"><h2>Reviews</h2><p class="reviews-intro">' + REVIEWS["intro"] + '</p>' + groups + interviews + '</section>'


# ---------------------------------------------------------------
# bio.html
# ---------------------------------------------------------------
def build_bio():
    paras = "".join('<p>' + p + '</p>' for p in BIO["paragraphs"])
    social_links = "".join(
        '<a href="' + s["url"] + '" target="_blank" rel="noopener">' + s["label"] + '</a>' for s in BIO["socials"]
    )
    social_links += '<a href="' + SITE["imdb_url"] + '" target="_blank" rel="noopener">IMDb</a>'
    awards_html = (
        '<section class="awards"><h2>Awards &amp; selections</h2><ul>'
        + "".join('<li><span class="aw-what">' + a["recognition"] + '</span><span class="aw-work">' + a["work"] + '</span></li>' for a in AWARDS)
        + '</ul></section>'
    )
    body = (
        nav_html("bio")
        + '<main><div class="page">'
        + '<a class="back-link" href="index.html">← Back to home</a>'
        + '<div class="page-eyebrow">About</div>'
        + '<h1>Bio</h1>'
        + '<div class="bio-text">' + paras + '</div>'
        + '<div class="socials">' + social_links + '</div>'
        + '</div></main>'
        + footer_html()
    )
    description = BIO["paragraphs"][0][:160]
    person = person_schema()
    schema = {"@context": "https://schema.org", "@graph": [person]}
    head = head_html("Bio — " + NAME, description, "bio.html", schema)
    return page_shell(head, body)


# ---------------------------------------------------------------
# contact.html
# ---------------------------------------------------------------
def build_contact():
    email = SITE["contact_email"]
    body = (
        nav_html("contact")
        + '<main><div class="page">'
        + '<a class="back-link" href="index.html">← Back to home</a>'
        + '<div class="page-eyebrow">Get in touch</div>'
        + '<h1>Contact</h1>'
        + '<p class="lede">For commissions, sync licensing or general enquiries, send a message below — it will open in your email app, addressed to me directly.</p>'
        + '<form class="contact-form" id="contactForm" data-mailto="mailto:' + email + '">'
        + '<div class="field"><label for="cName">Name</label><input type="text" id="cName" name="name" required></div>'
        + '<div class="field"><label for="cEmail">Your email</label><input type="email" id="cEmail" name="email" required></div>'
        + '<div class="field"><label for="cMessage">Message</label><textarea id="cMessage" name="message" required></textarea></div>'
        + '<button type="submit" class="submit-btn">Send message</button>'
        + '<p class="contact-note">This opens a pre-filled email in your default mail app addressed to <strong>' + email + '</strong>' + (' — update this address in site-data.json before publishing.' if 'example.com' in email else '.') + '</p>'
        + '</form>'
        + '<noscript><p class="direct-email">JavaScript is off — email directly: <a href="mailto:' + email + '">' + email + '</a></p></noscript>'
        + '</div></main>'
        + footer_html()
    )
    description = "Get in touch with " + NAME + " for commissions, sync licensing and general enquiries."
    head = head_html("Contact — " + NAME, description, "contact.html")
    return page_shell(head, body)


# ---------------------------------------------------------------
# sitemap.xml + robots.txt
# ---------------------------------------------------------------
def build_sitemap(pages):
    urls = "".join(
        "<url><loc>" + DOMAIN + "/" + p + "</loc><lastmod>" + TODAY + "</lastmod></url>"
        for p in pages
    )
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls + '</urlset>\n'


def build_robots():
    return "User-agent: *\nAllow: /\n\nSitemap: " + DOMAIN + "/sitemap.xml\n"


# ---------------------------------------------------------------
def main():
    pages = {"index.html": build_index()}
    pages["listen.html"] = build_listen()
    pages["bio.html"] = build_bio()
    pages["contact.html"] = build_contact()

    # category pages were retired in v3.11 — remove stale copies from older builds
    for old in ["soundtracks.html", "film-scores.html", "theatre.html", "sound-art.html", "music.html", "reviews.html"]:
        if os.path.exists(old):
            os.remove(old)

    for name, html in pages.items():
        with open(name, "w", encoding="utf-8") as f:
            f.write(html)

    with open("sitemap.xml", "w") as f:
        f.write(build_sitemap(list(pages.keys())))
    with open("robots.txt", "w") as f:
        f.write(build_robots())

    print("Generated:", ", ".join(sorted(pages.keys())), "+ sitemap.xml + robots.txt")


if __name__ == "__main__":
    main()
