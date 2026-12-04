from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]
strains=json.loads((R/'src/data/strains.json').read_text())
records=[]
for s in strains:
 for variant in [s]+s.get('legacyVariants',[]):
  c=variant['collections'][0]
  records.append({'id':'catalog-'+variant['id'],'strainId':s['id'],'title':variant['name']+' — '+('Dada Daily' if c=='daily' else 'Dada Exotics'),'collection':c,'catalogNumber':variant['legacyNumber'],'batchNumber':None,'releaseDate':None,'firstObserved':None,'format':'Flower','packaging':None,'status':'catalog','stockistIds':[],'source':variant['source'],'sourceLabel':'Original Dada catalog','labReports':variant['labReports'],'notes':'Preserved from Dada’s original catalog. Catalog number is not a batch number. Release date, packaging and current availability were not supplied.'})
  records[-1]['sourceDescription'] = variant['description']
  records[-1]['image'] = variant['image']
for slug,format,collection,path in [('sour-gusherz','Flower · 1/8 oz','exotics','sour-gusherz-flower'),('rs-11','Flower · 1/8 oz','exotics','rs-11-flower'),('blueberry-haze','Pre-roll · 1 g','daily','blueberry-haze-pre-roll')]:
 s=next(x for x in strains if x['id']==slug)
 records.append({'id':'listing-'+slug+'-2026-10-27','strainId':slug,'title':s['name']+' — '+format,'collection':collection,'catalogNumber':None,'batchNumber':None,'releaseDate':None,'firstObserved':'2026-10-27','format':format,'packaging':None,'status':'listed','stockistIds':['ny-022'],'source':'https://strainstarsny.com/stores/strain-stars/product/'+path,'sourceLabel':'Strain Stars Farmingdale menu','labReports':[],'notes':'Listed on the retailer’s Dada menu when checked October 27, 2026. This is a dated retailer listing, not live stock or a confirmed new batch. Confirm current availability with the store.'})
(R/'src/data/releases.json').write_text(json.dumps(records,indent=2))
print('Release records:',len(records),'(59 catalog records, 3 dated retailer listings)')
