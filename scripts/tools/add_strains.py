#!/usr/bin/env python3
"""Add new strain profiles to the archive and re-render every static page that
lists strains, mirroring the Astro templates in source/src:

  strains.json (new records first), strain photos (819x1024), strain pages,
  /strains, /collections/*, homepage "Latest archive entries" + counts,
  "Keep exploring" cards on every strain page, sitemap, llms.txt, manus-routes.

Archive order (newest first) = addedOn desc, then legacy catalog number desc —
the same comparator as archiveOrder() in source/src/data/catalog.ts.

    python3 scripts/tools/add_strains.py --check   # validate card renderer only
    python3 scripts/tools/add_strains.py           # apply
Then run cutout.py, og_cards.py and seo_meta.py (see docs/LAUNCH.md).
"""
import hashlib
import html
import json
import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jsonfmt  # noqa: E402
from new_strains_2026_12 import ADDED_ON, MENU_NOTE, NEW  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
DATA = ROOT / "source/src/data"
PHOTOS = Path("/home/claude/work/newphotos")
ORIGIN = "https://dadaexotics.com"
COLLECTIONS = {"exotics": "Dada Exotics", "daily": "Dada Daily"}


# ---------- Astro-compatible escaping ----------
def t(v):  # text node
    return html.escape(v, quote=False)


def a(v):  # attribute value
    return v.replace("&", "&#38;").replace('"', "&#34;")


