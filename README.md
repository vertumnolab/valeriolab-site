# Valeriolab website — v4.8 (static, multi-page, SEO/AI-agent optimized; Instrument Sans + Inter; white theme with medusa line-drawing background; 5 real projects, no placeholders)

## What changed from v1
v1 was a single `index.html` that rendered everything — including the whole project catalog —
with JavaScript at runtime. That's invisible to any crawler that doesn't execute JavaScript
(many AI/LLM crawlers don't). v2 fixes that and closes the other SEO gaps:

- Every page's real content (project tiles, bio text, etc.) is baked directly into its HTML —
  confirmed with JavaScript fully disabled, not just "should work."
- Soundtracks / Theatre / Sound Art / Music are now real separate files with their own URLs,
  titles, and meta descriptions — not hash routes. They're genuinely indexable and shareable.
- JSON-LD structured data (`Person` on the home/bio pages, `CreativeWork`/`ItemList` on the
  work pages) — the kind of unambiguous, machine-readable facts search engines and AI answer
  engines pull from directly.
- Open Graph + Twitter Card tags on every page, with a real generated preview image
  (`og-image.png`) so links look right when shared.
- `robots.txt` + `sitemap.xml`.
- The nav dropdown is a native `<details>/<summary>` element — works with zero JavaScript.
- The contact form still opens the visitor's email app via JS, but there's a `<noscript>`
  fallback with a plain `mailto:` link if JavaScript is off.

## Grain texture (v2.3)
A film-grain overlay sits across every page — a fixed, full-viewport layer of fine monochrome
noise (SVG `feTurbulence`, desaturated) with `mix-blend-mode: multiply`, so it reads as organic
texture rather than a colored effect. It's in `style.css` under the
`/* ---------- Grain ---------- */` comment, purely decorative (`pointer-events: none`), and has
no effect on content, layout, or accessibility. Went subtle (5% opacity) → heavier (14%, on
request) → **back to subtle (5%)**, which is where it stands now. To adjust: change the
`opacity` value on `body::after` (0.05 currently) or the `baseFrequency`/`numOctaves` in the
filter (`baseFrequency=0.9`/`numOctaves=2` currently — lower `baseFrequency` like 0.6 gives
coarser, larger grain; more octaves add richness/depth).

## Real project photos (v3.5)
Projects can now carry a real photo instead of the generated color-swatch placeholder. In
`site-data.json`, add an `"image"` field to a project pointing at a file in the `images/` folder
(e.g. `"images/sow-the-wind.jpg"`) — `build.py`'s `tile_image_html()` renders an `<img>` with
`object-fit:cover` when present, and falls back to the usual `placeholder_svg()` when it's absent,
so placeholder and real-photo projects can mix freely — though right now (as of this pass) all 7
placeholder projects were removed, so the site currently shows only the 5 real ones; add more rows
back to `site-data.json` (with or without an `"image"`) whenever there's more content. Add an
optional `"focal"` field (a CSS `object-position` value, e.g. `"center 35%"`)
when a photo's important content isn't centered — needed once for a tall portrait photo (a theatre
performance shot) that would otherwise crop awkwardly into the tile's 4:3 box. Photos are resized
to a 1600px max dimension and re-encoded as JPEG (quality 84) before being placed in `images/` —
there's no in-repo script for this yet, it was done as a one-off Pillow pass; if this happens
again often, worth turning into a small `process_images.py`.

The workflow: the user fills in `content-template.xlsx` (Projects tab: title/category/year/
description/image filename) and separately zips + sends the actual photo files, named to match
the "Image filename" column. Claude reads the spreadsheet, unzips the photos, matches them by
filename, processes/renames them into `images/`, updates `site-data.json`, and rebuilds.

## Content updates (v3.4)
- Name changed from "Valerio Faggioni" to "Valerio Camporini Faggioni" — `site.name` in
  `site-data.json`, feeds the header, footer copyright, OG image, and `Person` JSON-LD
  automatically on rebuild.
- Tagline: went through a few rounds — "Music for film, stage & sound." (original) → "Music for
  film, stage & art." → landed on **"Music for film, stage & beyond."** (`site.tagline` in
  `site-data.json`). "Beyond" was picked deliberately: the user has done game audio in the past and
  didn't want to promise it's current work (ruling out an earlier "…& interactive" idea), but also
  didn't want the tagline to rule it out for a prospective client — "beyond" keeps film/stage
  concrete while leaving the third slot open-ended.
