from pathlib import Path
from bs4 import BeautifulSoup
import requests, json, re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse

ROOT=Path(__file__).resolve().parents[1]
research=ROOT/'research'; research.mkdir(exist_ok=True)
assets=ROOT/'public'/'images'; assets.mkdir(parents=True,exist_ok=True)
sitemap=BeautifulSoup((research/'old-sitemap.xml').read_text(),'xml')
urls=[x.text for x in sitemap.find_all('loc')]
home=BeautifulSoup((research/'old-home.html').read_text(),'html.parser')
labels={}
for a in home.select('a[href]'):
 slug=a['href'].split('#')[0].removeprefix('./')
 text=a.get_text(' ',strip=True)
 if slug and text and slug not in labels: labels[slug]=text

def get(url):
 slug=urlparse(url).path.strip('/')
 if slug in ['home','locations']:return None
 file=research/(slug+'.html')
 if not file.exists(): file.write_text(requests.get(url,timeout=40).text)
 s=BeautifulSoup(file.read_text(),'html.parser')
 h=s.select_one('h1'); name=h.get_text(' ',strip=True) if h else slug.replace('-',' ').title()
 paragraphs=list(dict.fromkeys(p.get_text(' ',strip=True) for p in s.select('p')))
 desc=next((p for p in paragraphs if len(p)>160),'')
 typeline=next((p for p in paragraphs if p.lower().startswith('type:')),'')
 type_=re.split(r'Genetics:',typeline,flags=re.I)[0].removeprefix('Type:').strip()
 h2=s.select_one('h2'); genetics=h2.get_text(' ',strip=True).strip('()') if h2 else ''
 g=re.search(r'Genetics:\s*(.+)',typeline,re.I)
 if g: genetics=g.group(1).strip()
 terp=next((p for p in paragraphs if p.lower().startswith('terpene profile:')),'')
 terp=re.sub(r'^Terpene Profile:\s*','',terp,flags=re.I)
 labs=list(dict.fromkeys(a['href'] for a in s.select('a[href]') if 'LAB REPORT' in a.get_text().upper()))
 imgs=list(dict.fromkeys(i.get('src') for i in s.select('img') if i.get('src') and not 'hQVvUDQ' in i.get('src')))
 image=''
 if imgs:
  image='/images/'+slug+'.jpg'
  imgfile=assets/(slug+'.jpg')
  if not imgfile.exists():
   from PIL import Image
   from io import BytesIO
   im=Image.open(BytesIO(requests.get(imgs[0].split('?')[0]+'?scale-down-to=1024',timeout=40).content)).convert('RGB')
   im.thumbnail((1000,1250)); im.save(imgfile,quality=86)
 daily=slug in ['candy-zeclair','sherbanger','sour-diesel-daily','blueberry-haze','london-berry-cake','govt-oasis','hashburger','blue-nerdz','garlic-cream','punch-breath','garlic-cream-2','papaya-cake','georgia-pie']
 label=labels.get(slug,'')
 n=re.search(r'\((\d+)\)',label)
 num=n.group(1) if n else None
 text=(name+' '+desc).lower()
 classifiers={'GAS':['gas','diesel','fuel','chem'],'CANDY':['candy','sugary','gumm','sweet'],'FRUIT':['fruit','berry','berries','grape','cherry','citrus','peach','tropical','lemon','orange'],'CREAM':['cream','vanilla','dessert','cake','custard'],'FUNK':['funk','garlic','savory','musk'],'OG':['kush','pine',' og','earthy']}
 flavors=[k for k,v in classifiers.items() if any(w in text for w in v)]
 out={'id':slug,'name':name,'path':'/'+slug,'collections':['daily' if daily else 'exotics'],'genetics':genetics,'type':type_,'description':desc,'terpenes':[x.strip() for x in re.split('[,;]',terp) if x.strip()],'flavors':flavors,'image':image,'sourceImage':imgs[0] if imgs else None,'labReports':labs,'source':url,'legacyNumber':num,'legacyLabel':label}
 print('Imported',slug,flush=True)
 return out

with ThreadPoolExecutor(max_workers=8) as pool: records=[x for x in pool.map(get,urls) if x]
# Verified identical genetic identities shared across product collections.
for duplicate,primary in [('sour-diesel-daily','sour-diesel'),('hashburger','hash-burger')]:
 d=next(x for x in records if x['id']==duplicate); p=next(x for x in records if x['id']==primary)
 p['collections'].extend(d['collections']); p.setdefault('aliases',[]).append(d['path'])
 p.setdefault('legacyVariants',[]).append(d)
 records.remove(d)
(ROOT/'src/data/strains.json').write_text(json.dumps(records,indent=2))
(research/'url-inventory.json').write_text(json.dumps(urls,indent=2))
(research/'migration-notes.md').write_text('# Migration sources\n\nSource: https://dadaexotics.com/sitemap.xml and linked Framer pages, retrieved 2026-10-27.\n\nAll old sitemap paths are preserved as static pages; Daily Sour Diesel and Hashburger alias pages canonicalize to the shared genetic identity. Numbered Grape Gas and Cheetah Piss phenotypes stay distinct. Original catalog numbers are preserved as collection catalog identifiers, not invented batch IDs. Source supplies no release dates or live inventory; release records imported with unknown date and unconfirmed availability. Flavor labels are editorial categorization derived from source aroma descriptions. Original terpene text and lab links are retained.\n')
print('COMPLETE',len(records),'canonical strains',len(urls),'legacy URLs')
