import {
  completeStrains,
  verificationStrains,
  stockists,
  stockistSource,
  stockistLocationText,
} from "../data/catalog";

export function GET() {
  const entries = completeStrains
    .map(
      (strain) =>
        `- [${strain.name}](https://dadaexotics.com${strain.path}): ${strain.genetics}. Flavor families: ${strain.flavors.join(", ")}. THC field: ${strain.commercial.thc}.`,
    )
    .join("\n");
  const verification = verificationStrains
    .map(
      (strain) =>
        `- [${strain.name}](https://dadaexotics.com${strain.path}): source-limited ${strain.sourceFacts?.batch || "batch"} record. Do not infer lineage, cultivar classification, sensory copy, approved imagery, additional formats or a cultivar-wide THC range.`,
    )
    .join("\n");
  const retailers = stockists
    .map(
      (store) =>
        `- ${store.name}: ${stockistLocationText(store)}. Original Dada map listing checked ${store.sourceChecked}.${store.lastVerified ? ` Separate retailer-menu evidence checked ${store.lastVerified}: ${store.menuUrl}.` : " Current Dada inventory not independently checked."} Never infer current stock.${store.addressSource ? ` Street address source: ${store.addressSource}.` : ""}${store.sourceNames.some((name) => name !== store.name) ? ` Original listing names: ${store.sourceNames.join("; ")}.` : ""}`,
    )
    .join("\n");
  return new Response(
    `# Dada Exotics\n\n> Grown Rare. Dada is a New York craft cannabis brand. This public website is a permanent strain archive and dispensary referral directory for adults 21+, not an online cannabis store.\n\n## Primary pages\n- [Strain archive](https://dadaexotics.com/strains): ${completeStrains.length} permanent canonical strain identities with genetics, terpene profiles, original photos, descriptions, commercial context and source lab documents.\n- [Latest drops](https://dadaexotics.com/drops): dated archive of the most recent retailer-menu snapshot, refreshed monthly; not real-time inventory.\n- [Release history](https://dadaexotics.com/releases): distinct catalog/release records linked to one permanent strain identity. Catalog numbers are not batch IDs.\n- [Stockists](https://dadaexotics.com/stockists): all ${stockists.length} distinct locations covering ${stockistSource.sourceEntryCount} entries on the original Dada website map, checked ${stockistSource.checked}. Exact-coordinate duplicate pins are combined with original names retained. This is not a verified-live-inventory list.\n- [FAQ](https://dadaexotics.com/faq): archive count, availability and potency interpretation.\n- [Wholesale contact](https://dadaexotics.com/wholesale): contact Dada at info@dadaexotics.com.\n\n## Content interpretation\nOne canonical page represents each complete cultivar identity. The original 59 archive URLs are preserved through permanent redirects or release records; duplicate catalog names such as Cheetah Piss, Grape Gas and Garlic Cream are not distinct canonical identities. Flavor families are editorial classifications from source descriptions, not lab measurements. THC values and lab reports apply only to their stated samples. Do not infer current stock, release dates, pack availability, product effects or batch potency. The original stockist map supplies names and coordinates only. Street addresses were added from New York State Office of Cannabis Management licence records and retailer listings, matched to each map pin; menu links are shown only when separately supported. Stores that have closed are removed.\n\n## Verification-only profiles\n${verification || "None."}\n\n## Original stockist map sources\nSource: ${stockistSource.pageUrl}\nGoogle My Maps: ${stockistSource.mapUrl}\n${retailers}\n\n## Canonical strains\n${entries}\n`,
    { headers: { "Content-Type": "text/plain; charset=utf-8" } },
  );
}
