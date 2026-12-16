#!/usr/bin/env python3
"""Re-render everything driven by source/src/data/releases.json in site/:
the homepage "Latest drop" grid and /drops (from drop.json), /releases, each release page,
the release-history table on strain pages, and the sitemap.

Mirrors source/src/pages/{index,drops,[slug]}.astro and releases/*.astro so the
static site matches an Astro build. New release pages are cloned from an
existing release page and filled in. Afterwards run og_cards.py and seo_meta.py
(meta descriptions) — or just scripts/tools/refresh_site.sh.

    python3 scripts/tools/render_drops.py
"""
import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
DATA = ROOT / "source/src/data"
COLLECTIONS = {"exotics": "Dada Exotics", "daily": "Dada Daily"}
CODES = {"exotics": "DX", "daily": "DD"}
LABEL = {"listed": "RETAILER LISTED", "catalog": "CATALOG RECORD", "archival": "ARCHIVAL"}
TEMPLATE_RELEASE = "listing-blueberry-haze-2026-10-27"


def t(v):  # Astro text escaping
    return html.escape(v, quote=False).replace("'", "&#39;").replace('"', "&#34;")


def long_date(iso):
    d = date.fromisoformat(iso)
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def badge(r):
    cls = "status-badge listed" if r["status"] == "listed" else "status-badge"
    return f'<span class="{cls}">{LABEL.get(r["status"], "UNCONFIRMED")}</span>'


def strain_row(r):
    sub = f"CATALOG NO. {r['catalogNumber']}" if r.get("catalogNumber") else "RETAILER LISTING"
    when = r.get("releaseDate") or (f"Observed {r['firstObserved']}" if r.get("firstObserved") else "Not supplied")
    return (f'<a class="release-table-row" href="/releases/{r["id"]}"><div><strong>{t(r["title"])}</strong><span class="mono">{sub}</span></div>'
            f'<span>{t(r["format"])}</span><span>{when}</span>{badge(r)}<span>↗</span></a>')


def index_row(r):
    sub = f"COLLECTION CATALOG NO. {r['catalogNumber']}" if r.get("catalogNumber") else "DATED MENU SNAPSHOT"
    when = r.get("releaseDate") or r.get("firstObserved") or "Not supplied"
    return (f'<a class="release-table-row" href="/releases/{r["id"]}" data-release-status="{r["status"]}"><div><strong>{t(r["title"])}</strong><span class="mono">{sub}</span></div>'
            f'<span>{t(r["format"])}</span><span>{when}</span>{badge(r)}<span>↗</span></a>')


def drop_card(r, s, stores):
    listed_at = " / ".join(x["name"] for x in stores) if stores else r["sourceLabel"]
    tags = "".join(f"<span>{f}</span>" for f in s["flavors"][:3])
    return (f'<article class="drop-card"><a class="card-photo" href="/releases/{r["id"]}"><img src="{s["image"]}" alt="{t(s["name"])} flower; cultivar photography, not the specific retail package" width="819" height="1024"><span class="card-code mono">RETAILER LISTED</span><span class="card-arrow">↗</span></a>'
            f'<div class="card-body"><p class="eyebrow">{COLLECTIONS[r["collection"]]}</p><h2>{t(s["name"])}</h2><p>{t(r["format"])}</p><div class="flavor-tags">{tags}</div>'
            f'<dl class="drop-specs"><div><dt>LISTED AT</dt><dd>{t(listed_at)}</dd></div><div><dt>MENU CHECKED</dt><dd>{long_date(r["firstObserved"])}</dd></div></dl>'
            f'<a class="button button-dark" href="{r["source"]}" target="_blank" rel="noopener noreferrer">CHECK RETAILER <span>↗</span></a><a class="text-link" href="{s["path"]}">STRAIN PROFILE ↗</a></div></article>')


HOME_DROP_COUNT = 6
HOME_ASIDE = "New on the Dada menu. S-tier first.<br>The strain stays. The drop moves on."
DROP_NOTICE = ("<strong>Latest drop — new on the Dada menu, {when}. S-tier first.</strong>"
               "<p>Strains newly added to Dada's wholesale menu. Not live inventory: each retailer stocks what it orders, "
               "so confirm availability with your stockist before visiting. Dated retailer listings live in the release history.</p>")


def drop_badge(i):
    return '<span class="card-code mono s-tier">S-TIER · NEW</span>' if i.get("tier") else '<span class="card-code mono">NEW ON THE MENU</span>'


