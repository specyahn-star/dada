"""Capture every rendered page for proofreading; script/style code is not visible copy."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import json
import re
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--local", action="store_true", help="Read the generated build instead of published HTML")
parser.add_argument("--output", default="/home/ubuntu/dada-proofread-2026-11-12")
args = parser.parse_args()
OUT = Path(args.output)
(OUT / "pages").mkdir(parents=True, exist_ok=True)
BASE = "https://dadaexotics-gkygpdwa.manus.space"
routes = json.loads((ROOT / "dist/manus-routes.json").read_text())["routes"] + [{"path": "/404", "title": "Not found"}]
strains = json.loads((ROOT / "src/data/strains.json").read_text())
releases = json.loads((ROOT / "src/data/releases.json").read_text())

def capture(item):
    route = item["path"]
    slug = route.strip("/").replace("/", "__") or "home"
    file = ROOT / "dist" / ("index.html" if route == "/" else "404.html" if route == "/404" else route.strip("/") + "/index.html")
    if args.local:
        html = file.read_text()
        status = 404 if route == "/404" else 200
    else:
        response = requests.get(BASE + ("/proofreading-not-found-check" if route == "/404" else route), timeout=45)
        status = response.status_code
        assert status == (404 if route == "/404" else 200), f"Unexpected {status} for {route}"
        html = response.content.decode("utf-8")
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(" ", strip=True)
    meta = soup.find("meta", attrs={"name": "description"})
    description = meta.get("content", "") if meta else ""
    for node in soup.select("script, style, [hidden], .legacy-anchors"):
        node.decompose()
    for br in soup.find_all("br"):
        br.replace_with("\n")
    main = soup.find("main")
    main_text = main.get_text("\n", strip=True)
    text = soup.body.get_text("\n", strip=True)
    sources = ["src/layouts/Layout.astro"]
    strain = next((row for row in strains if row["path"] == route), None)
    release = next((row for row in releases if "/releases/" + row["id"] == route), None)
    if strain:
        sources += ["src/pages/[slug].astro", "src/data/strains.json: " + strain["id"], "src/components/StrainCard.astro"]
    elif release:
        sources += ["src/pages/releases/[id].astro", "src/data/releases.json: " + release["id"], "src/data/strains.json: " + release["strainId"]]
    else:
        sources += ["src/pages/" + ("index" if route == "/" else "404" if route == "/404" else route.strip("/")) + ".astro"]
    artifact_patterns = [r"<br\s*/?>", r"</?(?:p|h[1-6]|div|span)(?:\s[^>]*)?>", r"\b(?:class:list|set:html|Astro\.props|JSON\.stringify|document\.querySelector)\b", r"\{(?:s|strain|store|release)\.", r"(?:const|import)\s+\w+\s*(?:=|from)", r"\\(?:u00[0-9a-f]{2}|n|t)"]
    artifacts = []
    for pattern in artifact_patterns:
        for match in re.finditer(pattern, main_text, re.I):
            artifacts.append(main_text[max(0, match.start()-45):match.end()+80].replace("\n", " "))
    document = {"route": route, "title": title, "description": description, "httpStatus": status, "editableSources": sources, "mainText": main_text, "allBodyText": text, "codeArtifactCandidates": list(dict.fromkeys(artifacts))}
    target = OUT / "pages" / (slug + ".json")
    target.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n")
    return {"path": route, "title": item["title"], "input": str(target), "artifacts": document["codeArtifactCandidates"]}

with ThreadPoolExecutor(max_workers=6) as pool:
    pages = list(pool.map(capture, routes))
(OUT / "inventory.json").write_text(json.dumps(pages, indent=2) + "\n")
flagged = [item for item in pages if item["artifacts"]]
(OUT / "artifact-scan.json").write_text(json.dumps(flagged, indent=2) + "\n")
print(f"Captured {len(pages)} HTML pages; {len(flagged)} pages have visible-code candidates.")
print("Unique technical artifacts:", list(dict.fromkeys(artifact for item in flagged for artifact in item["artifacts"])))
