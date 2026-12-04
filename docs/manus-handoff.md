# Dada Exotics — Website Handoff

**Prepared for:** Spencer Ahn and the Dada Exotics team  
**Package date:** December 3, 2026 (US Eastern; December 4 UTC)  
**Published website:** https://dadaexotics-gkygpdwa.manus.space  
**Intended production domain:** https://dadaexotics.com  
**Latest published source revision:** `a6d0e825db9f0868a1d8a90c6e9e86a18e36413b`  
**Revision title:** “Proofread every page and fix visible code artifacts”

## Executive summary

We built and published an archive-first replacement for the Dada Exotics Framer website. The site separates permanent strain identities from individual catalog entries, batches and dated retailer observations. It includes the brand homepage, searchable strain archive, current-drop observations, release history, Exotics and Daily collections, a full stockist map and text directory, About, FAQ, and wholesale contact.

Subsequent work incorporated the team’s feedback, consolidated duplicate strain pages, repaired deployment, restored every original stockist listing, and proofread every public page. The current website is published on the Manus address above. **The dadaexotics.com domain cutover has not been performed as part of this work; the last confirmed state was Framer.**

This ZIP is a shareable technical handoff, not just a collection of screenshots. It contains the current source code, a newly built export, all original website image files, content data, migration and research records, proofreading findings and fixes, validation evidence, and hosting notes. Private credentials, development dependencies and internal session files are excluded.

## Current website at a glance

| Item | Current state |
| --- | --- |
| Complete canonical strain profiles | 52 |
| Additional limited profile | Scotty OG: source-limited verification record, not a complete profile |
| Release records | 62: 59 preserved catalog entries and 3 dated retailer-menu observations |
| Original stockist source entries | 153 |
| Distinct stockist locations | 136, combining only exact-coordinate repeats |
| Separately enriched retailer records | 7, with dated menu evidence and stable IDs |
| Public routes | 126, plus the not-found page |
| Original sitemap URLs preserved | All 61, either retained or server-side 301-redirected |
| Original image/storage asset mappings | 62, with local copies included |
| Full-site proofreading | 127 HTML pages independently reviewed; 181 content-field fixes |
| Checkout, accounts and database | Not included; archive and retailer-referral scope |

The public route manifest is authoritative for route counts. The build also contains generated legacy artifacts, so counting every HTML file in `dist/` is not the same as counting public pages.

## What we completed

### 1. Website structure and visual design

Built a responsive, archive-first brand website around the “Grown Rare” identity. The interface uses strong typography, precise alignment, a cream/ink/acid-color palette, source strain photography, collection imagery and restrained industrial/catalog details. It includes mobile layouts, progressive interaction and reduced-motion styling.

The primary navigation is Home, Strains, Current Drops, Collections, Stockists and About. FAQ and wholesale contact were added during the team-feedback round. The site includes adult-only notices and an optional age-preference dialog; it does not implement a mandatory access gate.

### 2. Permanent strains separated from release history

Created a permanent strain library with standardized fields for identity, genetics, classification, flavors, terpenes, descriptions, imagery, collection membership, lab reports and commercial context. Repeating a cultivar in a new collection or release does not create another permanent strain identity.

Release records have their own IDs and reference canonical strain IDs. They preserve collection-specific source copy and photography, catalog numbers, known dates, formats, packaging, retailer relationships, evidence links and status. Missing release dates, batch numbers and packaging values remain unknown rather than invented. A catalog number is not represented as a batch number, and a menu-observation date is not represented as a release date.

### 3. Framer migration and duplicate consolidation

Imported all 59 original strain/collection entries and their source imagery. Preserved all 61 paths in the original sitemap through canonical pages or permanent server-side redirects.

Consolidated the shared Sour Diesel and Hash Burger identities and, following the team notes, folded Cheetah Piss/Cheetah Piss #2, the four Grape Gas entries, and Garlic Cream/Garlic Cream #2 into their respective canonical cultivar pages. Their individual source entries remain in release history.

Examples of permanent redirects include `/home` → `/`, `/locations` → `/stockists`, and `/hashburger` → `/hash-burger`. The complete generated redirect map is in `website/dist/redirects.json`; the source route rules are in `website/src/data/catalog.ts`.

### 4. Team-feedback additions

Added a crawlable FAQ and a wholesale/contact page directing dispensary buyers to **info@dadaexotics.com**. This is a mail-based contact route, not a CRM, checkout or form-processing service.