- The intro paragraph (`site.intro`) was updated to use the new name, but is **no longer shown in
  the hero** — `build_index()` in `build.py` dropped the `<p>` under the `<h1>` tagline, and the
  now-unused `.hero p` CSS rule was removed from `style.css`. It's intentionally still wired into
  the page `<meta name="description">` and the `Person` JSON-LD `description` (both still read
  `SITE["intro"]`), so search engines and AI crawlers still get the fuller description even though
  visitors only see the tagline. If the intro text changes, it changes in both places from the one
  edit to `site.intro` — nothing further to update.
- The row of category links under the hero tagline/paragraph on the home page (`SOUNDTRACKS /
  THEATRE / SOUND ART / MUSIC`) was removed — `build_index()` in `build.py` no longer renders the
  `.roles` div, and the now-unused `.hero .roles` CSS rule was removed from `style.css`. Category
  navigation still works via the header's `MENU` dropdown, which was untouched.
- `make_og_image.py`: the name is drawn at a fixed 80px size — fine for "Valerio Faggioni", but the
  longer name overflowed the 1200px canvas. Fixed with an auto-shrink loop (steps the font size
  down from 80px until the rendered name fits within 1000px). If the name changes again and still
  looks tight in `og-image.png`, that's the logic to check.

## Typography (v3.2)
Headings (`h1,h2,h3,.serif` in `style.css`) use **Instrument Sans** (weight 600); body/UI text
stays **Inter**, as it always was — an all-sans pairing, replacing the earlier serif heading font
(Fraunces). Loaded via the Google Fonts `<link>` in `build.py`'s page-head template — search for
`fonts.googleapis.com` there to change either family. To swap the heading font again: change both
the `family=` in that Google Fonts URL (`build.py`) *and* the `font-family` on the `h1,h2,h3,.serif`
rule in `style.css` — they have to match. The placeholder tile SVGs (`build.py`'s `placeholder_svg()`)
and `make_og_image.py`'s name text were also updated to the sans-serif direction (the OG image uses
a local system sans-bold font — Pillow can't reach Google Fonts at render time — so it won't be
pixel-identical to the on-page heading font, just the same spirit).

## Reviews on Listen, awards on Bio (v3.15)
The separate Reviews page (v3.14) is gone (`build.py` deletes a stale `reviews.html`); the menu is
back to Listen, Bio, IMDb, Contact. **Reviews** now render at the bottom of `listen.html` via
`reviews_html()` (grouped by record, plus the Chaindlk interview), from the `reviews` block in
`site-data.json`. **Awards & selections** is a list on `bio.html` between the bio text and the socials,
from the new `awards` block (`recognition` + `work`); the same entries go into the Person JSON-LD
`award` property on that page only, since it is visible there. Nothing else changed; the open
items from v3.14 still apply (review urls; Sud e Magia / The Late Season OST one album or two;
whether Italian-outlet quotes are translations). Showreel and collaborator quotes were considered
and deliberately left out (film licensing; not customary in the industry).

## Reviews page (v3.14) — superseded by v3.15
New `reviews.html` (menu + footer: Listen, **Reviews**, Bio, IMDb, Contact), built by `build_reviews()`
from the `reviews` block in `site-data.json`: `groups` (title, optional subtitle, `items` of
outlet/quote/url) grouped by record, plus `interviews`. Content comes from his old Google Sites
reviews page; each quote is a short fragment (under 15 words) with the outlet name, linked to the
full review once `url` is filled in (the build prints which outlets still have no link; outlet names
are plain text until then). Longer excerpts: paste the exact text wanted into `quote`. No Review
structured data on purpose (self-published reviews of your own work are not eligible for rich
results). Open: the review urls; whether "Sud e Magia" and "The Late Season OST" are one album or
two (grouped under one heading, as on the old page); whether quotes from Italian outlets
(Ondarock, The New Noise, Rockerilla) are translations ("translated from Italian" note).

