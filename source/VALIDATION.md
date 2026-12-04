# Validation — Team feedback update

**Validated:** 2026-11-01T15:25:38Z

The following commands were run from the project root against the current working tree:

```sh
pnpm check
pnpm build
pnpm verify
node scripts/verify-server.mjs
```

All commands passed. `astro check` reported **0 errors, 0 warnings and 0 hints**. The static build completed successfully with 129 generated artifacts. The project verifier confirmed 126 public HTML routes, all 61 historic sitemap URLs, 52 complete canonical strain identities, one source-limited Scotty OG verification record, 62 linked release records, seven verified text stockists, initial structured data and the generated redirect map.

The production-server verifier confirmed static initial HTML, all legacy 301 redirects (including `/hashburger` to `/hash-burger` and the folded duplicate cultivar paths), canonical trailing-slash redirects, genuine 404 responses, SEO documents and the health endpoint.

The running Preview was also queried successfully for `/`, `/strains`, `/scotty-og`, `/stockists`, `/faq` and `/wholesale`. Its route manifest contained FAQ and wholesale but did not expose `/hashburger` as a canonical page. The Garlic Cream profile rendered pack-size information; Scotty OG rendered its 32.026% total-THC batch result.

A separate read-only implementation review found no functional blockers. It requested only this durable validation record and a saved version, both addressed by this release process.

## Stockist map — November 11, 2026

The interactive map uses only the same seven verified retailer records and source-backed coordinates. The actual platform Google Maps browser SDK was exercised in managed Preview: all seven numbered markers loaded with basemap imagery; Long Island filtering showed two pins and two cards; a Nuna search showed one pin and one card; a nonmatching search showed the empty message and disabled map-fit control. Hidden cards were confirmed not to occupy layout space. The Strain Stars card opened its map popup with the correct Farmingdale address, Dada menu URL, directions URL and store-details anchor. The page had no horizontal overflow at the tested desktop viewport.

Astro diagnostics reported zero errors, warnings and hints; the static build, map/data/card assertions, historic-route verifier and production-server checks passed. `/api/maps-config` returns only the public SDK URL with the documented browser key and `Cache-Control: no-store`; the private server key was confirmed absent. No credentials are committed or embedded during static generation. Availability verification dates are unchanged.

## Full original stockists — November 11, 2026

Retrieved the current Google My Maps KML embedded on `https://dadaexotics.com/locations`. Its 153 source entries are represented by 136 exact-coordinate locations. The verifier checks each source entry ID, original name and coordinate against its displayed record; none is omitted. Exact-location duplicate pins are combined and all original names remain searchable. The seven previously enriched retailer IDs remain available for release relationships.

`pnpm check` reported zero errors, warnings and hints. Static generation, full-source/map/card assertions, all 61 historic URLs and production-server checks passed. The real Preview map rendered 136 pins and 136 cards. Upstate filtering returned the expected 17 matching pins/cards. Searching the original alias “Flynnstoned Cannabis Rochester State St” returned its one consolidated location. Air City Cannabis, which has no supplied street address or Dada menu, opened a popup using its source coordinate directions without an invented menu link. Homepage, FAQ, metadata and llms.txt describe the original map list rather than verified live inventory.

## Full-site proofreading — November 12, 2026

Independently reviewed all 126 public routes and the not-found page (127 HTML pages), including main copy, titles/descriptions, labels and shared navigation/footer copy. All reviews completed without failures. Consolidated duplicate findings and applied 181 content-field fixes, including known malformed punctuation encodings, misspelled terms, capitalization, missing verbs and source-record fragments. No speculative placeholder completion was applied. Before/after wording and review decisions remain in the research files.

Fixed the shared strain heading’s literal `<br />` display using actual Astro markup, and verified its rendered line break in Preview. The global metadata helper ends excerpts at a complete sentence or word boundary instead of cutting words in half. All 127 final page descriptions are at most 160 characters.

Diagnostics: zero errors, warnings and hints. All 127 rebuilt page snapshots have zero visible-code candidates and zero detected punctuation-encoding artifacts. Complete profile and source-record paragraphs end with punctuation. The proofreading script is idempotent (a second run applied zero changes). All 126 public route outputs, all 61 historic URLs/redirects, linked releases, schema and production-server tests pass. All 153 original stockist entries across 136 distinct locations, official store names, coordinates, release facts/dates/relationships, commercial/COA fields and URLs are unchanged.