Added qualified THC/COA information, release-dependent pack-format details—3.5 g flower and 7 g / 14 g / 28 g pouches where offered—and find-it-near-you links on complete strain pages. Potency is tied to attributable source or batch evidence; the site does not invent cultivar-wide ranges or imply every strain is available in every pack size.

Reviewed and repaired the Boofzilla copy. Added a limited Scotty OG verification page using Dada-specific COA evidence, without inventing its missing grow-team facts. Trapzilla remains intentionally unpublished pending confirmation that it is a Dada cultivar/product.

### 5. Full stockist directory and interactive map

Added Google Maps with numbered markers, popups, directions, card-to-map focus, synchronized search and region filters, responsive styling, and a usable text-directory fallback.

The final inclusion policy follows the later instruction to show **all stockists from the original Dada website**, superseding the earlier seven-store-only proposal. The saved November 11, 2026 map export has 153 source entries represented by 136 distinct coordinate locations. Only exact-coordinate duplicates are combined; every original name and source entry ID remains traceable and searchable. The seven enriched retailer IDs and their dated evidence remain intact for release relationships.

The map and directory use the same ordered records and support NYC, Long Island, Hudson Valley and Upstate filtering. Where the source provides no street address or menu URL, the site leaves that information unknown and uses coordinate-based directions. A source-map listing is not presented as a guarantee of current stock.

### 6. Crawlable HTML, SEO and machine-readable information

Implemented Astro static generation so meaningful page content is present in initial HTML, not dependent on JavaScript. Added canonical tags, page titles/descriptions, social metadata, structured data for relevant page types, an open `robots.txt`, a generated `sitemap.xml`, root `llms.txt`, and a route manifest.

The Node production server provides real 404 responses, explicit legacy 301 redirects and trailing-slash normalization. It also exposes `/api/health` and the runtime browser-safe `/api/maps-config` endpoint.

The canonical origin remains explicitly **https://dadaexotics.com**. Publishing at the Manus address does not automatically change it.

### 7. Deployment repair and publication

Investigated the specific `pnpm` EEXIST failure for revision `f3dbac42eaa7bd7c382afc54d1bc00c1cf605667`. Replaced conflicting global installation with pinned, non-global `npx` execution of pnpm 11.25.0 in the build configuration and Dockerfile. The replacement deployment succeeded, and later website revisions were saved and published.

The latest published source revision is the proofreading revision identified at the top of this document. Preview was restored on December 3, 2026 and its homepage and 126-route manifest were checked successfully. Preview and published hosting are separate; no content or publication change was made during that recovery.

### 8. Every-page proofreading and regression checks

Independently reviewed all 126 public routes and the not-found page: 127 HTML pages in total. Applied 181 content-field fixes for spelling, capitalization, grammar, malformed punctuation, broken source fragments and metadata excerpts.

Repaired the shared heading that displayed a literal escaped `<br />` instead of an actual line break. Added a global metadata helper that ends at sentence or word boundaries and caps descriptions at 160 characters. Final recorded published snapshots contained zero visible-code candidates and zero detected garbled-punctuation artifacts. The proofreading correction script was verified as idempotent.

Protected official names, source facts, COA/commercial fields, evidence dates, URLs, release relationships, stockist IDs and all original-map coordinates. The before/after changes, complete independent review and accepted/rejected editorial decisions are included in the package.

## Work history

| Date | Saved revision | Outcome |
| --- | --- | --- |
| October 27, 2026 | `f3dbac4` | Built and migrated the archive, release model and website |
| October 27, 2026 | `6188eaa` | Repaired the targeted pnpm deployment failure |
| November 1, 2026 | `f679669` | Implemented team feedback, consolidation, FAQ and wholesale |
| November 11, 2026 | `809722e` | Added the interactive stockist map |
| November 12, 2026 | `54efb88` | Saved restoration of all original map entries from the November 11 source |
| November 12, 2026 | `a6d0e82` | Completed full-site proofreading and visible-code repair |
| December 3, 2026 | No source revision change | Restored Preview and prepared this shareable handoff |

Full revision IDs, dates and titles are in `history/saved-revisions.txt`. This package contains the latest complete source and the retained historical evidence, not the Git repository’s credential-bearing configuration or every past source checkout.

## ZIP contents

Extract `Dada-Exotics-Website-Handoff-2026-12-03.zip`. Its top-level folder contains:

