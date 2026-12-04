# Deployment reference

The accompanying JSON records the existing managed website configuration (stored revision 7). It is a reference snapshot, not a generic provisioning file. Explicit automatic publication is disabled; file sharing does not authorize a publication or domain change.

The published website is https://dadaexotics-gkygpdwa.manus.space. Its source revision is a6d0e825db9f0868a1d8a90c6e9e86a18e36413b. The canonical origin is https://dadaexotics.com, and cutover from Framer remains unperformed in this project.

## Local production behavior

The dependency-free Node server serves `website/dist`, follows `PORT` (default 3000), implements the explicit legacy 301 map and trailing-slash redirects, returns genuine 404 responses, and exposes `/api/health` and `/api/maps-config`.

Run from `website/`:

```sh
node server.mjs
```

The prebuilt export includes original image copies at the `/manus-storage/...` paths used by its templates. An external host must serve those included files at their existing paths; do not intercept that prefix unless providing equivalent storage.

## Docker

The supplied Dockerfile uses the pinned, non-global pnpm build and packages `dist`, `server.mjs` and `map-config.mjs` into the production image. From `website/`, an optional Docker workflow is:

```sh
docker build -t dada-exotics-handoff .
docker run --rm -p 3000:3000 dada-exotics-handoff
```

These commands are handoff instructions; Docker was not installed or exercised to prepare the ZIP. The Node build and production-server checks were exercised and their logs are in `evidence/`.

## Maps

No private or public runtime key values are shipped. The existing map configuration reads authorized `MANUS_API_URL` and `MANUS_API_BROWSER_KEY` environment values at runtime. Missing values produce an unavailable basemap, with the source text directory still usable. A different hosting provider needs appropriate authorized runtime access or a map-provider adaptation. Never expose a private server key in browser output.

Google Fonts, retailer websites, directions, social links and COA links are external resources. They are not mirrored by this ZIP.

## Before a public cutover

Approve content and source qualifications, refresh dated availability evidence if required, obtain the pending grow-team facts, review additional historic URLs from Search Console/Framer, connect the domain, and verify public status codes/redirects/canonicals/robots/sitemap. Preserve the current original stockist coverage and stable IDs unless the owner explicitly changes that policy.

A pure static host needs equivalent redirect, not-found and map-endpoint configuration; copying `dist/` alone does not recreate every production behavior. If adopting a different permanent domain, update the explicit canonical origin consistently across the source and rebuild.
