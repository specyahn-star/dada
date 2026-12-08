# Dada Exotics — website

The Dada Exotics website (“Grown Rare”), moved from Manus to GitHub Pages. This is the same site as https://dadaexotics-gkygpdwa.manus.space: 52 strain profiles, release history, Exotics and Daily collections, the full stockist map and directory (135 locations), About, FAQ and wholesale.

## How it's hosted

```
site/                   The finished website (static HTML, CSS, JS, images). This is what goes live.
scripts/build-pages.mjs Prepares site/ for GitHub Pages (no dependencies, Node 22).
.github/workflows/      Deploys automatically on every push to main.
source/                 The original Astro project, for editing content and rebuilding site/.
docs/                   The Manus handoff notes and revision history.
```

On every push to `main`, GitHub Actions runs `node scripts/build-pages.mjs`, which:

- turns the 9 legacy URLs (`/home`, `/locations`, `/hashburger`, `/grape-gas-2` …) into instant redirect pages (GitHub Pages can't send server 301s);
- adds `.nojekyll` so the `_astro/` folder is served;
- **while there's no custom domain**, serves the site from `/dada/` (the `specyahn-star.github.io/dada/` draft URL), and marks every page `noindex` with a `Disallow: /` robots.txt so the draft never competes with dadaexotics.com in search;
- **once a `CNAME` file exists**, serves from `/` with the production robots.txt, sitemap and indexing turned back on, and adds any analytics / Search Console tags from `site.config.json`;
- writes `_redirects` (true 301s for Cloudflare Pages / Netlify, ignored by GitHub Pages).

**Launch:** see [`docs/LAUNCH.md`](docs/LAUNCH.md) for the pre-launch checklist, DNS steps and the Search Console / analytics baseline plan.

### First-time setup

1. Repo **Settings → Pages → Build and deployment → Source: GitHub Actions**.
2. Push to `main` (or run the workflow from the **Actions** tab). The draft appears at `https://specyahn-star.github.io/dada/`.

### Connecting dadaexotics.com (when the draft is approved)

1. Add a file named `CNAME` at the repo root containing only `dadaexotics.com` and push. That one file switches the build to production mode.
2. Settings → Pages → Custom domain: `dadaexotics.com`, then tick **Enforce HTTPS** once the certificate is issued.
3. At the domain registrar, remove the Framer records and add:
   - `A` records for `@` → `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   - `CNAME` record for `www` → `specyahn-star.github.io`
4. After DNS propagates, check `/`, `/stockists`, a strain page, `/locations` (should land on `/stockists`), `/sitemap.xml` and `/robots.txt`.

## Changes from the Manus version

- **Stockist map:** Manus used a Google Maps proxy that only works on Manus hosting. The map now uses Leaflet with OpenStreetMap tiles. It needs no API key and keeps the same numbered pins, popups, search, region filters and “Show on map” buttons. Tiles are toned to the site's cream palette. The text directory still works if the map can't load.
- **Redirects** are HTML redirects instead of server 301s (see above). Search engines treat instant meta-refresh redirects as permanent.
- **URLs** may show a trailing slash (`/about/`), which is GitHub Pages' behaviour. Canonical tags still point to the no-slash `https://dadaexotics.com/...` URLs.
- `/api/health` and `/api/maps-config` no longer exist (no server).

## Editing content

Quick text fixes can be made directly in `site/**/index.html`. For structural or data changes (strains, releases, stockists), edit `source/src/data/*.json` and rebuild:

```sh
cd source
npx --yes --package=pnpm@11.25.0 pnpm install --frozen-lockfile
npx --yes --package=pnpm@11.25.0 pnpm build
rm -rf ../site && cp -r dist ../site
```

Then commit and push. If you can't run the Astro build, these scripts update `site/` directly from the source data:

- `python3 scripts/tools/render_stockists.py` re-renders the stockist map, directory, counts and `llms.txt` from `source/src/data/stockists.json`.
- `python3 scripts/tools/og_cards.py` then `python3 scripts/tools/seo_meta.py` regenerate the 1200×630 social cards and per-page meta descriptions.

### Monthly drop refresh

"Latest drop" on the homepage and `/drops` is a dated snapshot of retailer menus. Refresh it monthly: check the stockists' Dada menus, update `status` ("listed" for what is on menus now) and `firstObserved` in `source/src/data/releases.json`, and update the date in the homepage note ("RETAILER MENUS CHECKED …") and the `/drops` notice. If a month is skipped, the date tells visitors how old the snapshot is.

See `docs/manus-handoff.md` for the content rules (stable IDs, no invented dates or potency, etc.).

## Preview locally

```sh
node scripts/build-pages.mjs --base ""
npx serve _site
```