def ld(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


# ---------- ordering ----------
def archive_order(strains):
    complete = [s for s in strains if s["profileStatus"] == "complete"]
    return sorted(complete, key=lambda s: (s.get("addedOn") or "", int(s.get("legacyNumber") or 0)), reverse=True)


def collection_number(s):
    if s.get("legacyNumber"):
        return str(s["legacyNumber"]).rjust(2, "0")
    return "NEW" if s.get("addedOn") else "—"


def code(s):
    return "DD" if s["collections"][0] == "daily" else "DX"


# ---------- components ----------
def card(s, index):
    search = f"{s['name']} {s['genetics']} {' '.join(s['terpenes'])} {' '.join(s['flavors'])}".lower()
    label = " / ".join(COLLECTIONS[c] for c in s["collections"])
    tags = "".join(f"<span>{f}</span>" for f in s["flavors"][:3])
    return (
        f'<article class="strain-card" data-catalog-item data-search="{a(search)}" data-collection="{a(" ".join(s["collections"]))}" '
        f'data-flavor="{a(" ".join(s["flavors"]))}" data-type="{a(s["type"].lower())}" data-name="{a(s["name"])}"> '
        f'<a href="{s["path"]}" class="card-photo" aria-label="{a("Explore " + s["name"])}"> '
        f'<img src="{s["image"]}" alt="{a(s["name"] + " cannabis flower — Dada" + chr(39) + "s original strain photography")}" width="819" height="1024" loading="{"eager" if index < 3 else "lazy"}"> '
        f'<span class="card-code mono">{code(s)}—{collection_number(s)}</span><span class="card-arrow" aria-hidden="true">↗</span> </a> '
        f'<div class="card-body"><div class="card-meta mono"><span>{t(label)}</span><span>FLOWER</span></div><h3><a href="{s["path"]}">{t(s["name"])}</a></h3>'
        f'<p class="card-genetics">{t(s["genetics"])}</p><div class="flavor-tags">{tags}</div></div> </article>'
    )


def related(s, strains):
    complete = [x for x in strains if x["profileStatus"] == "complete"]
    return [x for x in complete if x["id"] != s["id"] and set(x["flavors"]) & set(s["flavors"])][:3]


def product_ld(s):
    terps = s["terpenes"]
    return {
        "@context": "https://schema.org", "@type": "Product", "name": s["name"], "alternateName": s.get("aliases", []),
        "description": s["description"], "image": ORIGIN + s["image"], "url": ORIGIN + s["path"],
        "category": "Cannabis cultivar archive", "brand": {"@type": "Brand", "name": "Dada"},
        "keywords": ", ".join([s["name"], s["genetics"], *terps, *s["flavors"], "Dada Exotics", "New York cannabis"]),
        "additionalProperty": [
            {"@type": "PropertyValue", "name": "Genetics", "value": s["genetics"]},
            {"@type": "PropertyValue", "name": "Type", "value": s["type"]},
            {"@type": "PropertyValue", "name": "Terpene profile", "value": ", ".join(terps)},
            {"@type": "PropertyValue", "name": "THC / tested batch", "value": s["commercial"]["thc"]},
            {"@type": "PropertyValue", "name": "Dada formats", "value": ", ".join(s["commercial"]["packSizes"])},
        ],
    }


def strain_main(s, strains):
    c = s["commercial"]
    terps = " · ".join(s["terpenes"])
    flav = "".join(f'<a href="/strains?flavor={f}">{f}</a>' for f in s["flavors"])
    cols = "".join(f'<a href="/collections/{x}">{COLLECTIONS[x]}</a>' for x in s["collections"])
    eyebrow = " / ".join(COLLECTIONS[x] for x in s["collections"])
    anchors = "".join(f'<span id="{x}"></span>' for x in s.get("legacyAnchors", []))
    note = f'<p class="archive-note">{t(s["archiveNote"])}</p>' if s.get("archiveNote") else ""
    labs = ""
    if s["labReports"]:
        n = len(s["labReports"])
        links = "".join(f'<a class="text-link" href="{u}" target="_blank" rel="noopener noreferrer">VIEW LAB REPORT {i + 1 if n > 1 else ""} ↗</a>' for i, u in enumerate(s["labReports"]))
        labs = (f'<div class="lab-links"><p class="mono">ORIGINAL LAB DOCUMENTS</p>{links}<p class="small-note">Reports apply to the tested sample, not every future batch. '
                f'External documents are hosted by the source laboratory or original archive host.</p></div>')
    rel = "".join(card(x, 4) for x in related(s, strains))
    return (
        f'<main id="main"> <div class="breadcrumb mono"><a href="/strains">THE STRAIN ARCHIVE</a><span>/</span><span>{t(s["name"].upper())}</span></div> '
        f'<section class="strain-detail"><div class="legacy-anchors" aria-hidden="true">{anchors}</div><div class="detail-photo"><div class="detail-photo-top mono"><span>PERMANENT ARCHIVE</span><span>{code(s)}—{collection_number(s)}</span></div>'
        f'<img src="{s["image"]}" alt="{a(s["name"] + " original cannabis flower photography")}" width="819" height="1024" fetchpriority="high"><span class="detail-photo-note mono">ORIGINAL DADA PHOTOGRAPHY / FLOWER</span></div>'
        f'<div class="detail-info"><p class="eyebrow">{t(eyebrow)}</p><h1>{t(s["name"].upper())}</h1><p class="detail-lineage">{t(s["genetics"])}</p><div class="flavor-tags large-tags">{flav}</div>'
        f'<dl class="spec-list"><div><dt>STRAIN TYPE</dt><dd>{t(s["type"])}</dd></div><div><dt>GENETICS</dt><dd>{t(s["genetics"])}</dd></div><div><dt>TERPENE PROFILE</dt><dd>{t(terps)}</dd></div>'
        f'<div><dt>COLLECTION</dt><dd>{cols}</dd></div><div><dt>THC / TESTED BATCH</dt><dd>{t(c["thc"])}<small>{t(c["thcNote"])}</small></dd></div>'
        f'<div><dt>PACK SIZES</dt><dd>{t(" · ".join(c["packSizes"]))}<small>{t(c["packNote"])}</small></dd></div></dl>'
        f'<div class="detail-actions"><a class="button button-dark" href="/stockists#verified-directory">FIND IT NEAR YOU <span>↗</span></a></div>'
        f'<p class="small-note">A permanent strain profile, not a live stock listing.</p></div></section> '
        f'<section class="detail-story section"><div><p class="eyebrow">01 / THE PROFILE</p><h2>BEYOND<br>THE NAME.</h2></div><div><p class="description-prose">{t(s["description"])}</p>{note}{labs}</div></section> '
        f'<section class="section"><div class="section-heading"><div><p class="eyebrow">03 / KEEP EXPLORING</p><h2>FAMILIAR NOTES.<br>DIFFERENT CUTS.</h2></div>'
        f'<a href="/strains" class="text-link">BACK TO THE ARCHIVE ↗</a></div><div class="strain-grid three-col">{rel}</div></section></main>'
    )


def strain_page(template, s, strains):
    title = f"{s['name']} — Genetics & Strain Profile | Dada Exotics"
    page = template
    page = re.sub(r"<title>.*?</title>", lambda m: f"<title>{t(title)}</title>", page, count=1)
    page = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + a(title) + m.group(2), page)
    page = re.sub(r'(<meta name="twitter:title" content=")[^"]*(")', lambda m: m.group(1) + a(title) + m.group(2), page)
    page = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + ORIGIN + s["path"] + m.group(2), page)
    page = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + ORIGIN + s["path"] + m.group(2), page)
    page = re.sub(r'<script type="application/ld\+json">\{"@context":"https://schema.org","@type":"Product".*?</script>',
                  lambda m: f'<script type="application/ld+json">{ld(product_ld(s))}</script>', page, count=1, flags=re.S)
    page = re.sub(r'<main id="main">.*</main>', lambda m: strain_main(s, strains), page, count=1, flags=re.S)
    return page


