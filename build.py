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
    """v4: title, category, festival credits / wins (year stays internal, used for ordering)."""
    cat_label = CATEGORY_LABEL[p["category"]]
    credits = "".join('<li>' + c + '</li>' for c in p.get("credit", []))
    return (
        '<article class="tile" data-category="' + p["category"] + '">'
        '<div class="tile-image">' + tile_image_html(p) + '</div>'
        '<h3>' + didone(p["title"]) + '</h3>'
        '<div class="tile-meta"><span class="tag">' + cat_label + '</span></div>'
        + '</article>'
    )


def nav_links(current):
    def item(href, label, key):
        cur = ' aria-current="page"' if key == current else ''
        return '<a href="' + href + '"' + cur + '>' + label + '</a>'
    return [
        item("music.html", "Music", "music"),
        item("bio.html", "Bio", "bio"),
        item("reviews.html", "Reviews", "reviews"),
        '<a href="' + SITE["imdb_url"] + '" target="_blank" rel="noopener">IMDb ↗</a>',
        item("contact.html", "Contact", "contact"),
    ]


def nav_html(current):
    """Sub-page header: brand on the left, inline links on the right (the homepage has its own nav block)."""
    return (
        '<header>'
        '<a class="brand" href="index.html">'
        '<img class="logo-img" src="favicon-192.png" alt="" width="44" height="44">'
        '<div class="brand-name">' + NAME + '</div>'
        '</a>'
        '<nav class="topnav">' + "".join(nav_links(current)) + '</nav>'
        '</header>'
    )


