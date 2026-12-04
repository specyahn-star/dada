from pathlib import Path
from copy import deepcopy
import json

root = Path(__file__).resolve().parents[1]
strains_path = root / 'src/data/strains.json'
releases_path = root / 'src/data/releases.json'
strains = json.loads(strains_path.read_text())
releases = json.loads(releases_path.read_text())
if any(strain['id'] == 'scotty-og' for strain in strains):
    raise SystemExit('Team-feedback migration has already been applied; restore source data before rerunning.')
by_id = {strain['id']: strain for strain in strains}

standard_formats = ['3.5 g flower', '7 g pouch', '14 g pouch', '28 g pouch']
def commercial(thc='Batch-specific — see COA', note='No stable cultivar-wide THC range is published in the original archive. Check the current retailer menu or COA for the tested batch.'):
    return {
        'thc': thc,
        'thcNote': note,
        'packSizes': standard_formats,
        'packNote': 'Dada formats are release- and retailer-dependent. This is not a claim that every cultivar is currently offered in every size.'
    }

def make_variant(source):
    return deepcopy(source)

def merge(primary_id, merged_ids, fields, archive_note):
    primary = by_id[primary_id]
    all_ids = [primary_id, *merged_ids]
    original_aliases = list(primary.get('aliases', []))
    original_variants = list(primary.get('legacyVariants', []))
    all_anchors = list(primary.get('legacyAnchors', []))
    for merged_id in merged_ids:
        variant = by_id[merged_id]
        original_aliases.append(variant['path'])
        original_variants.append(make_variant(variant))
        all_anchors.extend(variant.get('legacyAnchors', []))
    primary['aliases'] = list(dict.fromkeys(original_aliases))
    primary['legacyVariants'] = original_variants
    primary['legacyAnchors'] = list(dict.fromkeys(all_anchors))
    primary.update(fields)
    primary['archiveNote'] = archive_note
    primary['profileStatus'] = 'complete'
    for release in releases:
        if release['strainId'] in all_ids:
            release['strainId'] = primary_id
    return primary

cheetah = merge(
    'cheetah-piss', ['cheetah-piss-2'],
    {
        'name': 'Cheetah Piss',
        'genetics': 'Lemonade x Gelato 42 x London Poundcake 97',
        'type': 'Hybrid',
        'description': 'Cheetah Piss is an expressive, citrus-forward standout: sharp, creamy, and unmistakably unique. Its aroma bursts with lemon zest and sweet cream layered over a musky funk. The smoke is lively and textured, delivering bright citrus, subtle candy sweetness, and a soft herbal finish. The high is alert and elevated, with clear-headed lift and light body ease.',
        'terpenes': ['Myrcene', 'Pinene', 'Caryophyllene'],
        'flavors': ['CANDY', 'FRUIT', 'CREAM', 'FUNK'],
    },
    'The original catalog also used a Cheetah Piss #2 page. Both source records remain in release history; this is the permanent cultivar profile.'
)

grape = merge(
    'grape-gas', ['grape-gas-2', 'grape-gas-5', 'grape-gas-6'],
    {
        'name': 'Grape Gas',
        'genetics': 'Grape Pie x Jet Fuel Gelato',
        'type': 'Hybrid',
        'description': 'Grape Gas is for flavor connoisseurs who love a layered, indulgent hybrid with both sweetness and punch. It hits the senses with ripe concord grapes, candied gelato, and a splash of jet fuel on the back end. Expect a euphoric mental lift followed by a syrupy body melt. The aromatic experience fills the room like a fruit cart doused in gasoline: loud, sticky, and unmistakably candy-meets-fuel.',
        'terpenes': ['Caryophyllene', 'Limonene', 'Humulene'],
        'flavors': ['GAS', 'CANDY', 'FRUIT', 'CREAM'],
    },
    'The original catalog carried Grape Gas #2, #5 and #6 designations with the same stated lineage. Their distinct catalog records remain in release history; this is the permanent cultivar profile.'
)

garlic = merge(
    'garlic-cream', ['garlic-cream-2'],
    {
        'name': 'Garlic Cream',
        'genetics': 'GMO x Ice Cream Cake',
        'type': 'Hybrid',
        'description': 'Garlic Cream is a rich, heavy-hitting hybrid that fuses savory funk with smooth dessert depth. The aroma is pungent garlic, roasted onion and earthy spice softened by sweet cream and vanilla cake. The smoke is thick and coating, with savory funk up front and creamy sweetness on a gassy finish. It settles in slowly with a deep, body-forward calm.',
        'terpenes': ['Limonene', 'B-Caryophyllene', 'Linalool'],
        'flavors': ['GAS', 'CANDY', 'CREAM', 'FUNK', 'OG'],
    },
    'The original catalog used Garlic Cream #1 and #2 designations. Their individual source records and lab documents remain in release history; this is the permanent cultivar profile.'
)