# ---------- data ----------
def build_records(old_by_id):
    records = []
    for n in NEW:
        img = PHOTOS / n["photo"]
        raw = img.read_bytes()
        name = f"{n['id']}_{hashlib.md5(raw).hexdigest()[:8]}.jpg"
        rec = {
            "id": n["id"], "name": n["name"], "path": "/" + n["id"], "collections": n["collections"],
            "genetics": n["genetics"], "type": n["type"], "description": n["description"],
            "terpenes": n["terpenes"], "flavors": n["flavors"], "image": f"/manus-storage/{name}",
            "labReports": n["labReports"],
            "source": old_by_id.get(n["id"], {}).get("source") or (n["labReports"][0] if n["labReports"] else None),
            "legacyNumber": None, "aliases": [], "legacyAnchors": [], "profileStatus": "complete",
            "commercial": {"thc": n["commercial"]["thc"], "thcNote": n["commercial"]["thcNote"],
                           "packSizes": n["commercial"]["packSizes"], "packNote": MENU_NOTE},
            "addedOn": ADDED_ON,
        }
        if n.get("archiveNote"):
            rec["archiveNote"] = n["archiveNote"]
        if n["id"] in old_by_id and old_by_id[n["id"]].get("sourceFacts"):
            rec["sourceFacts"] = old_by_id[n["id"]]["sourceFacts"]
        records.append((rec, img, name))
    return records


def save_photo(src, name):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    tw = min(w, round(h * 0.8))
    th = round(tw / 0.8)
    left, top = (w - tw) // 2, (h - th) // 2
    im = im.crop((left, top, left + tw, top + th)).resize((819, 1024), Image.LANCZOS)
    for d in (SITE / "manus-storage", ROOT / "source/public/manus-storage"):
        if d.exists():
            im.save(d / name, "JPEG", quality=90, optimize=True, progressive=True)


# ---------- page updates ----------
def replace_grid(page, cls, inner, after):
    """Replace the cards of the first `<div class="strain-grid {cls}">` that is followed by `after`."""
    pat = re.compile(r'(<div class="strain-grid ' + cls + r'">).*?(' + re.escape(after) + ")", re.S)
    new, n = pat.subn(lambda m: m.group(1) + inner + m.group(2), page, count=1)
    assert n == 1, (cls, after)
    return new


