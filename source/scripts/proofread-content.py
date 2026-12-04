"""Conservative, repeatable copy fixes; IDs, facts, URLs and availability dates are untouched."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "research/proofreading-fixes-2026-11-12.json"
changes = []

# Repair only known UTF-8 punctuation decoded as Latin-1/Windows-1252.
encoding_pairs = []
for char in "‘’“”–—×…":
    for codec in ["latin-1", "cp1252"]:
        try:
            broken = char.encode("utf-8").decode(codec)
        except UnicodeDecodeError:
            continue
        if broken != char:
            encoding_pairs.append((broken, char))
encoding_pairs.append(("Â\u00a0", " "))

def encoding(text):
    for broken, corrected in encoding_pairs:
        text = text.replace(broken, corrected)
    return text.replace("\u00a0", " ")

def assign(record, key, replacement, owner, reason):
    original = record.get(key)
    if original != replacement:
        record[key] = replacement
        changes.append({"owner": owner, "field": key, "original": original, "replacement": replacement, "reason": reason})

def prose(text, name):
    text = encoding(text)
    text = re.sub(r"(?<!\w)" + re.escape(name) + r"(?!\w)", lambda _: name, text, flags=re.I)
    replacements = {
        "Satsuma Sour a zesty explosion of citrus and gas, Satsuma Sour is a sativa hybrid that electrifies the palate and sharpens the mind.": "Satsuma Sour is a zesty explosion of citrus and gas. As a sativa hybrid, it electrifies the palate and sharpens the mind.",
        "Jack Herer a legendary name for a legendary strain, Jack Herer is": "Jack Herer, a legendary name for a legendary strain, is",
        "Neon Sharpie a vibrant": "Neon Sharpie is a vibrant",
        "Neon Marker is for those": "Neon Sharpie is for those",
        "Candy Zeclair i s": "Candy Zeclair is",
        "This isn’t just dessert, it’s the dessert cart at a private dinner.": "This isn’t just dessert; it’s the dessert cart at a private dinner.",
        "sativa hybrid mentally expansive": "sativa hybrid — mentally expansive",
        "SFV OG is a true-to-form West Coast classic piney": "SFV OG is a true-to-form West Coast classic — piney",
        "The smoke is thick, flavorful, and complex starting with": "The smoke is thick, flavorful, and complex, starting with",
    }
    for original, replacement in replacements.items():
        text = text.replace(original, replacement)
    # Remove dangling source fragments rather than invent unavailable source copy.
    text = re.sub(r"\s+Whether you’re sparking\s*$", "", text)
    text = re.sub(r"\s+Its effects are as dynamic as its\s*$", "", text)
    text = re.sub(r"\s+before settling into a warm,\s*$", ".", text)
    if text.rstrip().endswith("modern, smooth-smoking"):
        text = text.rstrip() + " experience."
    return text.strip()

strains_path = ROOT / "src/data/strains.json"
strains = json.loads(strains_path.read_text())
protected = {row["id"]: {key: row.get(key) for key in ["id", "path", "aliases", "commercial", "labReports", "source", "sourceFacts", "collections", "flavors"]} for row in strains}

def proofread_strain(row):
    owner = "strain:" + row["id"]
    if row["id"] == "mclovin":
        assign(row, "name", "McLOVIN", owner, "Match the established McLOVIN styling in source prose; URL/identity unchanged")
    assign(row, "description", prose(row["description"], row["name"]), owner, "Repair encoding, cultivar-name capitalization, reviewed grammar and incomplete source fragments")
    genetics = encoding(row["genetics"])
    for original, replacement in {
        "Han solo hash plant": "Han Solo Hash Plant", "sour diesel": "Sour Diesel", "red runtz": "Red Runtz",
        "paris og x runtz": "Paris OG x Runtz", "zkittles x kush mintz": "Zkittles x Kush Mintz",
        "blueberry x haze": "Blueberry x Haze", "Heavily-fueled": "Heavily fueled",
    }.items():
        genetics = genetics.replace(original, replacement)
    assign(row, "genetics", genetics, owner, "Punctuation/capitalization only; lineage names unchanged")
    kind = row["type"].replace("Indiaca", "Indica").replace("ibalance", "balanced")
    kind = re.sub(r"\b(indica|sativa) dominant\b", r"\1-dominant", kind, flags=re.I)
    if kind:
        kind = kind[0].upper() + kind[1:]
    kind = re.sub(r"\bHybrid\b", "hybrid", kind) if not kind.startswith("Hybrid") else kind
    assign(row, "type", kind, owner, "Correct misspellings, compound-adjective hyphens and accidental capitalization")
    assign(row, "terpenes", [term.replace("caryophellene", "caryophyllene") for term in row["terpenes"]], owner, "Correct caryophyllene spelling without altering terpene classification")
    for variant in row.get("legacyVariants", []):
        proofread_strain(variant)

for strain in strains:
    proofread_strain(strain)
for strain in strains:
    assert protected[strain["id"]] == {key: strain.get(key) for key in protected[strain["id"]]}, "Protected strain facts changed"
strains_path.write_text(json.dumps(strains, indent=2) + "\n")
by_id = {row["id"]: row for row in strains}
releases_path = ROOT / "src/data/releases.json"
releases = json.loads(releases_path.read_text())
for release in releases:
    owner = "release:" + release["id"]
    if release["strainId"] == "mclovin":
        assign(release, "title", release["title"].replace("Mclovin", "McLOVIN"), owner, "Match established cultivar name styling")
    if release.get("sourceDescription"):
        # The displayed source-record name can retain a phenotype number.
        record_name = release["title"].split(" — ")[0]
        assign(release, "sourceDescription", prose(release["sourceDescription"], record_name), owner, "Apply the same proofreading to historical source copy; original wording retained in this audit")
releases_path.write_text(json.dumps(releases, indent=2) + "\n")

evidence_rules = {
    "Retailer Dada brand menu publicly displayed multiple priced, add-to-cart Dada products.": "Retailer’s Dada brand menu publicly displayed multiple Dada products with prices and add-to-cart controls.",
    "Retailer Dada brand menu publicly listed priced, add-to-cart Dada pre-roll products.": "Retailer’s Dada brand menu publicly listed Dada pre-roll products with prices and add-to-cart controls.",
    "Retailer Dada brand menu publicly listed priced, add-to-cart Dada flower and pre-roll products.": "Retailer’s Dada brand menu publicly listed Dada flower and pre-roll products with prices and add-to-cart controls.",
    "Retailer Dada brand menu publicly listed multiple priced, add-to-cart Dada flower products.": "Retailer’s Dada brand menu publicly listed multiple Dada flower products with prices and add-to-cart controls.",
    "Retailer Dada brand menu publicly displayed multiple priced, add-to-cart Dada Exotics SKUs.": "Retailer’s Dada brand menu publicly displayed multiple Dada Exotics SKUs with prices and add-to-cart controls.",
}
for relative in ["src/data/stockists.json", "research/verified-stockists-2026-11-01.json"]:
    path = ROOT / relative
    stores = json.loads(path.read_text())
    for store in stores:
        before = store["evidence"]
        after = evidence_rules.get(before, before).replace("the brand is on shelf at its Queens location", "the brand is on the shelf at its Queens location")
        assign(store, "evidence", after, relative + ":" + store["id"], "Improve evidence-note grammar without changing claims or retrieval dates")
    path.write_text(json.dumps(stores, indent=2) + "\n")

if changes:
    previous = json.loads(AUDIT.read_text()) if AUDIT.exists() else []
    AUDIT.write_text(json.dumps(previous + changes, indent=2, ensure_ascii=False) + "\n")
print(f"Applied {len(changes)} field-level proofreading fixes; protected facts and URLs retained.")
