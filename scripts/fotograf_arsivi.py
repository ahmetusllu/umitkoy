"""Merge directly inspected Google photo sources, preserving duplicate evidence."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
from urllib.parse import unquote
import csv
import hashlib
import json
import re

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'kaynaklar/google_maps'
base=json.loads((SOURCE/'gozlemler.json').read_text())
annotations=json.loads((SOURCE/'detay_gozlemleri.json').read_text()) if (SOURCE/'detay_gozlemleri.json').exists() else {}
photos=[]
def pid(url):
    match=re.search(r'!1s([^!/?]+)',unquote(url or ''))
    return match.group(1) if match else None
def month_date(value):
    if not value:return None
    if re.match(r'^\d{4}-\d{2}$',value):return value
    months={'Oca':'01','Şub':'02','Mar':'03','Nis':'04','May':'05','Haz':'06','Tem':'07','Ağu':'08','Eyl':'09','Eki':'10','Kas':'11','Ara':'12'}
    match=re.search(r'([A-Za-zÇĞİÖŞÜçğıöşü]+)\s+(\d{4})',value)
    return match.group(2)+'-'+months[match.group(1)[:3]] if match and match.group(1)[:3] in months else value

for cafe in base['cafes']:
    src=cafe['source'];photos.append({
        'id':src['id'],'cafe_id':cafe['id'],'cafe_name':cafe['name'],
        'photo_id':pid(src['photo_url']),'source_photo_url':src['photo_url'],
        'source_profile_url':None,'local_file':src['local_reference'],
        'uploader':src['uploader'],'uploader_type':src['uploader_type'],
        'photo_label_date':src['photo_label_date'],'capture_date_label':src['capture_date_label'],
        'sha256':hashlib.sha256((ROOT/src['local_reference']).read_bytes()).hexdigest(),
        'duplicate_of':None,'previous_reference':True,'visually_reviewed':True,
        'categories':[key for key,value in cafe['categories'].items() if value['modelled']],
        'observation':cafe['summary'],'branch_status':'correct_place_previously_checked'})

for filename in ['bam_yeni_adaylar.json','diger_yeni_adaylar.json']:
    file=SOURCE/filename
    if not file.exists():continue
    for row in json.loads(file.read_text()):
        local=row.get('local_file')
        if not local or not (ROOT/local).is_file():continue
        ident=row.get('id') or Path(local).stem.replace('_ek_','-profile-')
        cafe_id=row.get('cafe_id') or ('bam' if ident.startswith('bam') else ident.split('-')[0])
        cafe=next((c for c in base['cafes'] if c['id']==cafe_id),None)
        if not cafe:raise ValueError(f'Unknown source cafe {cafe_id}: {ident}')
        photo_id=pid(row.get('source_photo_url')) or row.get('photo_id')
        digest=hashlib.sha256((ROOT/local).read_bytes()).hexdigest()
        duplicate=next((p for p in photos if (photo_id and p['photo_id']==photo_id) or p['sha256']==digest),None)
        explicit=row.get('duplicate_of')
        if explicit:
            duplicate=next((p for p in photos if p['id']==explicit),duplicate)
        observed=annotations.get(ident,{})
        photo={
            'id':ident,'cafe_id':cafe_id,'cafe_name':cafe['name'],'photo_id':photo_id,
            'source_photo_url':row.get('source_photo_url'),'source_profile_url':row.get('source_profile_url'),
            'local_file':local,'uploader':row.get('uploader') or cafe['source']['uploader'],
            'uploader_type':row.get('uploader_type') or cafe['source']['uploader_type'],
            'photo_label_date':month_date(row.get('photo_label_date')),'capture_date_label':month_date(row.get('capture_date_label')),
            'sha256':digest,'duplicate_of':duplicate['id'] if duplicate else explicit,
            'duplicate_reason':('same_photo_id' if duplicate and photo_id and duplicate['photo_id']==photo_id else 'same_image_content_or_verified_alias') if duplicate or explicit else None,
            'previous_reference':False,'visually_reviewed':bool(observed.get('visually_reviewed')),
            'categories':observed.get('categories',[]),'observation':observed.get('observation','Görsel inceleme notu henüz girilmedi.'),
            'branch_status':row.get('branch_confirmation') or row.get('branch_evidence','profile_place_group_checked'),
            'limits':observed.get('limits',[])}
        photos.append(photo)

unique=[p for p in photos if not p['duplicate_of']]
result={'schema_version':'1.0.0','updated_at':datetime.now(timezone.utc).isoformat(),
        'method':'İşletme kaydı → yükleyen katkı profili → yalnız hedef kafenin fotoğraf grubu → tekil Maps görüntüleyicisi',
        'scope':'Herkese açık ve bu oturumda erişilen kaynaklar; bütün Google Maps galerisinin eksiksiz dökümü olduğu iddia edilmez.',
        'counts':{'records':len(photos),'unique_images':len(unique),
                  'new_unique_images':sum(not p['previous_reference'] for p in unique),
                  'duplicates':sum(bool(p['duplicate_of']) for p in photos),
                  'unique_by_cafe':dict(Counter(p['cafe_id'] for p in unique)),
                  'new_unique_by_cafe':dict(Counter(p['cafe_id'] for p in unique if not p['previous_reference']))},
        'categories':base['categories'],'photos':photos}
for path in [SOURCE/'fotograf_arsivi.json',ROOT/'web/fotograf-arsivi.json']:
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
with (SOURCE/'fotograf_arsivi.csv').open('w',encoding='utf-8-sig',newline='') as f:
    fields=['id','cafe_id','photo_id','uploader','uploader_type','photo_label_date','capture_date_label',
            'previous_reference','duplicate_of','visually_reviewed','categories','observation','local_file','source_photo_url','source_profile_url','sha256']
    out=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');out.writeheader()
    for p in photos:out.writerow({**p,'categories':' | '.join(p['categories'])})
print(json.dumps(result['counts'],ensure_ascii=False))