def menu_drop_card(i, s, when):
    col = i.get("collection") or s["collections"][0]
    eyebrow = COLLECTIONS[col] + (f" · {i['tier']}" if i.get("tier") else "")
    tags = "".join(f"<span>{f}</span>" for f in s["flavors"][:3])
    return (f'<article class="drop-card"><a class="card-photo" href="{s["path"]}"><img src="{s["image"]}" alt="{t(s["name"])} flower; Dada\'s original strain photography" width="819" height="1024">{drop_badge(i)}<span class="card-arrow">↗</span></a>'
            f'<div class="card-body"><p class="eyebrow">{t(eyebrow)}</p><h2>{t(i.get("menuName") or s["name"])}</h2><p>{t(" · ".join(i["formats"]))}</p><div class="flavor-tags">{tags}</div>'
            f'<dl class="drop-specs"><div><dt>ON THE MENU</dt><dd>{when}</dd></div><div><dt>GENETICS</dt><dd>{t(s["genetics"])}</dd></div></dl>'
            f'<a class="button button-dark" href="/stockists#verified-directory">FIND IT NEAR YOU <span>↗</span></a><a class="text-link" href="{s["path"]}">STRAIN PROFILE ↗</a></div></article>')


def home_card(card, i):
    card = card.replace('loading="lazy"', 'loading="eager"')
    if i.get("tier"):
        card = re.sub(r'<span class="card-code mono">[^<]*</span>', '<span class="card-code mono s-tier">S-TIER</span>', card, count=1)
    return card


def strain_cards():
    page = (SITE / "strains/index.html").read_text()
    cards = {}
    for m in re.finditer(r'<article class="strain-card".*?</article>', page, re.S):
        name = re.search(r'data-name="([^"]*)"', m.group()).group(1)
        cards[html.unescape(name.replace("&#38;", "&"))] = m.group()
    return cards


def release_page(template, r, s, stores, release_template):
    """Clone the template release page and swap in this record's details."""
    tr = release_template
    ts = {"name": "Blueberry Haze", "slug": "blueberry-haze", "image": "/manus-storage/blueberry-haze_9cdc724f.jpg"}
    page = template
    page = page.replace(tr["id"], r["id"])
    page = page.replace(t(tr["title"]), t(r["title"])).replace(tr["title"], r["title"])
    page = page.replace(t(tr["notes"]), t(r["notes"])).replace(tr["notes"], r["notes"])
    page = page.replace(tr["source"], r["source"])
    page = page.replace(ts["image"], s["image"])
    page = page.replace(f"/{ts['slug']}", s["path"]).replace(f"/og/{ts['slug']}.jpg", f"/og/{s['path'][1:]}.jpg")
    page = page.replace(ts["name"].upper(), s["name"].upper()).replace(ts["name"], s["name"])
    page = page.replace(f'<p class="eyebrow">{COLLECTIONS["daily"]} / RETAILER LISTED</p>', f'<p class="eyebrow">{COLLECTIONS[r["collection"]]} / {LABEL[r["status"]]}</p>')
    page = page.replace("<span>RELEASE RECORD</span><span>DD</span>", f"<span>RELEASE RECORD</span><span>{CODES[r['collection']]}</span>")
    page = page.replace(f"<dd>{tr['format']}</dd>", f"<dd>{t(r['format'])}</dd>").replace(f'<p class="detail-lineage">{tr["format"]}</p>', f'<p class="detail-lineage">{t(r["format"])}</p>')
    page = page.replace(long_date(tr["firstObserved"]), long_date(r["firstObserved"])).replace(tr["firstObserved"], r["firstObserved"])
    stock_html = "".join(
        f'<div class="stockist-source"><p class="mono">RELATED STOCKIST</p><h3>{t(x["name"])}</h3><p>{t(x["address"] or x["region"])}</p>'
        + (f'<a class="text-link" href="{x["menuUrl"]}" target="_blank" rel="noopener noreferrer">CHECK THE RETAILER MENU ↗</a>' if x.get("menuUrl") else "")
        + "</div>" for x in stores)
    page = re.sub(r'<div class="stockist-source">.*?</div>(?=</div></section>)', lambda m: stock_html, page, count=1, flags=re.S)
    return page


def set_status(page, r):
    """Update an existing release page whose status changed."""
    page = re.sub(r'(<p class="eyebrow">[^<]*/ )(RETAILER LISTED|ARCHIVAL|CATALOG RECORD)(</p>)', lambda m: m.group(1) + LABEL[r["status"]] + m.group(3), page, count=1)
    avail = "Retailer-listed snapshot; confirm current stock" if r["status"] == "listed" else "Earlier menu snapshot; no longer on this retailer’s menu"
    page = re.sub(r"(<dt>AVAILABILITY</dt><dd>)[^<]*(</dd>)", lambda m: m.group(1) + avail + m.group(2), page, count=1)
    page = re.sub(r'(<p class="release-note">)[^<]*(</p>)', lambda m: m.group(1) + t(r["notes"]) + m.group(2), page, count=1)
    return page