## Content update (v3.13) — 19 projects, Records category
Source: `content-template_website_1_nov_2026.numbers` + the Archive.zip pictures. Added 10 projects
(Cercando Itaca, Unfolded, In questo mondo, Lievito madre, In questi giorni, Asino vola, La mezza
stagione, Biutiful Cauntri; records: Form and Disintegration, Bound to Never Rest) and rewrote all
descriptions to "Original score for X, directed by Y." + award line. The spreadsheet's "Fragments of
Light" row is the template example and is not on the site.
- **Categories:** soundtracks -> `film-scores` (Film Scores); `music` -> `records` (Records, for his own
  releases on Eiga). "Records" is the working name — one word in `site-data.json` `categories`.
- **Image fixes made while matching:** the sheet's blank/misplaced image cells were resolved by looking
  at the pictures (`late season cover.jpg` = La mezza stagione, whose international title is *Late
  Season*; `Asino-Vola-3.jpg` = Asino vola). Feuerwerkörper photo replaced (`focal` "center 36%").
- **Optional project fields:** `fit:"contain"` shows a whole square record cover (Form and
  Disintegration) letterboxed instead of cropped; `sort_year` orders a project with no known `year`
  without publishing a date (JSON-LD `dateCreated` is only written when `year` exists).
- **Open items:** *Bound to Never Rest* has no image yet (shows the generated "ADD IMAGE" placeholder
  — add `images/bound-to-never-rest.jpg` and an `"image"` field); *Form and Disintegration* needs a real
  `year` (currently ordered as 2023 via `sort_year`); *Castro* still reads "by Paolo Civati" (as in the
  spreadsheet) — confirm director/"directed by"; director names are initials as typed.
- Title casing: Italian/Lithuanian/German titles in sentence case, English titles in Title Case;
  "Beautiful Cauntri" in the sheet was corrected to the film's title "Biutiful Cauntri".

## Structure change (v3.11) — no category pages, Listen page
- **Categories are now tags only.** The separate category pages (soundtracks/theatre/sound-art/music.html)
  and the menu's "Work" section are gone; `build.py` deletes stale copies. Every project keeps its
  `category` in `site-data.json` and the homepage tile shows it as a small tag. "Soundtracks" was
  renamed **Film Scores** (key `film-scores`). Categories: Film Scores, Theatre, Sound Art, Music
  ("Music" = his own releases). There are no homepage filter tabs; if the list grows past ~15–20
  projects they are a small addition (the data and `data-category` attribute are already there).
- **Year is not shown.** It stays in the data (and in the JSON-LD `dateCreated`) and drives the
  newest-first order; optional `"order": n` on a project breaks ties between same-year projects.
- **Menu / footer:** Listen, Bio, IMDb ↗, Contact.
- **New `listen.html`**, built by `build_listen()` from the `listen` block in `site-data.json`
  (`intro` + `links` list of label/url). Plain outbound links styled like the Bio socials; the page
  shows a "placeholder links" note until the `PLACEHOLDER` urls are replaced. Real links are also
  added to the Person JSON-LD `sameAs`. No embedded players (they set tracking cookies — would need
  a consent notice in the EU); a click-to-load player could be added later.
- Site intro and bio placeholder wording changed from "soundtracks" to "film scores"/"film scoring".

## Grid alignment (v3.10)
`.grid` now spans the same 900px box as the hero and "Selected Work" bar, so the left tile's left
edge lines up with the "S" of "Selected Work" (and the headline) and the right tile's right edge
with the last "s" of "projects" (measured: 0px off at 1440px wide). Tiles keep the v3.8 size
(~326px, 20% smaller than v3.7); the column gap is what grows to absorb the difference: `192px` at
900px+ wide, scaling down as `clamp(60px,21.33vw,192px)` on narrower windows (row gap 47px).
This supersedes the 786px / 78px gap values in the v3.8 section below.

## Homepage scrolling (v3.9)
On the homepage only the project grid scrolls; header, headline and the "Selected Work" bar stay
fixed (footer pinned at the bottom). `build_index()` wraps the grid in `<div class="grid-scroll">`;
the CSS is the last block in `style.css` and only applies on windows >=681px wide AND >=701px tall
(phones/short windows keep normal whole-page scrolling). The hero padding is reduced in that mode
to leave room for tiles, and `site.js` forwards mouse-wheel scrolling from the header/headline area
to the grid. Category pages are unchanged (normal page scroll).

