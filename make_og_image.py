from PIL import Image, ImageDraw, ImageFont
import json

with open("site-data.json") as f:
    data = json.load(f)

W, H = 1200, 630
bg = (17, 17, 17)          # --text
accent = (181, 72, 42)     # --accent
cream = (244, 242, 239)    # --tile-bg

img = Image.new("RGB", (W, H), bg)
draw = ImageDraw.Draw(img)

sans_bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
sans = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

role_font = ImageFont.truetype(sans, 30)
tag_font = ImageFont.truetype(sans, 24)

# small monogram mark (circle + soundwave), same motif as the site logo
cx, cy, r = 100, 100, 46
draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255))
wave = [(cx - 30, cy + 12), (cx - 12, cy - 14), (cx, cy + 18), (cx + 14, cy - 18), (cx + 30, cy + 12)]
draw.line(wave, fill=bg, width=7, joint="curve")

name = data["site"]["name"]
role = data["site"]["role"].upper()
tagline = data["site"]["tagline"]

# name auto-shrinks to fit the canvas width instead of overflowing —
# needed once "Valerio Faggioni" became the longer "Valerio Camporini
# Faggioni" and the fixed 80px size started running off the right edge.
NAME_MAX_WIDTH = 1000
name_size = 80
name_font = ImageFont.truetype(sans_bold, name_size)
while draw.textlength(name, font=name_font) > NAME_MAX_WIDTH and name_size > 40:
    name_size -= 2
    name_font = ImageFont.truetype(sans_bold, name_size)

name_y = 220 + (80 - name_size)  # keep baseline roughly anchored as size shrinks
draw.text((100, name_y), name, font=name_font, fill=(255, 255, 255))
draw.text((102, 320), role, font=role_font, fill=accent, tracking=2)

# tagline wrapped
tag_font2 = ImageFont.truetype(sans, 32)
words = tagline.split()
lines, cur = [], ""
for w in words:
    test = (cur + " " + w).strip()
    if draw.textlength(test, font=tag_font2) > 900:
        lines.append(cur)
        cur = w
    else:
        cur = test
if cur:
    lines.append(cur)
y = 400
for line in lines:
    draw.text((100, y), line, font=tag_font2, fill=cream)
    y += 44

img.save("og-image.png")
print("saved og-image.png")
