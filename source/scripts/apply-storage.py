from pathlib import Path
import re
import json

root = Path(__file__).resolve().parents[1]
log_file = root / 'research/asset-uploads.log'
receipt = root / 'src/data/assets.json'
if log_file.exists():
    mapping = {
        '/' + source.removeprefix('public/'): destination
        for source, destination in re.findall(r'\[SUCCESS\] (\S+) -> (\S+)', log_file.read_text())
    }
else:
    mapping = json.loads(receipt.read_text())
assert mapping, 'No uploaded image receipt is available.'
receipt.write_text(json.dumps(mapping, indent=2))
strains_file = root / 'src/data/strains.json'
strains = json.loads(strains_file.read_text())
for strain in strains:
    for variant in [strain] + strain.get('legacyVariants', []):
        variant['image'] = mapping.get(variant['image'], variant['image'])
strains_file.write_text(json.dumps(strains, indent=2))
for file in (root / 'src').rglob('*.astro'):
    content = file.read_text()
    for source, destination in mapping.items():
        content = content.replace(source, destination)
    file.write_text(content)
print(f'Applied {len(mapping)} uploaded asset paths.')