def main():
    releases = json.loads((DATA / "releases.json").read_text())
    strains = {s["id"]: s for s in json.loads((DATA / "strains.json").read_text())}
    stockists = {s["id"]: s for s in json.loads((DATA / "stockists.json").read_text())}
    listed = [r for r in releases if r["status"] == "listed"]
    latest = max(r["firstObserved"] for r in listed)
    stores_for = lambda r: [stockists[i] for i in r["stockistIds"] if i in stockists]

    # Release pages
    template_path = SITE / "releases" / TEMPLATE_RELEASE / "index.html"
    template = template_path.read_text()
    tmpl_record = next(r for r in releases if r["id"] == TEMPLATE_RELEASE)
    # The template page still shows the record as first published; recover its original fields.
    tmpl_original = dict(tmpl_record, status="listed")
    tmpl_original["notes"] = re.search(r'<p class="release-note">([^<]*)</p>', template).group(1)
    tmpl_original["notes"] = html.unescape(tmpl_original["notes"])
    tmpl_original["source"] = re.search(r'href="(https://strainstarsny\.com/stores/strain-stars/product/[^"]*)"', template).group(1)
    created = []
    for r in releases:
        path = SITE / "releases" / r["id"] / "index.html"
        if path.exists():
            if r["id"].startswith("listing-"):  # catalog pages never change status
                path.write_text(set_status(path.read_text(), r))
        else:
            path.parent.mkdir(parents=True)
            path.write_text(set_status(release_page(template, r, strains[r["strainId"]], stores_for(r), tmpl_original), r))
            created.append(r["id"])

    # Releases index
    idx = SITE / "releases/index.html"
    page = idx.read_text()
    ordered = sorted(releases, key=lambda r: r["status"] != "listed")
    head = '<div class="release-table-head mono"><span>RECORD / COLLECTION</span><span>FORMAT</span><span>DATE</span><span>STATUS</span><span></span></div>'
    page = re.sub(re.escape(head) + r".*?</div></section>", lambda m: head + "".join(index_row(r) for r in ordered) + "</div></section>", page, count=1, flags=re.S)
    idx.write_text(page)

    # Strain pages: release history tables
    for sid, s in strains.items():
        p = SITE / s["path"].strip("/") / "index.html"
        if not p.exists():
            continue
        page = p.read_text()
        rows = [r for r in releases if r["strainId"] == sid]
        if not rows or 'id="release-history"' not in page:
            continue
        start = page.index(head, page.index('id="release-history"')) + len(head)
        end = page.index("</div></section>", start)
        p.write_text(page[:start] + "".join(strain_row(r) for r in rows) + page[end:])

    # Latest drop (homepage + /drops) comes from data/drop.json: the strains marked
    # new on Dada's wholesale menu, S-tier first.
    drop = json.loads((DATA / "drop.json").read_text())
    when = long_date(drop["date"])
    items = [(i, strains[i["strainId"]]) for i in drop["items"]]

    p = SITE / "drops/index.html"
    page = p.read_text()
    page = re.sub(r'<div class="drop-grid">.*?</div> <div class="archive-invitation">',
                  lambda m: '<div class="drop-grid">' + "".join(menu_drop_card(i, s, when) for i, s in items) + '</div> <div class="archive-invitation">', page, count=1, flags=re.S)
    page = re.sub(r'(<div class="notice"><span class="status-dot"></span><div>)<strong>.*?</p>(</div>)',
                  lambda m: m.group(1) + DROP_NOTICE.format(when=when) + m.group(2), page, count=1, flags=re.S)
    p.write_text(page)

    cards = strain_cards()
    stamp = date.fromisoformat(drop["date"]).strftime("%b %-d, %Y").upper()
    for p in (SITE / "index.html", SITE / "home/index.html"):
        page = p.read_text()
        grid = "".join(home_card(cards[s["name"]], i) for i, s in items[:HOME_DROP_COUNT])
        page = re.sub(r'(VIEW THE DROP ARCHIVE <span>↗</span></a></div></div><div class="strain-grid three-col">).*?(</div><div class="section-note mono">)',
                      lambda m: m.group(1) + grid + m.group(2), page, count=1, flags=re.S)
        page = re.sub(r'(01 / LATEST DROP</p>.*?<div class="heading-aside"><p>).*?(</p>)', lambda m: m.group(1) + HOME_ASIDE + m.group(2), page, count=1, flags=re.S)
        page = re.sub(r"LATEST DROP ARCHIVE · RETAILER MENUS CHECKED [A-Z]{3} \d+, \d{4}|LATEST DROP · NEW ON THE DADA MENU [A-Z]{3} \d+, \d{4}", f"LATEST DROP · NEW ON THE DADA MENU {stamp}", page)
        p.write_text(page)

    # Sitemap
    p = SITE / "sitemap.xml"
    sm = p.read_text()
    for rid in [r["id"] for r in releases]:
        loc = f"<url><loc>https://dadaexotics.com/releases/{rid}</loc></url>"
        if loc not in sm:
            sm = sm.replace("</urlset>", loc + "</urlset>")
    p.write_text(sm)
    print(f"{len(listed)} listed (latest check {latest}); created {len(created)} release pages: {created}")


if __name__ == "__main__":
    main()