## Typography & layout (v3.8)
Headings and the brand name are set in **Antic Didone** (regular only; `font-synthesis:none`, weight 400),
body in **Inter** — both self-hosted from `fonts/` (no Google Fonts requests; the old Instrument Sans
is gone). Antic Didone lacks letters like č, so `build.py` `didone()` shows them as the plain base
letter in headings only ("Namai namuciai"); body text keeps the real spelling. Brand name 30px
(20px under 680px wide), subtitle "Composer | Soundworker" at 14.4px (13px on phones; `site.role` in
`site-data.json`; JSON-LD `jobTitle` is split into a list). Project images are 20% smaller and
spaced 30% further apart on desktop: `.grid` is `max-width:786px`, gap `47px 78px` (tiles ~326px
wide; was 932px / 36px 60px / ~408px). On phones tiles stay full width. Tiles are narrower than
the hero/"Selected Work" block (`max-width:900px`), so they sit slightly inset — set `.hero` and
`.section-head` to 786px if you want the left edges to line up.

## Theme (v3.7) — white background, medusa drawing
Current state. The wind-turbine texture and the v3.4 black theme are retired: `style.css` `:root`
is back on a white ground (`--bg:#ffffff`, `--text:#111111`, `--muted:#5a5a5a`, `--border:#dcdcdc`),
and `body::before` now shows `medusa-texture.png` — a hand-drawn jellyfish line drawing supplied by
the user (black linework on white, cropped to the drawing). It is laid over the page with
`mix-blend-mode:multiply` (white drops out, only the lines show) at `opacity:0.45`, fixed and
full-viewport behind all content, `background-size:contain` so the whole animal stays visible (the
drawing is portrait; `cover` would crop it hard on desktop). To adjust: `opacity`,
`background-position` or `background-size` on `body::before`. On narrow phones `contain` makes the
drawing fairly small — if that should be bigger, add a mobile media query there.
Because every color was already theme-variable-driven (see the v3.4 checklist below), flipping back
to light needed only the `:root` values plus the dropdown shadow. `make_og_image.py` is a separate
static asset and is still dark — regenerate/redesign it separately if wanted.
The sections below describe the turbine-era (v3.4) state and are kept as history.

