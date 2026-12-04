import fs from "node:fs";
import path from "node:path";
import assert from "node:assert/strict";

const dist = path.resolve("dist");
const strains = JSON.parse(fs.readFileSync("src/data/strains.json", "utf8"));
const releases = JSON.parse(fs.readFileSync("src/data/releases.json", "utf8"));
const stockists = JSON.parse(
  fs.readFileSync("src/data/stockists.json", "utf8"),
);
const inventory = JSON.parse(
  fs.readFileSync("research/url-inventory.json", "utf8"),
);
const manifest = JSON.parse(
  fs.readFileSync(path.join(dist, "manus-routes.json"), "utf8"),
);
const redirects = JSON.parse(
  fs.readFileSync(path.join(dist, "redirects.json"), "utf8"),
);
const output = (route) =>
  route === "/"
    ? path.join(dist, "index.html")
    : path.join(dist, route.slice(1), "index.html");
const routeSet = new Set(manifest.routes.map((route) => route.path));
const complete = strains.filter(
  (strain) => strain.profileStatus === "complete",
);
const verification = strains.filter(
  (strain) => strain.profileStatus === "verification",
);

for (const route of manifest.routes) {
  const file = output(route.path);
  assert(fs.existsSync(file), `Missing generated page: ${route.path}`);
  const html = fs.readFileSync(file, "utf8");
  assert(html.includes("<h1"), `Missing initial H1: ${route.path}`);
  assert(
    html.includes('name="description"'),
    `Missing initial description: ${route.path}`,
  );
  assert(html.includes('rel="canonical"'), `Missing canonical: ${route.path}`);
  assert(
    html.includes("application/ld+json"),
    `Missing structured data: ${route.path}`,
  );
  const body = html.split("<main")[1]?.split("</main>")[0] || "";
  assert(
    body.replace(/<[^>]+>/g, "").trim().length > 100,
    `Empty public body: ${route.path}`,
  );
  const visibleMarkup = body
    .replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, "")
    .replace(/<style\b[^>]*>[\s\S]*?<\/style>/gi, "");
  assert(
    !/&lt;\/?(?:br|p|div|span|h[1-6])(?:\s|\/?&gt;)/i.test(visibleMarkup),
    `Escaped HTML shown as page copy: ${route.path}`,
  );
  assert(
    !/\b(?:Astro\.props|set:html|class:list|document\.querySelector)\b|\{(?:s|strain|release|store)\.[a-zA-Z]+/.test(
      visibleMarkup.replace(/<[^>]+>/g, ""),
    ),
    `Template or JavaScript syntax shown as page copy: ${route.path}`,
  );
  assert(
    !/â[\u0080-\u009f€]|Ã[\u0080-\u00bf]/.test(
      visibleMarkup.replace(/<[^>]+>/g, ""),
    ),
    `Corrupted punctuation shown as page copy: ${route.path}`,
  );
  const links = [...html.matchAll(/href="(\/[^"?#]*)/g)].map(
    (match) => match[1],
  );
  for (const link of links) {
    if (
      link.startsWith("/images/") ||
      link.startsWith("/manus-storage/") ||
      link.startsWith("/_astro/") ||
      /\.[a-z0-9]+$/.test(link)
    )
      continue;
    assert(
      routeSet.has(link) || redirects[link],
      `Broken internal link ${link} on ${route.path}`,
    );
  }
}
for (const url of inventory) {
  const legacyPath = new URL(url).pathname;
  assert(
    routeSet.has(legacyPath) || redirects[legacyPath],
    `Legacy URL not preserved: ${legacyPath}`,
  );
}
assert.equal(
  complete.length,
  52,
  "Expected 52 complete canonical historical identities",
);
assert.equal(
  verification.length,
  1,
  "Expected one source-limited verification record",
);
assert.equal(
  verification[0].id,
  "scotty-og",
  "Only Scotty OG has attributable partial evidence",
);
assert.equal(
  new Set(complete.map((strain) => strain.id)).size,
  complete.length,
  "Duplicate canonical strain IDs",
);
assert.equal(
  complete.reduce(
    (sum, strain) => sum + 1 + (strain.legacyVariants || []).length,
    0,
  ),
  59,
  "Historic source count changed",
);
for (const strain of complete) {
  for (const key of ["description", "genetics", "type", "commercial"])
    assert(strain[key], `${strain.id} missing ${key}`);
  assert(
    strain.terpenes.length,
    `${strain.id} missing original terpene profile`,
  );
  const html = fs.readFileSync(output(strain.path), "utf8");
  assert(
    html.includes("THC / TESTED BATCH"),
    `${strain.id} missing commercial THC detail`,
  );
  assert(html.includes("PACK SIZES"), `${strain.id} missing pack details`);
  assert(
    html.includes("FIND IT NEAR YOU"),
    `${strain.id} missing retailer referral`,
  );
}
for (const release of releases) {
  assert(
    strains.some((strain) => strain.id === release.strainId),
    `Orphan release: ${release.id}`,
  );
  for (const stockistId of release.stockistIds)
    assert(
      stockists.some((stockist) => stockist.id === stockistId),
      `Orphan stockist relationship: ${release.id} -> ${stockistId}`,
    );
}
const stockistSource = JSON.parse(
  fs.readFileSync("src/data/stockist-source.json", "utf8"),
);
assert.equal(
  stockists.length,
  stockistSource.locationCount,
  "Original location count mismatch",
);
assert.equal(
  stockistSource.entries.length,
  stockistSource.sourceEntryCount,
  "Original source entry count mismatch",
);
const coveredEntries = stockists.flatMap((store) => store.sourceEntryIds);
assert.equal(
  coveredEntries.length,
  stockistSource.sourceEntryCount,
  "Original source entry omitted",
);
assert.equal(
  new Set(coveredEntries).size,
  coveredEntries.length,
  "Source entry mapped more than once",
);
assert.equal(
  new Set(stockists.map((store) => `${store.latitude},${store.longitude}`))
    .size,
  stockists.length,
  "Exact duplicate map locations not consolidated",
);
for (const entry of stockistSource.entries) {
  const store = stockists.find((item) =>
    item.sourceEntryIds.includes(entry.id),
  );
  assert(store, `Source entry dropped: ${entry.name}`);
  assert.equal(store.latitude, entry.latitude);
  assert.equal(store.longitude, entry.longitude);
  assert(
    store.sourceNames.includes(entry.name),
    `Original listing name omitted: ${entry.name}`,
  );
}
for (const stockist of stockists)
  for (const key of ["name", "source", "sourceChecked", "evidence"])
    assert(stockist[key], `Invalid original-map stockist ${stockist.id}`);
const stockistHtml = fs.readFileSync(output("/stockists"), "utf8");
assert(
  stockistHtml.includes('id="stockist-map"'),
  "Stockist map container missing",
);
assert(
  stockistHtml.includes("Enable JavaScript to explore the map"),
  "Missing map fallback",
);
const mapData = JSON.parse(
  stockistHtml.match(/<script id="stockist-map-data"[^>]*>(.*?)<\/script>/s)[1],
);
assert.equal(
  mapData.length,
  stockists.length,
  "Map and directory counts differ",
);
for (const store of stockists) {
  const pin = mapData.find((location) => location.id === store.id);
  assert(
    pin && Number.isFinite(pin.latitude) && Number.isFinite(pin.longitude),
    `Missing map pin: ${store.id}`,
  );
  assert(
    store.coordinateSource && store.legacyMapId,
    `Coordinate source missing: ${store.id}`,
  );
  assert(
    stockistHtml.includes(`id="store-${store.id}"`),
    `Missing map-linked card: ${store.id}`,
  );
  const destination = new URL(pin.directionsUrl).searchParams.get(
    "destination",
  );
  assert(
    destination && destination !== "null",
    `Invalid directions: ${store.id}`,
  );
  if (!store.address)
    assert.equal(destination, `${store.latitude},${store.longitude}`);
  for (const sourceName of store.sourceNames)
    assert(
      stockistHtml.includes(
        sourceName
          .replaceAll("&", "&amp;")
          .replaceAll("<", "&lt;")
          .replaceAll(">", "&gt;"),
      ),
      `Original source name not rendered: ${sourceName}`,
    );
}
assert(
  stockistHtml.includes("not a promise of current Dada stock"),
  "Original map stock caveat missing",
);
const sitemap = fs.readFileSync(path.join(dist, "sitemap.xml"), "utf8");
for (const alias of Object.keys(redirects))
  assert(
    !sitemap.includes(`${alias}<`),
    `Redirect path found in sitemap: ${alias}`,
  );
assert(
  !sitemap.includes("/scotty-og<"),
  "Verification record must stay out of sitemap until grow facts arrive",
);
assert(
  fs.readFileSync(path.join(dist, "robots.txt"), "utf8").includes("Allow: /"),
  "Robots not open",
);
const llms = fs.readFileSync(path.join(dist, "llms.txt"), "utf8");
assert(
  llms.includes("Canonical strains") &&
    llms.includes("Verification-only profiles"),
  "llms.txt lacks canonical and verification guidance",
);
const scotty = fs.readFileSync(output("/scotty-og"), "utf8");
assert(
  scotty.includes("noindex,follow") && scotty.includes("32.026% total THC"),
  "Scotty verification profile lacks guarded COA detail",
);
for (const [from, to] of Object.entries({
  "/hashburger": "/hash-burger",
  "/cheetah-piss-2": "/cheetah-piss",
  "/grape-gas-2": "/grape-gas",
  "/grape-gas-5": "/grape-gas",
  "/grape-gas-6": "/grape-gas",
  "/garlic-cream-2": "/garlic-cream",
}))
  assert.equal(redirects[from], to, `Missing redirect ${from} -> ${to}`);
console.log(
  `Verified ${manifest.routes.length} public HTML routes, all ${inventory.length} historic URLs, ${complete.length} canonical strains, ${verification.length} source-limited profile, ${releases.length} linked releases, all ${stockistSource.sourceEntryCount} original stockist entries across ${stockists.length} text/map locations, schema and redirect map.`,
);
