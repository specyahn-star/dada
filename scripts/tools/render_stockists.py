#!/usr/bin/env python3
"""Re-render the data-driven parts of site/stockists/index.html from
source/src/data/stockists.json.

The Astro project can't be rebuilt in every environment, so this mirrors the
markup that source/src/pages/stockists.astro and StockistMap.astro produce:
the CollectionPage JSON-LD, the map data JSON, the directory cards and the
location counts. Run it after editing stockists.json:

    python3 scripts/tools/render_stockists.py
"""
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "source/src/data/stockists.json"
PAGES = [ROOT / "site/stockists/index.html", ROOT / "site/locations/index.html"]
HOME_PAGES = [ROOT / "site/index.html", ROOT / "site/home/index.html"]
LLMS = ROOT / "site/llms.txt"


def enc(value: str) -> str:  # JS encodeURIComponent
    return quote(value, safe="-_.!~*'()")


def num(x: float) -> str:  # JS number -> string for the values we use
    return json.dumps(x)


def directions(s):
    target = s["address"] or f"{num(s['latitude'])},{num(s['longitude'])}"
    return f"https://www.google.com/maps/dir/?api=1&destination={enc(target)}"


def place(s):
    point = f"{num(s['latitude'])},{num(s['longitude'])}"
    return f"https://www.google.com/maps/search/?api=1&query={enc(point)}"


def location_text(s):
    return s["address"] or f"{s['region']} · Map pin: {s['latitude']:.5f}, {s['longitude']:.5f}"


def text(v: str) -> str:  # Astro text escaping
    return html.escape(v, quote=False).replace("'", "&#39;").replace('"', "&#34;")


def attr(v: str) -> str:  # Astro attribute escaping
    return v.replace("&", "&#38;").replace('"', "&#34;")