## Theme (v3.4) — black background, wind-turbine texture (retired in v3.7)
The whole site now runs a dark theme: `--bg:#0a0a0a`, `--text:#f2f2f2`, `--muted:#a8a8a8`,
`--border:#333333` in `style.css`'s `:root`. This replaced the v3.3 white-background baseline
after a round of live previews (a muted-teal `--bg` was also tried and shown, but black — matching
the wind-turbine reference photo's own dark ground — is what got committed).

A whole-page decorative motif sits in `body::before`, on top of the grain layer: a wind turbine
with concentric wind-flow contour rings, derived from a reference photo the user supplied. Fixed,
full-viewport, `z-index:-1` (behind all content). Source image: `turbine-texture.png` (1400×1400,
grayscale/autocontrast, **not** color-inverted — light linework on the photo's own dark ground).
v3.3 showed this against a white page via `mix-blend-mode:multiply` at `opacity:0.165`. Once the
page background went black in v3.4, the blend mode switched to `mix-blend-mode:screen` (adds light
values onto a dark base — multiply would just vanish against black) at `opacity:0.35` (screen reads
fainter than multiply at the same opacity, hence the increase). To adjust: change `opacity` or
`mix-blend-mode` on `body::before` in `style.css`, or swap `turbine-texture.png` for a different
image (keep `background-size:cover; background-position:center top`).

Everything that had a hardcoded light-theme color had to be swapped for a theme-aware one so it
wouldn't go invisible against black — this is the checklist if the theme changes again:
- `--muted` — darkened `#6b6b6b`→`#4a4a4a` in v3.3 (for contrast against the textured white page),
  then became a *lightening* problem in reverse for v3.4's black page: it's `#a8a8a8` now.
- `.tag` (the category pill on each project tile) — background is always the light `--tile-bg`
  cream, so its text color was decoupled from `--text` and hardcoded to `#111111`; otherwise it
  goes invisible any time `--text` is light (as it now always is).
- `header` — was a translucent white + `backdrop-filter:blur` panel; no flat color could match
  both the flat `--bg` and the texture-multiplied body tone underneath it, so it's `background:
  transparent` now (shows the same body background as the rest of the page — no seam, but also no
  more "frosted glass" separation from content once the page scrolls under it).
- `.dropdown` (nav menu panel) and `.field input/textarea` (contact form) — were hardcoded `#fff`;
  now `background:var(--bg)`.
- `.submit-btn` — was `background:var(--text); color:#fff`, which breaks the moment `--text` isn't
  dark anymore (white text on a white button). Now `color:var(--bg)` instead of the hardcoded
  white, so it inverts correctly with the theme automatically.
- `.bio-text p` — was a hardcoded `#333` (near-invisible on black); now `color:var(--text)`.
- The header logo mark (inline SVG in `build.py`'s `nav_html()`) — was `fill="#111"` circle /
  `stroke="#fff"` wave; both hardcoded to the light-theme assumption. Now `fill="var(--text)"` /
  `stroke="var(--bg)"` — since it's inline SVG in the HTML (not a separate image file), CSS
  variables apply to it directly, so it self-inverts with the theme like everything else.
- `make_og_image.py`'s OG image is a separate static asset (Pillow, not CSS) and was already dark
  (`bg=(17,17,17)`) — untouched by this pass, no fix needed there.

### Retired experiments
Several earlier texture directions were prototyped and explicitly scrapped before landing on the
turbine motif above; this section is a map of that history so nobody re-treads it by accident.

- **Haeckel jellyfish motif** (v2.1 → v2.9, Aug 21): a line-art jellyfish for the hero, modeled on
  a Haeckel plate + a real jellyfish photo. Nine rounds never converged — user's final verdict:
  *"It still very distant from the supplied references let's stop here for now it seems we hit a
  wall."* Paused, then its CSS was removed outright. Generator: `make_motif.py` → `motif.svg`
  (kept, not wired in). **Lesson**: procedural/parametric generation compared to a reference "by
  eye" struggled to hit a specific recognizable silhouette across all nine rounds — if ever
  revisited, trace actual coordinates off the reference image instead of generating from
  angles/curves/randomness.
- **Ligeti/Wehinger score texture** (v3.0 → v3.1, Aug 23): a whole-page tiled texture in the
  jellyfish's old `body::before` slot. v3.0 generated random marks "inspired by" a Ligeti
  *Artikulation* score photo the user shared — read as "random speckles, no shape recognizable."
  v3.1 fixed that by tracing the actual reference image (color-segmentation + contour
  simplification via OpenCV) instead of generating randomly — much closer, and confirmed the same
  lesson as the jellyfish: trace real references, don't approximate them procedurally. Generator:
  `make_score_texture.py` + `reference/ligeti-artikulation-score.jpg` → `score-texture.svg` (kept,
  not wired in).
- **Marbled grunge / dot-matrix bursts / spectrogram waterfall** (Aug 27, same day): three more
  candidates, each traced/derived from a user-found reference image (a watermarked Vecteezy grunge
  texture, an unlicensed Pinterest dot-burst image, and a teal spectrogram screenshot) — built as
  **original procedural generators**, not embeddings of the reference files themselves, since none
  of the sources were clearly licensed for use in the delivered site. All three were built as
  live-site prototypes via a temporary CSS override (never committed to `style.css`) for
  comparison, then the whole direction was scrapped in favor of reverting to the clean grain-only
  baseline. Generators kept for reference: `make_grunge_texture.py` → `grunge-texture.svg`,
  `make_dot_texture.py` → `dot-texture.svg`, `make_spectrogram_texture.py` →
  `spectrogram-texture.svg`.
- **If the turbine motif is ever swapped out again**: `body::before` in `style.css` is the working
  slot — same `mix-blend-mode:multiply` + low `opacity` pattern the grain layer (`body::after`)
  uses, but referencing an external image file (`url("turbine-texture.png")`) rather than an
  inline data URI, since a raster photo is too large to inline sensibly. Any of the retired SVGs
  above could go back in the same way (`url("FILE.svg")`, or inline as a data URI since SVGs are
  small — see prior versions of this doc / git history for the exact inline syntax used before).

## Files
- `site-data.json` — **the single source of content.** Projects, bio, socials, contact email,
  domain. Edit this, not the HTML files directly (see below).
- `build.py` — reads `site-data.json` and generates every HTML page, `sitemap.xml`, and
  `robots.txt`. Run `python3 build.py` after any edit to `site-data.json`.
- `make_og_image.py` — regenerates `og-image.png` from the name/role/tagline in
  `site-data.json`. Run `python3 make_og_image.py` if you change those fields.
- `medusa-texture.png` — the current live background image, referenced from `body::before` in
  `style.css`. See "Theme (v3.7)" above. (`turbine-texture.png` was removed.)
- `images/` — real project photos, referenced from each project's `"image"` field in
  `site-data.json`. See "Real project photos (v3.5)" above.
- `make_motif.py`, `make_score_texture.py`, `make_grunge_texture.py`, `make_dot_texture.py`,
  `make_spectrogram_texture.py` (and their `.svg` outputs, plus `reference/` for the score
  texture's source photo) — retired background-texture generators, kept for reference only, none
  currently wired into `style.css`. See "Retired experiments" above.
- `style.css`, `site.js` — shared across every page, not generated, edit directly if needed.
- `index.html`, `soundtracks.html`, `theatre.html`, `sound-art.html`, `music.html`, `bio.html`,
  `contact.html` — generated output. Don't hand-edit these; edit `site-data.json` and re-run
  `build.py`, or they'll be overwritten next time anyway.
- `og-image.png` — the social share preview image.
- `robots.txt`, `sitemap.xml` — generated output, same rule as the HTML files.

## Before publishing
Two placeholders in `site-data.json` need real values:
- `site.domain` — currently `https://YOUR-DOMAIN.com`. Set it to your actual domain (used in
  canonical URLs, sitemap, Open Graph tags, and structured data).
- `site.contact_email` — currently `YOUR-EMAIL@example.com`. The address the contact form
  sends to.

After changing either, run `python3 build.py` to regenerate the site, and `python3
make_og_image.py` if you also changed the tagline/name/role.

Also worth knowing: with the placeholder projects removed (v3.5), the "Sound Art" and "Music"
category pages currently have zero projects — they render a plain "No projects tagged ... yet."
message rather than breaking, but a visitor clicking those in the nav will see an empty page until
there's real content in one of those categories.

## Updating content going forward
Same workflow as before, just one step longer:
1. Edit `site-data.json` (add a project, update bio, fix a social link — or send Claude the
   new content / the filled-in `content-template.xlsx` and have it edit this file for you).
2. Run `python3 build.py`.
3. Upload the changed files to your host (only the files that changed need re-uploading —
   e.g. adding a soundtrack touches `index.html`, `soundtracks.html`, and `sitemap.xml`).

## Requirements to run the generator
Python 3 with Pillow installed (`pip install pillow`) — only needed for
`make_og_image.py`. `build.py` itself uses only the Python standard library.

## v3.16
- Removed Alza la voce, David, Lievito madre (and their images).
- Added the Bound to Never Rest cover (square, shown with `fit: contain`).
- Homepage headline is now "Composer | Soundworker".
- Real bio paragraph, intro, email, IMDb, Spotify, SoundCloud, YouTube, Instagram. LinkedIn dropped (empty).
- New optional `featured` rank per project: ranked first in rank order, then the rest newest-first.
  Ranks from the 18 Dec sheet; I conigli non hanno le ali shares rank 5 with Cercando Itaca and sits right after it.

## v3.17
- Awards section removed from the Bio page and from the Person structured data (the `awards` block stays in site-data.json, unused).
- Listen page: click-to-load SoundCloud playlist (`listen.playlist_url`). Nothing from SoundCloud loads until the visitor clicks.

## v3.18
- Readability: soft white halo (text-shadow) behind text so medusa tentacles don't clash with it.
- Removed the thin lines under the header (name/subtitle) and under the homepage headline.

## v3.19
- Medusa opacity 0.45 → 0.30 (readability). The white halo from v3.18 is removed again. Header and headline lines stay removed.

## v3.20
- SoundCloud playlist URL changed to the canonical set URL (soundcloud.com/valeriolab/sets/selected-works), tracking parameters dropped.

## v3.21
- SoundCloud playlist now uses the embed address from SoundCloud (api.soundcloud.com/playlists/…), 300px tall, with credit links under it. Setting: `listen.playlist_embed` / `listen.playlist_page`.

## v3.22
- SoundCloud player: classic (non-visual) layout, 450px, so the track list shows and tracks can be played from the page; autoplay off. Test it from the hosted site or a local server (python3 -m http.server), not by double-clicking the html file.

## v3.23
- Domain set to https://valeriolab.com (canonical links, sitemap, share tags). Added CNAME file for GitHub Pages.

## v3.24
- Removed the "Composer | Soundworker" line under the name in the header (the homepage headline stays; role still used in metadata).
- Reviews and Playlist headings and the record titles under Reviews: Inter semibold (Antic Didone has no bold), Reviews at page-title size.
- Bandcamp link added to Listen and Bio (https://valeriolab.bandcamp.com).
- Unfolded removed; Sud e Magia (Records, "Music and Studies for ‘Semina il vento’") takes its place in the order. No cover yet: it shows the colour placeholder until `images/sud-e-magia.jpg` is added.

## v4.0 — new layout (from "new_website_valeriolab.pdf")
- Homepage is one scrolling page, no medusa: name + role + nav block (Listen / bio | reviews | imdb / contact) next to the portrait, SoundCloud playlist strip (click-to-load, 166px), then "Selected works" in 3 columns. Each tile: image, title, category, festival credits/wins (`credit` list per project in site-data.json).
- New Reviews page (reviews + Awards & selections). Awards removed from nothing else; Bio is bio + links only.
- Listen page is now links only: Bandcamp, Spotify, YouTube, SoundCloud.
- Sub-pages keep the medusa; header is brand + inline links (the Menu dropdown is gone).
- `images/portrait.jpg` (315px, from the sketch supplied); `site.portrait` in site-data.json.

## v4.1
- Homepage proportions follow the Berlinale Talents profile: full-width, name on one line (sentence case), role "Composer", Explore/Online link rows, large square portrait on the right (46% width), "Send me a message" button fixed at the bottom.
- SoundCloud playlist is now a plain iframe with SoundCloud's own embed code (no click-to-load script). `soundcloud-test.html` holds nothing but that embed, for diagnosing.
- Portrait upscaled 3x (source was 315px); a larger original would look sharper.

## v4.2
- SoundCloud player: classic layout (visual=false), 450px tall, so the track list shows (the visual layout at 300px showed only the cover banner).

- soundcloud-test.html now shows three embed variants (A/B/C) for diagnosis.

## v4.3
- Player capped at 880px wide / 360px tall; works grid uses fixed ~300px tiles (as many columns as fit, left-aligned) instead of stretching across the whole page.

## v4.4
- Player and Selected works share one centred 960px column; player sits in a bordered box (iframe stays 880px wide, centred). Works: exactly 3 tiles per row (2 on phones).
- Explore/Online labels removed; the nav block is back to Listen / bio | reviews | imdb / contact.

## v4.5
- New portrait (full-bleed bust, 20% smaller on the page), role line 10% bigger, home nav: music | bio | reviews | imdb + contact. YouTube link -> /@eigalabel/videos. Custom favicon + header logo from medonte.gif (170x153 source, padded to square; a larger original would be crisper).

## v4.6
- Listen is now Music everywhere (music.html; listen.html is a redirect stub). Page eyebrow "Records" removed.
- Contact: "Get in touch" removed; the e-mail address is no longer in the page text or source (stored base64 in `site.contact_email_b64`, decoded by site.js when the form is sent). If you change the address, update both `contact_email` and `contact_email_b64` (python3 -c "import base64;print(base64.b64encode(b'new@address').decode())").
- Reviews page: eyebrow "Press and awards". Awards: two Best Original Score entries first, Unfolded last. Tile credits updated to match.
- Brand name no longer all caps; "Send me a message" button removed; sticky header gets a light translucent background.
- New images: Sud e Magia cover, La mezza stagione.

## v4.7
- Contact intro line removed; address now valeriolab@gmail.com (hidden, base64).
- Homepage menu in Antic Didone.
- Header background only appears once scrolled, so the medusa head is no longer cut at the top.
- Tile credit lines under project titles removed (data kept in site-data.json "credit").

## v4.8
- Homepage portrait moved 10% up and 15% left (desktop only; unchanged on narrow screens).
