# Launch checklist: dadaexotics.com

This is how each item from the team's pre-launch notes is handled. Items marked **(team)** need an account login or a decision from the team.

## Current status (Dec 28, 2026)

**Live on https://dadaexotics.com** since Dec 28, 2026. The `CNAME` file at the repo root switches the build to production: canonicals, sitemap, social cards and structured data all point at dadaexotics.com, and the old github.io link forwards there.

- DNS (Hostinger): four `A` records for `@` → 185.199.108–111.153, `www` CNAME → specyahn-star.github.io, TTL 300. MX `SMTP.GOOGLE.COM` untouched. Framer records removed (rollback: `ALIAS @ → sites.framer.app`, `A @ → 31.43.160.6` and `31.43.161.6`).
- GitHub Pages: custom domain dadaexotics.com, DNS check passed, HTTPS enforced.
- Search Console: URL-prefix property `https://dadaexotics.com/` owned by spencer@dadaexotics.com, verified with `site/googled25a591f4664616d.html` (keep that file); sitemap submitted, 148 pages discovered. The older github.io property can stay or be removed.
- GA4 G-42E6VYYJLP: web stream URL set to https://dadaexotics.com.
- Audit (Dec 28): every page crawled with no broken internal links, anchors or JSON-LD; all 72 COA files open logged-out; no script errors; every page fits 320–390px phones.

## Adding new strains

Dec 15, 2026: 17 profiles added from the 12/15 menu (Trap Zilla, Motorbreath, Kalimotxo, Scotty OG, Sour Starburst, Durban Poison, Blue Zushi, Deep Fried Oreoz, Blue Dream, Tangie Haze, Sweets, GMO x ICC, plus G13 Hashplant x Garlic Cookies, Bleu Suede Cookies, GDP x G41, Sour Runtz and Pink Certz). Records carry `addedOn`; the archive sorts newest first (`archiveOrder` in `source/src/data/catalog.ts`), so new strains always lead /strains, the collections and the homepage "Latest archive entries".

To add the next batch:
1. Put bud-on-white photos in a folder and describe each strain in a copy of `scripts/tools/new_strains_2026_12.py` (copy, terpenes and THC from the batch COA, formats from the menu).
2. `python3 scripts/tools/add_strains.py --check` (renderer must match the built pages), then without `--check`.
3. Cutouts: `python3 -I scripts/tools/cutout.py <imgs.json> site site/assets/cutouts <slugs>`; then `og_cards.py`, `git checkout site/og` (keeps existing cards), and `seo_meta.py`.

Genetics: Dada's own name where it is the cross (G13 Hashplant x Garlic Cookies, GDP x G41, GMO x ICC); otherwise the cross published online with the grow-team note, or the strain name alone with no note. Tangie Haze and Sweets have no batch COA yet: terpene row blank, THC from the menu. On the menu sheet the newest rows are at the bottom of each section, so new strains are ordered S-tier first, then each section bottom-up.

## Latest drop

The homepage "Latest drop" grid (first 6) and /drops come from `source/src/data/drop.json`: the strains marked (new) on the wholesale menu, S-tier first, then each menu section bottom-up. Edit that file, then run `python3 scripts/tools/render_drops.py`. Dated retailer listings stay in `releases.json` and the /releases history.

## Before DNS moves

| # | Note | Status |
|---|------|--------|
| 1 | Turn on indexing | Automatic. Draft builds (the `/dada/` preview) write `Disallow: /` and add `noindex` to every page. When a `CNAME` file is added, the build switches to production: `robots.txt` allows crawling and points to `https://dadaexotics.com/sitemap.xml` (125 URLs), and the noindex tags are dropped. |
| 2 | Server-render the strain list | Already done. `/strains` ships all 53 strain cards and links in the HTML on first load. The gallery view is an optional layer that JavaScript adds on top. |
| 3 | Remove Black Market Cannabis | Done. The state licence register lists it as non-operational. It has been removed from the map, the directory, the JSON-LD and `llms.txt` (now 135 locations). |
| 4 | Stockist street addresses | All 135 filled in from NY OCM licence records and retailer listings, each matched to its map pin (last five added Dec 15, 2026). |
| 4a | Possibly closed stores | **(team)** The OCM register also marks these as non-operational, but they are still listed: Kaya Bliss (8412 3rd Ave, Brooklyn), Culture House (958 Avenue of the Americas) and GAZ Station (752 Targee St, Staten Island). Confirm, then delete them from `source/src/data/stockists.json` and run `python3 scripts/tools/render_stockists.py`. |
| 5 | 301 redirects from Framer | The Framer sitemap's 61 URLs all resolve on the new site. 52 keep the same path; 9 renamed paths redirect (`site/redirects.json`). The build also writes `_redirects` with true 301s for Cloudflare Pages or Netlify. GitHub Pages can't send 301s, so it uses instant HTML redirects with a canonical tag, which Google treats as a permanent move. **(team)** Send us any URL printed on a QR code that isn't one of the 61 so we can add it. If you want true 301s, put Cloudflare (free plan) in front of GitHub Pages, or host on Cloudflare Pages, which reads `_redirects` directly. |
| 6 | 21+ age gate | Done. Every page opens the gate until the visitor confirms. It can't be closed with Escape or a click outside. Confirmation is remembered for 30 days. Content stays in the HTML for search engines. |
| 7 | "In the Rotation" freshness | Refreshed Dec 15, 2026 from the Elevate (Mount Vernon) and Strain Stars (Farmingdale) menus; refresh monthly with `scripts/tools/render_drops.py`. Relabelled "Latest drop", with the dated note "Latest drop archive · retailer menus checked Oct 27, 2026 · refreshed monthly". The nav and `/drops` now say "Latest drops". **(team)** Refresh `releases.json` monthly (see the README). |
| 8 | Structured data and social cards | Every page now has a 1200×630 Open Graph and Twitter card: one per strain (52), plus a brand default and a stockist card (`site/og/`). Strain and release pages have their own meta descriptions. The Organization schema now includes email, contact point, area served, description and slogan. |
| 9 | Analytics and Search Console | Live. GA4 property "dadaexotics website" (G-42E6VYYJLP) in the "Dada Exotics" Analytics account, and a Search Console URL-prefix property, both owned by spencer@dadaexotics.com. Sitemap submitted Dec 15, 2026. |
| 10 | COA links logged out | All 59 lab-report links (58 Google Drive + 1 PDF) open without signing in (checked Dec 8, 2026). |

## Launch day

1. Add a `CNAME` file containing `dadaexotics.com` at the repo root and push. The build switches to production automatically.
2. In GitHub → Settings → Pages, set the custom domain and tick **Enforce HTTPS**.
3. At the DNS provider: four `A` records for `@` → `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`; and a `CNAME` for `www` → `specyahn-star.github.io`. Then remove the Framer records.
4. Google Search Console: add a Domain property and verify it. Submit `https://dadaexotics.com/sitemap.xml`. Use URL Inspection on `/`, `/strains` and `/stockists`.
5. Check that `/locations`, `/home` and `/grape-gas-5` land on their new pages, and that the age gate shows in a private window.

## Baseline and the first 30 days

- Before switching, export Framer's last 90 days (visitors, top pages, referrers) and the Search Console Performance report (queries, pages, clicks, impressions, CTR, average position). Save both as the baseline.
- At weeks 1, 2 and 4, compare clicks and impressions for the top 20 pages and queries. Check Coverage for 404s and redirect errors, and check that strain pages are indexed.
- Watch GA4/Plausible for `/stockists` searches and outbound clicks to retailer menus.
