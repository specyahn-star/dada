# Dada Exotics — Grown Rare

Astro static-generated website. Every page is meaningful HTML without JavaScript. Small browser scripts progressively enhance search, filters, sorting and navigation. No checkout, database or login is included in the approved archive-first scope.
Production uses a lightweight, dependency-free Node HTTP server to serve generated HTML and return true 404 statuses. This avoids the hosting gateway's homepage fallback for unknown paths. `Dockerfile` builds the static archive and packages the server; the server capability is enabled, without a database.

## Content model

`src/data/strains.json` holds 52 complete, permanent cultivar identities from 59 original collection entries. Sour Diesel, Hash Burger, Cheetah Piss, Grape Gas and Garlic Cream use one identity per cultivar; their duplicate old paths are server-side 301 redirects and their individual catalog records remain in release history. Every complete profile includes a carefully qualified THC field, release-dependent Dada format information and a verified-retailer referral. THC must never be changed to a cultivar-wide claim unless multiple attributable COAs support that interpretation.

Scotty OG is a source-limited verification record, not a complete cultivar profile: it has a Dada-specific batch COA but awaits grow-team lineage, classification, approved photography and sensory copy. It is addressable and `noindex`, but excluded from the sitemap. Trapzilla has no confirmed Dada product association and must not receive a public profile until the grow team first confirms that association. `research/grow-team-intake.md` lists the exact fact packet required to graduate either incomplete record.

`src/data/releases.json` holds independent records linked by `strainId`: 59 preserved catalog records and 3 dated retailer-menu observations. Catalog numbers are not batch numbers. Null dates, batch IDs and packaging values must remain null until supplied. A future release can reuse an existing strain ID. Historical collection records retain their original descriptive copy and photography, even when the canonical strain identity is shared with another collection.

`src/data/stockists.json` contains the full original Dada website map: 153 source entries at 136 exact distinct locations, retrieved November 11, 2026. This follows the user's request for all original stockists and supersedes the earlier seven-menu-only inclusion policy. Only exact-coordinate repeats are combined; all original names and source entry IDs remain searchable and traceable. The seven enriched menu-evidence records retain their stable IDs and evidence dates for release relationships. Other original-map listings are not claimed to have verified current Dada inventory. Missing street addresses and menu URLs remain null; directions use the source coordinates.

The stockist page includes a Google Maps browser map using the platform proxy. All original locations appear by default, with NYC, Long Island, Hudson Valley and Upstate filtering shared between cards and markers. `src/data/stockist-source.json` records every exported source entry; `scripts/restore-original-stockists.py` rebuilds the full directory from its saved KML and separate enriched records. Names, supplied addresses, source coordinates and directions remain initial HTML. `StockistMap.astro`, `src/scripts/stockist-directory.ts` and `stockist-map.css` own the interactive enhancement. `/api/maps-config` serves only a browser-safe SDK URL from runtime settings (`map-config.mjs`); never expose `MANUS_API_KEY` or commit credentials. Astro middleware serves the same endpoint in development, and the Node server serves it in production. Map failures leave the text directory usable.

Fields for new release records: stable record `id`, canonical `strainId`, `title`, `collection`, `catalogNumber`, `batchNumber`, `releaseDate` (ISO date or null), `firstObserved` (ISO date for a menu observation or null), `format`, `packaging`, `status` (`catalog`, `listed`, or `archival`), `stockistIds`, source URL and label, lab-report links, notes. Release status is separate from strain identity.

## Project structure

- `src/pages`: homepage, archive, canonical strain profiles, separate releases, collections, full original stockists, FAQ, wholesale contact and About. Static endpoints generate route manifest, sitemap, llms.txt and redirects.json.
- `src/layouts/Layout.astro`: initial HTML metadata, organization schema, navigation, footer, optional age-preference dialog.
- `src/components`: shared strain cards and progressively enhanced archive filters.
- `src/styles`: editorial typography, cream/black/acid palette and focused source-verification, FAQ and wholesale components.
- `scripts`: source migration, release generation, original-map restoration, enriched stockist remapping and static/production validation.
- `research`: source inventory, public KML, migration notes and asset receipts. Raw Framer HTML is local-only and excluded from version control.

## Development

Use Node 22+ and the pinned pnpm version from package.json. `pnpm install`, `pnpm dev` (port 3000), `pnpm check`, `pnpm build`, `pnpm verify`. Build output is `dist/`. Pages, sitemap and route manifest regenerate from content at build time.
Run `node scripts/verify-server.mjs` after a build to check the production server's static HTML, correct 404s, every legacy 301, slash normalization and SEO endpoints. Original photographs use durable project storage URLs recorded in `src/data/assets.json`; local image copies retain source provenance.

Copy is proofread in the displayed strain and source-release fields; original before/after wording is retained in `research/proofreading-fixes-2026-11-12.json`. `scripts/proofread-content.py` applies conservative, idempotent encoding, spelling and grammar corrections after a source re-import; it does not change IDs, commercial facts, evidence dates or retailer coordinates. `src/lib/copy.ts` creates sentence- or word-boundary metadata excerpts. `scripts/proofread-snapshot.py` captures visible text from all public pages plus the not-found page, excluding script/style contents. The normal verifier rejects literal escaped HTML, template syntax and known punctuation-encoding artifacts in page copy.

## Framer cutover

The existing live dadaexotics.com site is unchanged. Before connecting the domain, confirm content and the dated listings, point the domain to the selected hosting, and verify public canonical/robots/sitemap responses. All 61 old sitemap URLs are preserved: canonical pages return HTML and legacy identity paths return server-side 301s, never JavaScript redirects. `/home` redirects to `/`; `/locations` to `/stockists`; `/hashburger` to `/hash-burger`; and all identified duplicate cultivar paths redirect to their one canonical identity. New drop/release URLs are additive. Preserve meaningful old content anchors where possible and review additional URLs from Search Console or Framer beyond the published sitemap before final cutover.

The canonical origin is explicitly dadaexotics.com, the domain supplied by the user. Publication to a different permanent domain needs a matching canonical-origin update. An optional age dialog is available from the footer; adult-only notices are shown across the site, while the archive remains crawlable. A mandatory age-gate policy would require a separate product/compliance decision.