```text
Dada-Exotics-Website-Handoff-2026-12-03/
├── START-HERE.md
├── Dada-Exotics-Website-Handoff-2026-12-03.md
├── SHA256SUMS.txt
├── website/
│   ├── README.md, TODO.md, plan.md, VALIDATION.md
│   ├── package.json, pnpm-lock.yaml, pnpm-workspace.yaml
│   ├── astro.config.mjs, tsconfig.json, app.config.ts
│   ├── Dockerfile, server.mjs, map-config.mjs
│   ├── src/                 Templates, styling, scripts and content JSON
│   ├── public/              Original images and portable storage-path copies
│   ├── dist/                Freshly built website, including image copies
│   ├── scripts/             Migration, content repair and verification utilities
│   └── research/            Source inventories, KML and editorial audit records
├── deployment/
│   ├── README.md
│   └── managed-hosting-config.json
├── evidence/
│   ├── export-provenance.json
│   ├── package-verification.json
│   ├── export-*.log
│   └── published-proofreading-2026-11-12/
└── history/
    └── saved-revisions.txt
```

**Important historical-documentation note:** Earlier sections of the original TODO, plan, validation and migration notes preserve earlier decisions. References to 57 identities, 131 locations, 132 routes, keeping numbered duplicates separate, or a seven-only stockist directory are superseded by the latest source data and the current totals above. An older unchecked deployment-retry item is historical; it does not mean the latest site is unpublished.

## Run the included build

For a technical recipient, the included build can be served without installing dependencies. Install Node.js 22 or later, open a terminal in `website/`, then run:

```sh
node server.mjs
```

Open **http://localhost:3000**. This serves the included `dist/` build with the production server’s redirects and real 404 handling. Use `PORT=3001 node server.mjs` on macOS/Linux if port 3000 is occupied. On PowerShell, set `$env:PORT = "3001"` before starting Node.

Do not review the site by double-clicking HTML files: it uses root-relative routes and assets. `pnpm preview` can inspect the static output after dependency installation, but `node server.mjs` is the appropriate way to test production redirects and endpoints.

## Develop and rebuild

The project uses Node.js 22+, Astro 5.16.2, TypeScript 5.9.3, @astrojs/check 0.9.6 and pnpm 11.25.0. From `website/`, use the pinned package manager:

```sh
npx --yes --package=pnpm@11.25.0 pnpm install --frozen-lockfile
npx --yes --package=pnpm@11.25.0 pnpm check
npx --yes --package=pnpm@11.25.0 pnpm build
npx --yes --package=pnpm@11.25.0 pnpm verify
node scripts/verify-server.mjs
```

For development, run:

```sh
npx --yes --package=pnpm@11.25.0 pnpm dev
```

The development command listens on port 3000. Stop the production server first if using the same port.

Fresh typecheck, build, content verification and production-server verification results for this export are saved in `evidence/export-*.log`. Package verification also checks that the original tracked source files remain byte-identical, all 62 managed image paths have matching local files, the archive contains no dependency/cache/environment files, and ZIP contents pass integrity checks.

### Image portability adaptation

The original templates and data use `/manus-storage/...` image URLs. The export preserves every original source file unchanged and adds copies of the 62 original images at the matching paths under `website/public/manus-storage/`. Building includes those same paths under `website/dist/manus-storage/`.

This is an **export-only adaptation**: it does not modify the published site or replace its managed-storage references. The included Node server can serve those paths locally. An external host must also serve the included files at those paths rather than reserving or intercepting the prefix. Original `/images/...` copies and the asset mapping remain available as provenance.

### Maps and other external dependencies

The interactive map depends on the Manus Google Maps proxy and authorized runtime settings. `map-config.mjs` reads `MANUS_API_URL` and `MANUS_API_BROWSER_KEY` and returns only a browser-safe SDK URL. **No actual runtime credentials are included.** Do not place a private server key in browser code.

Outside Manus, the map will be unavailable until suitable authorized runtime settings or an equivalent map-provider integration are configured. The stockist text directory, searching, names and directions remain usable without the basemap. Transferring this ZIP does not transfer the managed proxy entitlement or automatically authorize another host.

Google Fonts, retailer menus, directions links, social links and remote lab reports still use external services. This is not a fully offline mirror of third-party websites or COA PDFs; source links are preserved, and fonts may fall back when offline.

### Hosting portability

The included Dockerfile builds and packages the website with its Node server. Use `deployment/README.md` for the recorded build and hosting settings.

A generic static-file host will not automatically reproduce the Node server’s explicit 301 redirects, true 404 responses or `/api/maps-config`. Run the supplied server/container or configure equivalent behavior on the target platform. The managed-hosting configuration is a reference snapshot, not a universal deployment command or automatic provisioning file.