def footer_html():
    return (
        '<footer>'
        '<span>© <span id="year">' + str(date.today().year) + '</span> ' + NAME + '</span>'
        '<div class="foot-links">'
        '<a href="music.html">Music</a>'
        '<a href="bio.html">Bio</a>'
        '<a href="reviews.html">Reviews</a>'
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
        '<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">',
        '<link rel="apple-touch-icon" href="apple-touch-icon.png">',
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


def page_shell(head, body, body_class=""):
    return (
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n" + head + "\n</head>\n<body" + (' class="' + body_class + '"' if body_class else "") + ">\n"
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
def player_strip_html():
    """SoundCloud playlist, embedded directly (SoundCloud's own embed code; no script needed)."""
    src = LISTEN.get("playlist_embed", "")
    if not src:
        return ""
    page = LISTEN.get("playlist_page", "")
    credit = ('<p class="player-credit"><a href="https://soundcloud.com/valeriolab" target="_blank" rel="noopener">Valerio Camporini Faggioni</a> · '
              '<a href="' + page + '" target="_blank" rel="noopener">Selected Works</a> on SoundCloud</p>') if page else ""
    return (
        '<section class="player">'
        '<iframe title="SoundCloud playlist: Selected Works" width="100%" height="360" scrolling="no" frameborder="no" '
        'allow="autoplay; encrypted-media" loading="lazy" src="' + src.replace("&", "&amp;") + '"></iframe>'
        + credit + '</section>'
    )


def build_index():
    all_sorted = sorted_projects(PROJECTS)
    grid = "".join(tile_html(p) for p in all_sorted)
    portrait = SITE.get("portrait", "")
    body = (
        '<div class="home-bar"><a class="logo" href="index.html" aria-label="Home">'
        '<img class="logo-img" src="favicon-192.png" alt="" width="44" height="44"></a></div>'
        '<main class="home-main">'
        '<section class="top">'
        '<div class="id">'
        '<h1 class="name">' + NAME + '</h1>'
        '<p class="role">' + ROLE + '</p>'
        '<nav class="home-nav">'
        '<span><a href="music.html">music</a> | <a href="bio.html">bio</a> | <a href="reviews.html">reviews</a> | <a href="' + SITE["imdb_url"] + '" target="_blank" rel="noopener">imdb</a></span>'
        '<a href="contact.html">contact</a>'
        '</nav>'
        '</div>'
        + ('<img class="portrait" src="' + portrait + '" alt="Portrait of ' + NAME + '">' if portrait else '')
        + '</section>'
        + '<div class="column">'
        + player_strip_html()
        + '<section class="works"><h2>Selected works</h2>'
        + '<div class="works-grid">' + grid + '</div></section>'
        + '</div>'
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
    return page_shell(head, body, "home")


# ---------------------------------------------------------------
# listen.html  (links out to streaming profiles; edit "listen" in site-data.json)
# ---------------------------------------------------------------
def build_listen():
    links = "".join(
        '<a href="' + l["url"] + '" target="_blank" rel="noopener">' + l["label"] + ' ↗</a>' for l in LISTEN["links"]
    )
    body = (
        nav_html("music")
        + '<main><div class="page">'
        + '<a class="back-link" href="index.html">← Back to home</a>'
        + '<h1>Music</h1>'
        + '<p class="lede">' + LISTEN["intro"] + '</p>'
        + '<div class="socials">' + links + '</div>'
        + '</div></main>'
        + footer_html()
    )
    schema = {"@context": "https://schema.org", "@graph": [person_schema()]}
    head = head_html("Music — " + NAME, LISTEN["intro"], "music.html", schema)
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
    return '<section class="reviews"><p class="reviews-intro">' + REVIEWS["intro"] + '</p>' + groups + interviews + '</section>'


def awards_html():
    return (
        '<section class="awards"><h2>Awards &amp; selections</h2><ul>'
        + "".join('<li><span class="aw-what">' + a["recognition"] + '</span><span class="aw-work">' + a["work"] + '</span></li>' for a in AWARDS)
        + '</ul></section>'
    )


def build_reviews():
    body = (
        nav_html("reviews")
        + '<main><div class="page">'
        + '<a class="back-link" href="index.html">← Back to home</a>'
        + '<div class="page-eyebrow">Press and awards</div>'
        + '<h1>Reviews</h1>'
        + reviews_html()
        + awards_html()
        + '</div></main>'
        + footer_html()
    )
    person = person_schema()
    person["award"] = [a["recognition"] + " — " + a["work"] for a in AWARDS]  # visible on this page
    schema = {"@context": "https://schema.org", "@graph": [person]}
    head = head_html("Reviews & Awards — " + NAME, "Selected reviews, interviews, awards and festival selections for the work of " + NAME + ".", "reviews.html", schema)
    return page_shell(head, body)


# ---------------------------------------------------------------
# bio.html
# ---------------------------------------------------------------
def build_bio():
    paras = "".join('<p>' + p + '</p>' for p in BIO["paragraphs"])
    social_links = "".join(
        '<a href="' + s["url"] + '" target="_blank" rel="noopener">' + s["label"] + '</a>' for s in BIO["socials"]
    )
    social_links += '<a href="' + SITE["imdb_url"] + '" target="_blank" rel="noopener">IMDb</a>'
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
    email_b64 = SITE["contact_email_b64"]  # address is never written into the page as plain text (anti-harvesting)
    body = (
        nav_html("contact")
        + '<main><div class="page">'
        + '<a class="back-link" href="index.html">← Back to home</a>'
        + '<h1>Contact</h1>'
        + '<form class="contact-form" id="contactForm" data-m="' + email_b64 + '">'
        + '<div class="field"><label for="cName">Name</label><input type="text" id="cName" name="name" required></div>'
        + '<div class="field"><label for="cEmail">Your email</label><input type="email" id="cEmail" name="email" required></div>'
        + '<div class="field"><label for="cMessage">Message</label><textarea id="cMessage" name="message" required></textarea></div>'
        + '<button type="submit" class="submit-btn">Send message</button>'
        + '</form>'
        + '<noscript><p class="contact-note">Please enable JavaScript to use the contact form.</p></noscript>'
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
    pages["music.html"] = build_listen()
    pages["bio.html"] = build_bio()
    pages["reviews.html"] = build_reviews()
    pages["contact.html"] = build_contact()

    pages_extra = {"listen.html": '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Moved</title><meta name="robots" content="noindex"><link rel="canonical" href="' + DOMAIN + '/music.html"><meta http-equiv="refresh" content="0; url=music.html"></head><body><a href="music.html">Music</a></body></html>'}
    # category pages were retired in v3.11 — remove stale copies from older builds
    for old in ["soundtracks.html", "film-scores.html", "theatre.html", "sound-art.html", "music.html"]:
        if os.path.exists(old):
            os.remove(old)

    for name, html in list(pages.items()) + list(pages_extra.items()):
        with open(name, "w", encoding="utf-8") as f:
            f.write(html)

    with open("sitemap.xml", "w") as f:
        f.write(build_sitemap(list(pages.keys())))
    with open("robots.txt", "w") as f:
        f.write(build_robots())

    print("Generated:", ", ".join(sorted(pages.keys())), "+ sitemap.xml + robots.txt")


if __name__ == "__main__":
    main()