by_id['boofzilla']['description'] = 'Boofzilla is a terp monster: a collision of Super Boof’s candy-coated citrus and Hash Burger’s unapologetic funky gas. The nose hits with orange zest, tropical sweetness and a deep, greasy kush funk. The smoke is thick, flavorful and complex, starting with a bright, mood-lifting head high before settling into a warm, body-wrapping buzz. This one is for flavor hunters and gas lovers alike: big aroma, bold taste and the kind of potency that earns its name.'

# Existing original source THC references; values are source/batch context only, never cultivar-wide promises.
for strain in strains:
    strain.setdefault('profileStatus', 'complete')
    strain.setdefault('commercial', commercial())
source_thc = {
    'candy-zeclair': ('24.03% THC', 'Original Dada catalog value; batch-specific.'),
    'garlic-cream': ('27.69%–32.99% THC', 'Two original Garlic Cream source entries stated 27.69% and 32.99%; not a promise for future batches.'),
    'london-berry-cake': ('24.69% THC', 'Original Dada catalog value; batch-specific.'),
    'sage-reserve-91': ('Approx. 31% THC', 'Original Dada catalog value; batch-specific.'),
    'sour-cherry-tart': ('Approx. 30% THC', 'Original Dada catalog value; batch-specific.'),
    'sweet-cream-5': ('Approx. 29% THC', 'Original Dada catalog value; batch-specific.'),
    'velvet-gas-93': ('Approx. 30% THC', 'Original Dada catalog value; batch-specific.'),
}
for ident, (value, note) in source_thc.items():
    by_id[ident]['commercial'] = commercial(value, note)

# Scotty OG has exact Dada product and COA evidence, but no grow-team lineage/classification facts.
scotty = {
    'id': 'scotty-og',
    'name': 'Scotty OG',
    'path': '/scotty-og',
    'collections': [],
    'genetics': 'Grow-team lineage pending confirmation',
    'type': 'Grow-team classification pending confirmation',
    'description': 'This is a Dada Exotics batch record for Scotty OG 3.5 g whole flower. The currently published COA identifies a tested batch; it does not establish cultivar lineage, classification, sensory description, a permanent image, or current availability. Those grow-team facts will be added only after confirmation.',
    'terpenes': ['Limonene', 'β-Caryophyllene', 'β-Myrcene', 'α-Humulene', 'α-Bisabolol', 'Fenchol', 'β-Pinene'],
    'flavors': [],
    'image': None,
    'labReports': ['https://checkweedny.com/pdfs/1a4-metrc/1A4120300001A94000000976.pdf'],
    'source': 'https://checkweedny.com/coa/1a4-metrc-2983871072/',
    'legacyNumber': None,
    'aliases': [],
    'legacyAnchors': [],
    'profileStatus': 'verification',
    'commercial': {
        'thc': '32.026% total THC',
        'thcNote': 'Green Analytics NY COA for batch DE35SOG1010 (sampled October 6; reported October 12, 2026). This is one tested batch, not a cultivar-wide range.',
        'packSizes': ['3.5 g whole flower'],
        'packNote': 'No additional Dada Scotty OG package formats were publicly attributable when verified.'
    },
    'archiveNote': 'Grow-team confirmation is still needed for genetic lineage, cultivar classification, approved strain photography, sensory copy and any multi-batch THC range.',
    'sourceFacts': {'batch': 'DE35SOG1010', 'totalTerpenes': '1.62% w/w', 'coaReported': '2026-10-12'}
}
# Remove any old duplicate canonical objects but preserve their source variants and associated release records.
removed = {'cheetah-piss-2', 'grape-gas-2', 'grape-gas-5', 'grape-gas-6', 'garlic-cream-2'}
strains = [strain for strain in strains if strain['id'] not in removed]
strains.append(scotty)
strains_path.write_text(json.dumps(strains, indent=2) + '\n')
releases_path.write_text(json.dumps(releases, indent=2) + '\n')
print(f'Wrote {len(strains)} profiles: {sum(s.get("profileStatus") == "complete" for s in strains)} complete, {sum(s.get("profileStatus") == "verification" for s in strains)} verification; remapped historical releases.')
