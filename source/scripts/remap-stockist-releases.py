from pathlib import Path
import json

path = Path(__file__).resolve().parents[1] / 'src/data/releases.json'
releases = json.loads(path.read_text())
for release in releases:
    if release['stockistIds'] == ['ny-022']:
        release['stockistIds'] = ['strain-stars-farmingdale']
path.write_text(json.dumps(releases, indent=2) + '\n')
print('Remapped dated retailer observations to the verified Strain Stars record.')
