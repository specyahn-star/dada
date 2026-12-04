# Team feedback update — Dada Exotics

## Scope and decisions

This update keeps Dada as an archive-first brand and retailer-referral website, not a store. It will make the permanent identity model stricter: each cultivar receives one canonical profile, while old Framer paths and individual catalog moments are retained as 301 redirects and linked release history.

The original 59 strain URLs are not a count of 59 distinct permanent identities. The first migration had already intentionally merged Sour Diesel and Hash Burger across collections, yielding 57 profiles. This update will fold the team-identified duplicate groups—Cheetah Piss (two source paths), Grape Gas (four), and Garlic Cream (two)—to 52 historical canonical identities. Scotty OG has a Dada-specific COA and will receive a verification-only batch profile that clearly limits claims to that source. Trapzilla has no attributable Dada product or grow evidence, so it will not receive a public Dada profile until the team confirms brand association; a fact request records the exact unblocker.

The 131-point historic map will be replaced by a conservative, source-linked verified directory. A listing means public retailer evidence was found on the stated date; it never promises live inventory. Legacy map records will be retained outside the public directory as migration evidence, not presented to customers.

## Product behavior

Every complete strain page will add a commercial-detail block: a documented THC range where supported by Dada source material or a current test result, explicitly batch-specific otherwise; standard pack formats (3.5 g flower and 7 g / 14 g / 28 g pouches, where offered); and a strain-specific route to the verified retailer directory. FAQ and wholesale pages will be crawlable HTML and use FAQ/Organization schema. Wholesale contact will use the public `info@dadaexotics.com` address, not an invented CRM or form handler.

The implementation will add a `redirects.json` map, make the Node server return 301s before static-route lookup, remove redirect paths from the canonical route manifest and sitemap, and test all historical paths and new redirects. Structured data will make canonical names, alias names, genetic tags, flavor tags, lab/THC provenance and commercial pack notes visible in initial HTML. It will not invent THC, grow or retail facts.

## Project structure

- `src/data/strains.json`: canonical strain identities, legacy variants, commercial details and verification status.
- `src/data/stockists.json`: public verified retailer directory; `research/stockists-legacy-map.json` keeps the prior map snapshot privately.
- `src/data/catalog.ts`: type definitions, canonical routes, redirect mappings and structured helpers.
- `src/pages/[slug].astro`: canonical/pending strain profile template and Product schema.
- `src/pages/faq.astro`, `src/pages/wholesale.astro`: new static buyer-facing pages.
- `src/pages/stockists.astro`: verified source-linked directory with a strain-aware referral prompt.
- `src/pages/redirects.json.ts`, `server.mjs`: generated 301 map and production behavior.
- `scripts/verify.mjs`, `scripts/verify-server.mjs`: static output, source relationship, schema and redirect coverage.

## Stockist map — November 11, 2026

Add an interactive Google map through the supplied platform Maps proxy above the verified directory. Only the same seven verified retailers appear, using their existing location coordinates from Dada’s original map; no unverified historic retailer is reinstated. Search and region filters update both markers and cards. Numbered markers open an address/menu/directions popup; cards can focus their marker. Keep all retailer information in initial HTML, with a plain-text fallback if JavaScript or the map service is unavailable. Browser SDK settings are served by a runtime-only endpoint that exposes only the documented browser-safe key, never the server key; the static build embeds neither credential. Add dedicated map component, client controller and styles while retaining existing page routes and SEO.

## Full original stockist directory — November 11, 2026

The user now explicitly requests all stockists on the original Dada website, superseding the earlier seven-menu-only directory restriction. Import the current KML from the exact Google My Maps embed on dadaexotics.com/locations. The current source has 153 entries at 136 exact distinct coordinates. Combine only entries with identical coordinates; retain every original name and source-entry ID as searchable aliases and provenance. Preserve the seven enriched retailer records and their stable IDs for existing release relationships, but do not label other original-map entries as menu-verified. Show all 136 locations by default in both map and HTML cards, with NYC, Long Island, Hudson Valley and Upstate region filters. Where the source omits a street address or menu URL, display that limitation and provide coordinate-based directions/place links instead of inventing addresses or stock claims. Update homepage, FAQ, schema and llms.txt to describe the full original directory accurately. Keep the existing Google Maps runtime/key boundary unchanged.

## Full-site proofreading — November 12, 2026

Review all 126 public routes plus the not-found page. Capture visible copy from the published HTML, excluding script/style contents so legitimate machine-readable code is not mistaken for displayed text. Review each page independently for typos, grammar, broken/truncated sentences and escaped markup or template syntax displayed to visitors. Correct shared rendering defects at the template source and correct copy at its owning content field, without changing branded strain/retailer names, lineage, THC values, evidence dates, stockist coverage, original URLs or availability boundaries. Keep the current design, full original stockist map and canonical archive structure. Rebuild and scan every generated page to prove escaped markup/code artifacts are gone, then publish the saved correction through the managed confirmation flow.