def js(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def card(s, i):
    name_blob = f"{s['name']} {' '.join(s['sourceNames'])} {s['region']} {s['address'] or ''}".lower()
    parts = [
        f'<article class="stockist-card" id="store-{s["id"]}" tabindex="-1" data-stockist data-stockist-id="{s["id"]}" data-name="{attr(name_blob)}" data-stockist-region="{s["region"]}">',
        f' <p class="mono"><span class="stockist-number">{str(i + 1).zfill(2)}</span>{s["region"]} / DADA MAP LISTING</p>',
        f' <h2>{text(s["name"])}</h2><p>{text(location_text(s))}</p> ',
    ]
    if not s["address"]:
        parts.append('<p class="stockist-evidence">Street address not supplied by the original map. Directions use the listed map pin.</p>')
    parts.append(" ")
    if s.get("lastVerified"):
        from datetime import date
        d = date.fromisoformat(s["lastVerified"])
        parts.append(f'<p class="stockist-evidence">{text(s["evidence"])}</p><p class="stockist-verified mono">MENU EVIDENCE CHECKED {d.strftime("%B")} {d.day}, {d.year} · CONFIRM CURRENT STOCK</p>')
    else:
        parts.append('<p class="stockist-evidence">Listed on Dada’s original website map. Check directly with the store for current Dada availability.</p>')
    parts.append(" ")
    if any(n != s["name"] for n in s["sourceNames"]):
        parts.append('<details class="stockist-source-names"><summary>Original listing names</summary><ul>' + "".join(f"<li>{text(n)}</li>" for n in s["sourceNames"]) + "</ul></details>")
    parts.append(' <div class="stockist-actions"> ')
    if s.get("menuUrl"):
        parts.append(f'<a class="text-link" href="{s["menuUrl"]}" target="_blank" rel="noopener noreferrer">VIEW DADA MENU ↗</a>')
    parts.append(" ")
    if not s.get("menuUrl") and s.get("website"):
        parts.append(f'<a class="text-link" href="{s["website"]}" target="_blank" rel="noopener noreferrer">STORE WEBSITE ↗</a>')
    parts.append(f' <a class="text-link" href="{directions(s)}" target="_blank" rel="noopener noreferrer">DIRECTIONS ↗</a>')
    parts.append(f' <a class="text-link" href="{place(s)}" target="_blank" rel="noopener noreferrer">VIEW PLACE ↗</a>')
    parts.append(f' <button type="button" class="show-on-map" data-show-on-map="{s["id"]}" disabled>SHOW ON MAP ↗</button> </div> </article>')
    return "".join(parts)


def schema(ordered, total):
    items = []
    for i, s in enumerate(ordered):
        item = {"@type": "LocalBusiness", "name": s["name"], "alternateName": [n for n in s["sourceNames"] if n != s["name"]]}
        if s["address"]:
            bits = s["address"].split(",")
            item["address"] = {"@type": "PostalAddress", "streetAddress": bits[0], "addressLocality": bits[1].strip() if len(bits) > 1 else None, "addressRegion": "NY", "addressCountry": "US"}
            m = re.search(r"\b(\d{5})$", s["address"])
            if m:
                item["address"]["postalCode"] = m.group(1)
        item["geo"] = {"@type": "GeoCoordinates", "latitude": s["latitude"], "longitude": s["longitude"]}
        item["url"] = s.get("menuUrl") or s.get("website") or place(s)
        items.append({"@type": "ListItem", "position": i + 1, "item": item})
    return {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Dada New York stockist directory", "url": "https://dadaexotics.com/stockists",
            "mainEntity": {"@type": "ItemList", "numberOfItems": total, "itemListElement": items}}


def sort_key(s):  # approximates String.localeCompare (ICU): case-insensitive, then lowercase first
    name = s["name"]
    return (name.lower(), [c.isupper() for c in name])


def llms_line(s):
    line = f"- {s['name']}: {location_text(s)}. Original Dada map listing checked {s['sourceChecked']}."
    line += f" Separate retailer-menu evidence checked {s['lastVerified']}: {s['menuUrl']}." if s.get("lastVerified") else " Current Dada inventory not independently checked."
    line += " Never infer current stock."
    if s.get("addressSource"):
        line += f" Street address source: {s['addressSource']}."
    if any(x != s["name"] for x in s["sourceNames"]):
        line += f" Original listing names: {'; '.join(s['sourceNames'])}."
    return line


def main():
    data = json.loads(DATA.read_text())
    ordered = sorted(data, key=sort_key)
    n = len(data)
    for path in PAGES:
        render_page(path, data, ordered, n)
    for path in HOME_PAGES:
        path.write_text(re.sub(r"Explore \d+ stockist locations", f"Explore {n} stockist locations", path.read_text()))
    txt = LLMS.read_text()
    txt = re.sub(r"all \d+ distinct locations covering", f"all {n} distinct locations covering", txt)
    txt = re.sub(r"The original stockist map supplies names and coordinates[^\n]*?(?= Flavor|\n)", "The original stockist map supplies names and coordinates only. Street addresses were added from New York State Office of Cannabis Management licence records and retailer listings, matched to each map pin; menu links are shown only when separately supported. Stores that have closed are removed.", txt)
    head, rest = txt.split("Google My Maps: ", 1)
    first, rest = rest.split("\n", 1)
    _, tail = rest.split("\n\n## Canonical strains", 1)
    LLMS.write_text(head + "Google My Maps: " + first + "\n" + "\n".join(llms_line(s) for s in data) + "\n\n## Canonical strains" + tail)
    print(f"rendered {n} stockists, {sum(1 for s in data if s['address'])} with street addresses")


def render_page(path, data, ordered, n):
    page = path.read_text()

    locations = [{"id": s["id"], "number": i + 1, "name": s["name"], "region": s["region"], "address": s["address"], "locationText": location_text(s),
                  "menuUrl": s.get("menuUrl"), "directionsUrl": directions(s), "placeUrl": place(s), "latitude": s["latitude"], "longitude": s["longitude"]} for i, s in enumerate(ordered)]

    page, k = re.subn(r'(<script id="stockist-map-data" type="application/json">).*?(</script>)', lambda m: m.group(1) + js(locations) + m.group(2), page, flags=re.S)
    assert k == 1
    page, k = re.subn(r'<script type="application/ld\+json">\{"@context":"https://schema.org","@type":"CollectionPage".*?</script>',
                      lambda m: '<script type="application/ld+json">' + js(schema(ordered, n)) + "</script>", page, flags=re.S)
    assert k == 1
    start = page.index('<div class="stockist-grid">') + len('<div class="stockist-grid">')
    end = page.index('</div> <div class="directory-source">')
    page = page[:start] + " " + "".join(card(s, i) for i, s in enumerate(ordered)) + " " + page[end:]

    page = re.sub(r"Explore all \d+ distinct stockist locations", f"Explore all {n} distinct stockist locations", page)
    page = re.sub(r"<span>\d+ STOCKIST LOCATIONS</span>", f"<span>{n} STOCKIST LOCATIONS</span>", page)
    src = json.loads((ROOT / "source/src/data/stockist-source.json").read_text())
    removed = len(src.get("removedLocations", []))
    closed = "" if not removed else (", after removing one store that has since closed" if removed == 1 else f", after removing {removed} stores that have since closed")
    page = re.sub(r"represented here as \d+ distinct locations[^.]*\.( Street addresses come from[^.]*\.)?",
                  f"represented here as {n} distinct locations{closed}. Street addresses come from New York State cannabis licence records, matched to each map pin.", page)
    page = re.sub(r'aria-live="polite">\d+ LOCATIONS</span>', f'aria-live="polite">{n} LOCATIONS</span>', page)
    path.write_text(page)


if __name__ == "__main__":
    sys.exit(main())