## How to maintain the content

**Strains:** Edit `website/src/data/strains.json`. Preserve stable IDs and canonical paths. Add a permanent identity only for a genuinely new cultivar, not another batch or packaging release. Use verified grow-team/source facts and approved photography.

**Releases:** Edit `website/src/data/releases.json`. Link each record to an existing canonical `strainId` and preserve retailer foreign keys. Only enter batch/release dates, potency and packaging supported by evidence. Keep menu observations explicitly dated and distinguish them from release dates.

**Stockists:** Maintain `website/src/data/stockists.json` together with provenance in `stockist-source.json`. Keep every original-map entry and alias, combining only exact-coordinate repeats unless a later approved policy explicitly changes this. Preserve enriched record IDs referenced by releases. Do not invent missing addresses, menus or live availability.

**Copy and templates:** Shared templates are under `src/layouts`, `src/components` and `src/pages`; typography and styling are under `src/styles`. Keep the safe metadata helper in `src/lib/copy.ts` and rerun the verification commands after changes.

**Historical scripts:** The migration and team-feedback scripts document earlier stages and some require original raw HTML inputs that are not included. Do not run all historical scripts sequentially against the final data: some encode superseded duplicate/stockist policies. The current JSON is the authoritative build source. Use source-restoration and repair utilities selectively after reviewing their inputs and behavior.

## Important source and audit files

| File inside `website/` | What it records |
| --- | --- |
| `README.md` | Architecture, current content policy, development and cutover guidance |
| `plan.md` / `TODO.md` | Design decisions and chronological outcomes, including superseded history |
| `VALIDATION.md` | Recorded acceptance evidence for feedback, map, full stockists and proofreading |
| `research/old-sitemap.xml` / `url-inventory.json` | Original migration URL inventory |
| `research/stockists-original-2026-11-11.kml` | Complete original-map source export |
| `research/archive/stockists-legacy-map-2026-10-27.json` | Earlier 131-entry map snapshot |
| `research/verified-stockists-2026-11-01.json` | Separate seven-retailer enrichment layer |
| `research/proofreading-review-2026-11-12.json` | Complete independent 127-page review |
| `research/proofreading-fixes-2026-11-12.json` | Before/after wording for 181 content-field fixes |
| `research/proofreading-decisions-2026-11-12.md` | Accepted, superseded and rejected editorial suggestions |
| `research/grow-team-intake.md` | Exact missing facts needed for Scotty OG and Trapzilla |
| `src/data/assets.json` | Original-to-managed image mappings |

`evidence/published-proofreading-2026-11-12/` also includes the final published visible-text snapshots, recorded HTTP statuses, metadata and artifact scan. These are historical validation captures, not a newly downloaded December inventory.

## Remaining decisions and dependencies

1. **dadaexotics.com cutover.** Approve the final content, select/connect hosting, review any additional URLs from Framer or Search Console beyond the original sitemap, update DNS through an authorized domain operation, and verify public redirects, canonical tags, robots and sitemap after cutover. None of those domain operations is performed by sharing this ZIP.
2. **Scotty OG completion.** The limited page is addressable but `noindex` and excluded from the sitemap. A Dada-specific COA supports its recorded batch result; full lineage, classification, approved photography, sensory copy, collection designation and supported format facts still require the grow team. Do not turn one batch’s THC result into a universal range.
3. **Trapzilla association.** Confirm it is a Dada cultivar/product before publishing a profile, then obtain the grow-team fact packet. Similar names from other brands are not confirmation.
4. **Availability refresh.** The source map and menu observations have their recorded retrieval dates; no live stock feed is included. Refresh evidence when the team wants newer availability information, retaining the appropriate caveats.
5. **Product/compliance choices.** A mandatory age gate, online ordering, checkout, accounts, CRM/forms or live-inventory integration would be separate scope and implementation decisions.

## Exclusions and sharing notes

The ZIP intentionally excludes `.git` configuration, `node_modules`, `.astro`, private `.env` files, runtime API keys/tokens, browser logins, temporary development logs and internal assistant/tool transcripts. It includes human-readable saved-version history instead of a credential-bearing development workspace. Original raw Framer HTML crawl inputs are not included; retained migration inventories, current content and research/audit files are.

The package preserves website images and public-source records for this project handoff. Their inclusion is not a new license or permission to redistribute third-party material outside the team’s authorized use. Managed hosting, domain ownership and API access do not transfer automatically with a file archive.

**Start with `START-HERE.md` inside the ZIP, then use this document for the full project history and technical handoff.**
