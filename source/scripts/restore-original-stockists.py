"""Import the full original Dada map; no store-by-store inventory claims."""
from pathlib import Path
from collections import OrderedDict
import hashlib
import json
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE_FILE = ROOT / "research/stockists-original-2026-11-11.kml"
SOURCE_URL = "https://dadaexotics.com/locations"
MAP_URL = "https://www.google.com/maps/d/u/3/viewer?mid=1s8tqZtgr7iTiwLInvA_iog67sptizBY"
CHECKED = "2026-11-11"
NS = {"k": "http://www.opengis.net/kml/2.2"}
# Menu evidence is a separate layer, not the inclusion rule for this directory.
enriched = json.loads((ROOT / "research/verified-stockists-2026-11-01.json").read_text())
old_map = {row["id"]: row for row in json.loads((ROOT / "research/archive/stockists-legacy-map-2026-10-27.json").read_text())}
links = {
    "strain-stars-farmingdale": "ny-022", "strong-strains-east-setauket": "ny-104",
    "zenzest-queens": "ny-079", "canna-buddha-bayside": "ny-099",
    "the-vault-staten-island": "ny-103", "elevate-cannabis-mount-vernon": "ny-063",
    "nuna-harvest-mount-vernon": "ny-010",
}
enrichment_by_point = {}
for record in enriched:
    source = old_map[links[record["id"]]]
    enrichment_by_point[(source["longitude"], source["latitude"])] = record

def region_for(lon, lat):
    # Coordinate-based browsing groups, not inferred postal addresses.
    if -74.6 < lon < -73.3 and 40.95 <= lat < 42:
        return "Hudson Valley"
    if lon > -73.75 and lat < 41.18:
        return "Long Island"
    if -74.3 < lon < -73.65 and 40.48 < lat < 40.95:
        return "New York City"
    return "Upstate NY"

points = OrderedDict()
source_entries = []
root = ET.parse(SOURCE_FILE).getroot()
for index, mark in enumerate(root.findall(".//k:Placemark", NS), 1):
    name = mark.findtext("k:name", namespaces=NS).strip()
    coords = mark.findtext(".//k:coordinates", namespaces=NS).strip().split(",")
    lon, lat = float(coords[0]), float(coords[1])
    entry_id = f"original-{index:03d}"
    source_entries.append({"id": entry_id, "name": name, "latitude": lat, "longitude": lon})
    point = (lon, lat)
    if point not in points:
        known = enrichment_by_point.get(point, {})
        stable = hashlib.sha1(f"{lon},{lat}".encode()).hexdigest()[:12]
        previous = next((item for item in old_map.values() if item["longitude"] == lon and item["latitude"] == lat), {})
        points[point] = {
            "id": known.get("id", f"dada-map-{stable}"),
            "name": known.get("name", name),
            "region": known.get("region", region_for(lon, lat)),
            "address": known.get("address") or previous.get("address"),
            "menuUrl": known.get("menuUrl"),
            "website": previous.get("website"),
            "source": SOURCE_URL,
            "sourceChecked": CHECKED,
            "lastVerified": known.get("lastVerified"),
            "evidence": known.get("evidence", "Listed on the map embedded on Dada's original locations page. Current Dada stock has not been independently checked."),
            "menuEvidenceSource": known.get("source"),
            "license": known.get("license"),
            "latitude": lat, "longitude": lon,
            "coordinateSource": f"Dada original website map, checked {CHECKED}",
            "legacyMapId": previous.get("id", entry_id),
            "sourceNames": [], "sourceEntryIds": [],
        }
    store = points[point]
    if name not in store["sourceNames"]:
        store["sourceNames"].append(name)
    store["sourceEntryIds"].append(entry_id)

stores = list(points.values())
assert sum(len(store["sourceEntryIds"]) for store in stores) == len(source_entries)
assert all(item["id"] in {row["id"] for row in stores} for item in enriched), "A menu-evidenced location disappeared from the source"
(ROOT / "src/data/stockists.json").write_text(json.dumps(stores, indent=2) + "\n")
(ROOT / "src/data/stockist-source.json").write_text(json.dumps({
    "pageUrl": SOURCE_URL, "mapUrl": MAP_URL,
    "exportUrl": "https://www.google.com/maps/d/kml?mid=1s8tqZtgr7iTiwLInvA_iog67sptizBY&forcekml=1",
    "checked": CHECKED, "sourceEntryCount": len(source_entries), "locationCount": len(stores),
    "entries": source_entries,
}, indent=2) + "\n")
print(f"Restored {len(source_entries)} original entries across {len(stores)} locations, preserving seven enriched stable IDs.")
