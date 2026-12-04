from pathlib import Path
from bs4 import BeautifulSoup
import json,re
R=Path(__file__).resolve().parents[1]
a=json.loads((R/'src/data/strains.json').read_text())
def normalize(x):
 s=BeautifulSoup((R/'research'/(x['id']+'.html')).read_text(),'html.parser')
 paras=list(dict.fromkeys(p.get_text(' ',strip=True) for p in s.select('p')))
 technical=' '.join(p for p in paras if p.lower().startswith(('type:','genetics:','terpene profile:','thc:')))
 def field(label):
  match=re.search(label+r':\s*(.*?)(?=\s*(?:Type|THC|Genetics|Terpene Profile):|$)',technical,re.I)
  return match.group(1).strip() if match else ''
 x['genetics']=field('Genetics') or re.split('Terpene Profile:',x['genetics'],flags=re.I)[0].strip()
 x['type']=field('Type') or x['type']
 terp=field('Terpene Profile')
 x['terpenes']=[t.strip() for t in re.split('[,;]',terp) if t.strip()]
 x['name']=x['name'].title().replace('Og','OG').replace('Gmo','GMO').replace('Sfv','SFV').replace('Rs-','RS-')
 for v in x.get('legacyVariants',[]):normalize(v)
for x in a:normalize(x)
(R/'src/data/strains.json').write_text(json.dumps(a,indent=2))
s=BeautifulSoup((R/'research/stockists.kml').read_text(),'xml')
places=[]
for i,p in enumerate(s.find_all('Placemark')):
 coords=p.find('coordinates').text.strip().split(',')
 name=p.find('name').text.strip()
 lon,lat=float(coords[0]),float(coords[1])
 # Geographic regions are broad coordinate-based groups, not inferred postal addresses.
 region='Upstate NY'
 if lon>-73.75 and lat<41.18:region='Long Island'
 elif -74.3<lon<-73.65 and 40.48<lat<40.95:region='New York City'
 elif -74.6<lon<-73.3 and 40.95<=lat<42:region='Hudson Valley'
 if -74.6<lon<-73.3 and 40.95<=lat<42:region='Hudson Valley'
 places.append({'id':f'ny-{i+1:03}','name':name,'region':region,'latitude':lat,'longitude':lon,'source':'https://dadaexotics.com/locations','address':None,'website':None})
# The directory's own public map is the source of retailer associations, not invented stores.
for store in places:
 if store['id']=='ny-022':
  store['address']='1815 Broadhollow Road, Farmingdale, NY 11735'
  store['website']='https://strainstarsny.com/stores/strain-stars/brands/dada'
 if store['id']=='ny-021':
  store['address']='1871 Old Country Road, Riverhead, NY 11901'
  store['website']='https://strainstarsny.com/location/riverhead/'
 if store['id'] in ['ny-036','ny-045']:
  store['address']='1200 Mamaroneck Avenue, White Plains, NY 10605'
  store['website']='https://strainstarsny.com/location/white-plains/'
(R/'src/data/stockists.json').write_text(json.dumps(places,indent=2))
print('Normalized',len(a),'strains and',len(places),'stockists')
print('Technical gaps',[(x['id'],k) for x in a for k in ['genetics','type','terpenes'] if not x[k]])
print('Strain Stars',[(x['id'],x['name']) for x in places if 'strain stars' in x['name'].lower()])
