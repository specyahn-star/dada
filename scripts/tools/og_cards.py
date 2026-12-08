#!/usr/bin/env python3
"""Generate 1200x630 Open Graph / social cards.

  site/og/default.jpg        brand card (home and general pages)
  site/og/stockists.jpg      stockist directory card
  site/og/<strain-slug>.jpg  one card per strain that has a cutout

Run: python3 scripts/tools/og_cards.py
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
OUT = SITE / "og"
W, H = 1200, 630
INK, PAPER, ACID, MUTED = (23, 25, 21), (243, 242, 236), (216, 238, 101), (150, 153, 142)
DISPLAY = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
BODY = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
LOGO = SITE / "manus-storage/dada-logo_57573521.png"


def font(path, size):
    return ImageFont.truetype(path, size)


def stage():
    """Dark stage with a soft spotlight on the right and fine grain."""
    img = Image.new("RGB", (W, H), INK)
    glow = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(glow)
    d.ellipse((620, -120, 1260, 560), fill=80)
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img = Image.composite(Image.new("RGB", (W, H), (70, 76, 60)), img, glow)
    floor = Image.new("L", (W, H), 0)
    ImageDraw.Draw(floor).ellipse((640, 470, 1220, 600), fill=90)
    floor = floor.filter(ImageFilter.GaussianBlur(40))
    img = Image.composite(Image.new("RGB", (W, H), (8, 9, 7)), img, floor)
    noise = Image.effect_noise((W, H), 18).convert("L")
    img = Image.blend(img, Image.merge("RGB", (noise, noise, noise)), 0.035)
    return img


def logo(img, x, y, width):
    mark = Image.open(LOGO).convert("RGBA")
    mark = mark.resize((width, round(mark.height * width / mark.width)), Image.LANCZOS)
    img.paste(mark, (x, y), mark)


def fit_lines(draw, text, max_width, start, minimum, max_lines=2):
    """Largest display size at which the name wraps into at most max_lines."""
    words = text.split()
    for size in range(start, minimum - 1, -2):
        f = font(DISPLAY, size)
        lines, line = [], ""
        for w in words:
            trial = (line + " " + w).strip()
            if draw.textlength(trial, font=f) <= max_width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = w
        lines.append(line)
        if len(lines) <= max_lines and all(draw.textlength(l, font=f) <= max_width for l in lines):
            return f, lines
    return font(DISPLAY, minimum), lines


def flower(img, cutout_path):
    cut = Image.open(cutout_path).convert("RGBA")
    box_h, box_w = 500, 470
    scale = min(box_h / cut.height, box_w / cut.width)
    cut = cut.resize((round(cut.width * scale), round(cut.height * scale)), Image.LANCZOS)
    x = 915 - cut.width // 2
    y = 548 - cut.height
    shadow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shadow).ellipse((x + cut.width * 0.12, 528, x + cut.width * 0.88, 572), fill=150)
    shadow = shadow.filter(ImageFilter.GaussianBlur(16))
    img.paste((0, 0, 0), (0, 0), shadow)
    img.paste(cut, (x, y), cut)


def strain_card(strain, cutout):
    img = stage()
    flower(img, cutout)
    d = ImageDraw.Draw(img)
    logo(img, 64, 56, 150)
    d.text((64, 128), "STRAIN ARCHIVE", font=font(MONO, 17), fill=MUTED)
    f, lines = fit_lines(d, strain["name"].upper(), 600, 112, 60)
    y = 330 - (len(lines) * f.size * 0.92) / 2
    for line in lines:
        d.text((60, y), line, font=f, fill=PAPER)
        y += f.size * 0.92
    genetics = strain.get("genetics") or ""
    gf = font(BODY, 24)
    words, rows, row = genetics.split(), [], ""
    for w in words:
        trial = (row + " " + w).strip()
        if d.textlength(trial, font=gf) <= 560:
            row = trial
        else:
            rows.append(row)
            row = w
    if row:
        rows.append(row)
    rows = rows[:2]
    if len(rows) == 2 and len(" ".join(rows)) < len(genetics):
        rows[1] = rows[1].rstrip(",.;") + "…"
    gy = y + 18
    for r in rows:
        d.text((64, gy), r, font=gf, fill=(205, 206, 198))
        gy += 32
    tags = [t.upper() for t in (strain.get("flavors") or [])[:3]]
    tx, tf = 64, font(MONO, 16)
    for t in tags:
        w = d.textlength(t, font=tf) + 28
        d.rounded_rectangle((tx, 540, tx + w, 574), radius=17, outline=ACID, width=2)
        d.text((tx + 14, 548), t, font=tf, fill=ACID)
        tx += w + 10
    d.text((W - 64, 588), "DADAEXOTICS.COM · 21+", font=font(MONO, 15), fill=MUTED, anchor="ra")
    return img


def default_card(title_lines, kicker, photo=None):
    img = stage()
    if photo:
        pic = Image.open(photo).convert("RGB")
        scale = H / pic.height
        pic = pic.resize((round(pic.width * scale), H), Image.LANCZOS)
        pic = pic.crop((pic.width - 600, 0, pic.width, H)) if pic.width > 600 else pic
        mask = Image.new("L", (pic.width, H))
        mask.putdata([min(255, int(255 * x / 240)) for _ in range(H) for x in range(pic.width)])
        img.paste(pic, (W - pic.width, 0), mask)
    d = ImageDraw.Draw(img)
    logo(img, 64, 56, 190)
    d.text((64, 148), kicker, font=font(MONO, 17), fill=MUTED)
    f = font(DISPLAY, 104)
    y = 250
    for i, line in enumerate(title_lines):
        d.text((60, y), line, font=f, fill=ACID if i == len(title_lines) - 1 else PAPER)
        y += 96
    d.text((64, 572), "NEW YORK CRAFT CANNABIS · FOR ADULTS 21+", font=font(MONO, 16), fill=MUTED)
    return img


def main():
    OUT.mkdir(exist_ok=True)
    strains = json.loads((ROOT / "source/src/data/strains.json").read_text())
    made = 0
    for s in strains:
        slug = s["path"].strip("/")
        cut = SITE / "assets/cutouts" / f"{slug}.webp"
        if not cut.exists():
            continue
        strain_card(s, cut).save(OUT / f"{slug}.jpg", quality=84, optimize=True, progressive=True)
        made += 1
    default_card(["GROWN", "RARE."], "NEW YORK / STRAIN ARCHIVE", SITE / "manus-storage/campaign-a_b98e72ea.jpg").save(OUT / "default.jpg", quality=84, optimize=True, progressive=True)
    default_card(["KNOW", "WHERE."], "NEW YORK / STOCKIST DIRECTORY", SITE / "manus-storage/campaign-b_763807f1.jpg").save(OUT / "stockists.jpg", quality=84, optimize=True, progressive=True)
    print(f"{made} strain cards + default + stockists in {OUT}")


if __name__ == "__main__":
    main()
