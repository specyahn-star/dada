# Full-site proofreading decisions

All 126 public routes and the not-found page received independent rendered-copy review; the workflow returned 127 reviewed paths and no failures. Its 309 findings include repeated shared data, metadata cutoffs and encoding defects, not 309 independently distinct changes.

The literal `<br />` heading bug is corrected through actual Astro markup, not HTML-string injection or CSS hiding. Known malformed UTF-8 punctuation sequences are corrected at the content source, including mixed good/bad punctuation strings. Metadata no longer slices the first 150 characters mid-word; a shared excerpt helper uses complete sentence endings or a word boundary with an ellipsis.

Accepted copy fixes include caryophyllene/Indica/balanced spelling, dominant-adjective hyphens, capitalization matching established cultivar headings, missing linking verbs, malformed apposition/opening sentences, the Neon Sharpie/Neon Marker copy mismatch, and clearer retailer-evidence grammar. The McLOVIN display name follows its existing source-prose styling; its ID and URL are unchanged.

A review suggestion to hyphenate “source checked” was not applied because it is not a required correction in the existing attribution. Metadata completion suggestions are addressed by the shared excerpt helper instead of expanding or inventing profile copy. The SAGE Reserve dangling “Whether you’re sparking” and Grape Gas source-record dangling “Its effects are as dynamic as its” fragments are removed, with preceding complete sentences retained. The truncated Boofzilla source-record clause is ended after its existing complete head-high statement; no unsupported finish was invented. SFV OG receives the minimal grammatical noun “experience” to complete its final modifier. No placeholder such as “[complete the sentence]” is applied.

Original wording and corrected wording for every changed content field remain in `proofreading-fixes-2026-11-12.json`. Original archive URLs, strain facts/THC/COAs, release dates and relationships, official stockist names, all 153 source entries and 136 distinct map coordinates are preserved.