def main():
    check_only = "--check" in sys.argv
    strains = json.loads((DATA / "strains.json").read_text())

    # Validate the card renderer against what the Astro build produced.
    current = (SITE / "strains/index.html").read_text()
    built = re.findall(r'<article class="strain-card" data-catalog-item.*?</article>', current, re.S)
    ordered_now = archive_order(strains)
    mismatches = [s["id"] for i, s in enumerate(ordered_now) if card(s, i) != built[i]]
    print(f"card renderer: {len(ordered_now) - len(mismatches)}/{len(ordered_now)} cards byte-identical", mismatches[:5])
    tmpl = (SITE / "blue-nerdz/index.html").read_text()
    bn = next(s for s in strains if s["id"] == "blue-nerdz")
    m = re.search(r'<main id="main">.*</main>', tmpl, re.S).group()
    hist = re.search(r'<section class="section history-section".*?</section>', m, re.S).group()
    expect = m.replace(hist, "").replace('<a class="text-link" href="#release-history">RELEASE HISTORY ↓</a>', "")
    print("strain page renderer matches blue-nerdz (minus history):", strain_main(bn, strains) == expect)
    if check_only:
        return

    by_id = {s["id"]: s for s in strains}
    records = build_records(by_id)
    new_ids = {r[0]["id"] for r in records}
    strains = [r[0] for r in records] + [s for s in strains if s["id"] not in new_ids]
    (DATA / "strains.json").write_text(jsonfmt.dumps(strains))
    for rec, img, name in records:
        save_photo(img, name)

    ordered = archive_order(strains)
    complete = [s for s in strains if s["profileStatus"] == "complete"]
    n_all = len(ordered)
    n_col = {c: len([s for s in complete if c in s["collections"]]) for c in COLLECTIONS}

    # Strain pages (new + Keep exploring on all)
    for s in complete:
        p = SITE / s["id"] / "index.html"
        if s["id"] in new_ids:
            p.parent.mkdir(exist_ok=True)
            p.write_text(strain_page(tmpl, s, strains))
        else:
            page = p.read_text()
            page = replace_grid(page, "three-col", "".join(card(x, 4) for x in related(s, strains)), "</div></section></main>")
            p.write_text(page)

    # /strains
    p = SITE / "strains/index.html"
    page = p.read_text()
    page = replace_grid(page, "four-col", "".join(card(s, i) for i, s in enumerate(ordered)), '</div><p class="archive-footnote">')
    page = re.sub(r' ?<section class="section verification-section">.*?</div></section>', "", page, count=1, flags=re.S)
    page = re.sub(r"INDEX / \d+ IDENTITIES", f"INDEX / {n_all} IDENTITIES", page)
    page = re.sub(r"Explore \d+ permanent Dada strain identities", f"Explore {n_all} permanent Dada strain identities", page)
    page = re.sub(r'(id="result-count"[^>]*>)\d+ STRAINS', lambda m: f"{m.group(1)}{n_all} STRAINS", page)
    items = [{"@type": "ListItem", "position": i + 1, "name": s["name"], "url": ORIGIN + s["path"]} for i, s in enumerate(ordered)]
    page = re.sub(r'"numberOfItems":\d+,"itemListElement":\[.*?\]\}\}', lambda m: f'"numberOfItems":{n_all},"itemListElement":{ld(items)}}}}}', page, count=1)
    p.write_text(page)

    # /collections/*
    for c in COLLECTIONS:
        p = SITE / f"collections/{c}/index.html"
        page = p.read_text()
        entries = [s for s in ordered if c in s["collections"]]
        page = replace_grid(page, "four-col", "".join(card(s, i) for i, s in enumerate(entries)), "</div></section> </main>")
        page = re.sub(r"(COLLECTION / 0\d · )\d+( STRAINS)", lambda m: f"{m.group(1)}{len(entries)}{m.group(2)}", page)
        page = re.sub(r'(id="result-count"[^>]*>)\d+ STRAINS', lambda m: f"{m.group(1)}{len(entries)} STRAINS", page)
        p.write_text(page)

    # Collection counts + homepage latest entries
    for rel in ("collections/index.html", "index.html", "home/index.html"):
        p = SITE / rel
        page = p.read_text()
        page = re.sub(r"(COLLECTION / 01</span><span>)\d+( STRAINS)", lambda m: f"{m.group(1)}{n_col['exotics']}{m.group(2)}", page)
        page = re.sub(r"(COLLECTION / 02</span><span>)\d+( STRAINS)", lambda m: f"{m.group(1)}{n_col['daily']}{m.group(2)}", page)
        if rel != "collections/index.html":
            page = re.sub(r"\d+ permanent identities\.", f"{n_all} permanent identities.", page)
            latest = "".join(card(s, i + 3) for i, s in enumerate(ordered[:3]))
            page = re.sub(r'(04 / LATEST ARCHIVE ENTRIES.*?<div class="strain-grid three-col">).*?(</div></section>)',
                          lambda m: m.group(1) + latest + m.group(2), page, count=1, flags=re.S)
        p.write_text(page)

    # Sitemap: canonical strains in completeStrains (JSON) order between static routes and releases
    p = SITE / "sitemap.xml"
    sm = p.read_text()
    ids = {s["id"] for s in strains}
    sm = re.sub(r"<url><loc>https://dadaexotics\.com/([a-z0-9-]+)</loc></url>", lambda m: "" if m.group(1) in ids else m.group(0), sm)
    first_release = sm.index(f"<url><loc>{ORIGIN}/releases/")
    sm = sm[:first_release] + "".join(f"<url><loc>{ORIGIN}{s['path']}</loc></url>" for s in complete) + sm[first_release:]
    p.write_text(sm)

    # manus-routes.json: allRoutes = static + strains (JSON order) + releases
    p = SITE / "manus-routes.json"
    routes = json.loads(p.read_text())["routes"]
    static = [r for r in routes if not any(r["path"] == "/" + s["id"] for s in strains) and not r["path"].startswith("/releases/")]
    rels = [r for r in routes if r["path"].startswith("/releases/")]
    routes = static + [{"path": s["path"], "title": s["name"]} for s in strains] + rels
    p.write_text(json.dumps({"routes": routes}, ensure_ascii=False, separators=(",", ":")))

    # llms.txt
    p = SITE / "llms.txt"
    txt = p.read_text()
    txt = re.sub(r"\): \d+ permanent canonical strain identities", f"): {n_all} permanent canonical strain identities", txt)
    txt = re.sub(r"(## Verification-only profiles\n).*?\n\n", lambda m: m.group(1) + "None.\n\n", txt, count=1, flags=re.S)
    lines = "\n".join(f"- [{s['name']}]({ORIGIN}{s['path']}): {s['genetics']}. Flavor families: {', '.join(s['flavors'])}. THC field: {s['commercial']['thc']}." for s in complete)
    txt = re.sub(r"(## Canonical strains\n)(?:- \[.*\n?)+", lambda m: m.group(1) + lines + ("\n" if txt.endswith("\n") else ""), txt, count=1)
    p.write_text(txt)

    print(f"{n_all} complete strains ({n_col}); added/updated: {[r[0]['id'] for r in records]}")


if __name__ == "__main__":
    main()
