#!/usr/bin/env python3
"""Apply social cards, per-page meta descriptions and the Organization schema
to the built pages in site/. Mirrors the logic in source/src/lib/seo.ts so the
static output matches what the Astro project produces.

Run after scripts/tools/og_cards.py:  python3 scripts/tools/seo_meta.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
ORIGIN = "https://dadaexotics.com"
COLLECTIONS = {"exotics": "Dada Exotics", "daily": "Dada Daily"}

ORGANIZATION = {
    "@context": "https://schema.org",
    "@type": "Organization",
    "name": "Dada Exotics",
    "alternateName": "Dada",
    "url": ORIGIN,
    "logo": ORIGIN + "/manus-storage/dada-logo_57573521.png",
    "image": ORIGIN + "/og/default.jpg",
    "description": "Dada Exotics is a New York craft cannabis brand: small-batch flower for adults 21+, sold through licensed New York dispensaries.",
    "slogan": "Grown Rare.",
    "email": "info@dadaexotics.com",
    "areaServed": {"@type": "State", "name": "New York"},
    "contactPoint": [{"@type": "ContactPoint", "contactType": "wholesale enquiries", "email": "info@dadaexotics.com", "areaServed": "US-NY"}],
    "sameAs": ["https://www.instagram.com/dadaexoticsny"],
}


def meta_description(copy, max_length=160):
    """Port of metaDescription() in source/src/lib/copy.ts."""
    normalized = re.sub(r"\s+", " ", copy).strip()
    if len(normalized) <= max_length:
        return normalized
    prefix = normalized[: max_length - 1]
    endings = list(re.finditer(r"[.!?](?=\s|$)", prefix))
    if endings:
        return prefix[: endings[-1].start() + 1]
    boundary = prefix.rfind(" ")
    return prefix[: boundary if boundary > 0 else len(prefix)].rstrip() + "…"


def series(items):
    items = [i for i in items if i]
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def strain_description(s):
    genetics = (s.get("genetics") or "").rstrip(". ")
    flavors = series([f.lower() for f in s.get("flavors", [])[:3]])
    terps = series(s.get("terpenes", [])[:2])
    text = f"{s['name']} by Dada Exotics — {genetics}."
    if flavors:
        text += f" {flavors[0].upper()}{flavors[1:]} notes"
        text += f"; {terps} terpenes." if terps else "."
    text += " Strain profile, lab results and where to find it in New York."
    return meta_description(text)


def release_description(r, s):
    collection = COLLECTIONS.get(r.get("collection"), "Dada")
    where = f"{collection} catalog no. {r['catalogNumber']}" if r.get("catalogNumber") else f"{collection} catalog entry"
    if r.get("firstObserved"):
        where += f", retailer menu checked {r['firstObserved']}"
    title = r["title"].split(" — ")[0]
    text = f"{title} {r['format'].lower()} release record ({where}), linked to the {s['name']} strain profile, original source notes and retailer availability."
    return meta_description(text)


def attr(v):
    return v.replace("&", "&#38;").replace('"', "&#34;")


def set_meta(page, description=None, image=None, image_alt=None):
    if description:
        d = attr(description)
        page = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + d + m.group(2), page)
        page = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + d + m.group(2), page)
        page = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")', lambda m: m.group(1) + d + m.group(2), page)
    if image:
        url = ORIGIN + image
        page = re.sub(r'(<meta property="og:image" content=")[^"]*(">)', lambda m: m.group(1) + url + m.group(2), page)
        page = re.sub(r'(<meta name="twitter:image" content=")[^"]*(">)', lambda m: m.group(1) + url + m.group(2), page)
        page = re.sub(r'<meta property="og:image:(?:width|height|alt|type)" content="[^"]*">', "", page)
        page = re.sub(r'<meta name="twitter:image:alt" content="[^"]*">', "", page)
        extra = f'<meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{attr(image_alt)}">'
        page = re.sub(r'(<meta property="og:image" content="[^"]*">)', lambda m: m.group(1) + extra, page, count=1)
        page = re.sub(r'(<meta name="twitter:image" content="[^"]*">)', lambda m: m.group(1) + f'<meta name="twitter:image:alt" content="{attr(image_alt)}">', page, count=1)
    return page


def main():
    strains = {s["path"].strip("/"): s for s in json.loads((ROOT / "source/src/data/strains.json").read_text())}
    by_id = {s["id"]: s for s in strains.values()}
    releases = {r["id"]: r for r in json.loads((ROOT / "source/src/data/releases.json").read_text())}
    org = json.dumps(ORGANIZATION, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    counts = {"strain": 0, "release": 0, "other": 0}
    for path in sorted(SITE.rglob("*.html")):
        page = path.read_text()
        if 'property="og:image"' not in page:
            continue
        rel = path.relative_to(SITE).parent.as_posix()
        page = re.sub(r'<script type="application/ld\+json">\{"@context":"https://schema.org","@type":"Organization".*?</script>',
                      lambda m: f'<script type="application/ld+json">{org}</script>', page, count=1, flags=re.S)
        if rel in strains and 'name="robots" content="noindex' not in page:
            s = strains[rel]
            card = f"/og/{rel}.jpg" if (SITE / "og" / f"{rel}.jpg").exists() else "/og/default.jpg"
            page = set_meta(page, strain_description(s), card, f"{s['name']} cannabis flower — Dada Exotics strain archive")
            counts["strain"] += 1
        elif rel.startswith("releases/") and rel.split("/", 1)[1] in releases:
            r = releases[rel.split("/", 1)[1]]
            s = by_id[r["strainId"]]
            slug = s["path"].strip("/")
            card = f"/og/{slug}.jpg" if (SITE / "og" / f"{slug}.jpg").exists() else "/og/default.jpg"
            page = set_meta(page, release_description(r, s), card, f"{s['name']} — Dada release record")
            counts["release"] += 1
        elif rel in ("stockists", "locations"):
            page = set_meta(page, None, "/og/stockists.jpg", "Dada Exotics New York stockist directory")
            counts["other"] += 1
        else:
            page = set_meta(page, None, "/og/default.jpg", "Dada Exotics — Grown Rare. New York craft cannabis")
            counts["other"] += 1
        path.write_text(page)
    print(counts)


if __name__ == "__main__":
    main()
