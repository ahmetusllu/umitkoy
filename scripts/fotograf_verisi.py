"""Record manually inspected Google Maps photographs and appearance-only assets."""
from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]
records={r['id']:r for r in json.loads((ROOT/'kaynaklar/google_maps/erisim_kaydi.json').read_text())}
categories={'giris':'Giriş','cephe':'Cephe','dekor':'Dekor','teras':'Teras','tezgah':'Tezgâh',
            'oturma':'Oturma','mobilya':'Mobilya','aydinlatma':'Aydınlatma'}

facts={
 'bam':{'name':'BAM Board Game Cafe','author':'Bam Board Game Cafe','uploader_type':'business',
        'photo_label_date':'2023-12','capture_date_label':'2023-12','model_file':'modeller/bam_gorsel.glb',
        'summary':'Ahşap masa yüzeyi, ahşap BAM harfleri, renkli oyun kutusu siluetleri ve cam kupalar.',
        'observations':{
          'mobilya':('partial','Damarları belirgin kahverengi masa üstü görünüyor; ayaklar ve tam kenarlar görünmüyor.'),
          'dekor':('observed','Ahşap BAM harfleri, dik oyun kutuları, masada kartlar ve iki cam kupa görünüyor.')},
        'missing':['Giriş ve cephenin tamamını gösteren fotoğraf bulunamadı.','Teras, oturma düzeni, tezgâh ve tavan aydınlatması bu fotoğrafta görünmüyor.','Masa ayakları ve gerçek ölçüleri bilinmiyor.']},
 'cups':{'name':'The Cups Coffee House Ümitköy','author':'The Cups Coffee House Ümitköy','uploader_type':'business',
        'photo_label_date':'2022-09','capture_date_label':'2022-08','model_file':'modeller/cups_gorsel.glb',
        'summary':'Açık renk cephe, siyah doğramalar, üç çizgili tente, kabartma yazı, duvar aplikleri ve yükseltilmiş ön sahanlık.',
        'observations':{
          'giris':('partial','Sağ alt siyah çerçeveli cam açıklık ve açık kanat, ön sahanlık ve kot farkı görünüyor; güncel müşteri ana girişi ve dünya koordinatı teyitsiz.'),
          'cephe':('observed','Krem-beyaz duvar, siyah geniş cam doğramalar, üst cam ve siyah-beyaz çizgili tenteler görünüyor.'),
          'teras':('partial','Dar yükseltilmiş ön sahanlık, alçak siyah ayırıcı ve sol çalı görülüyor; oturma mobilyası görünmüyor.'),
          'dekor':('observed','The Cups / Coffee House yazısı, çizgili tente saçakları ve siyah ayırıcı görülüyor.'),
          'aydinlatma':('observed','Duvar üzerinde küçük koyu oval aplikler görülüyor; güç, ışık rengi ve gerçek ölçü bilinmiyor.')},
        'missing':['Tezgâh, oturma alanı ve iç mobilya bu fotoğrafta görünmüyor.','2022 görünümünün güncelliği, ana giriş, eşik/basamak ve tabela ölçüleri teyit edilmeli.']},
 'bikavanoz':{'name':'Cafe Bi’Kavanoz','author':'Özge Köktürk','uploader_type':'customer',
        'photo_label_date':'2025-01','capture_date_label':'2025-01','model_file':'modeller/bikavanoz_gorsel.glb',
        'business_status':'Google Maps kaydı kalıcı olarak kapalı; model Ocak 2025 fotoğrafındaki tarihî görünümü temsil eder.',
        'summary':'Camlı bahçe bölümü, krem tavan kirişleri, küçük sıcak ışıklar, çiçek desenli sırtlı krem sandalyeler ve ahşap üstlü ayaklı masalar.',
        'observations':{
          'teras':('partial','Camla çevrili oturma bölümü ve dış bahçeye bakış görülüyor; tüm teras sınırı ve dış giriş bilinmiyor.'),
          'oturma':('observed','Yan yana ahşap masa yüzeyleri etrafında karşılıklı sandalyeler görülüyor; toplam masa/sandalye sayısı çıkarılmadı.'),
          'mobilya':('observed','Krem çerçeveli oval/kavisli çiçek desenli sırtlar, koyu yeşilimsi oturumlar, krem ayaklı ahşap masalar görülüyor.'),
          'aydinlatma':('observed','Krem tavan kirişleri boyunca küçük sıcak beyaz ışık başlıkları görülüyor.'),
          'dekor':('observed','Çiçek desenli kumaş, masa üzerinde ince yeşilimsi şerit ve camlı bahçe ilişkisi görülüyor.')},
        'missing':['Dış cephe, müşteri ana girişi ve tezgâh bu fotoğrafta görünmüyor.','Fotoğraf tarihîdir; aynı işletmenin şu an faal olduğu söylenemez.','Masa/sandalye ölçüleri ve aydınlatma ayrıntıları ek açı istiyor.']},
 'deluna':{'name':'DeLuna Cafe','author':'Gaye Yanar','uploader_type':'customer',
        'photo_label_date':'2026-11','capture_date_label':'2026-11','model_file':'modeller/deluna_gorsel.glb',
        'summary':'Camlı bahçe odası, desenli karo zemin, örgü sarkıtlar, gövde çevresinde yuvarlak ahşap oturma ve örgülü ahşap koltuklar.',
        'observations':{
          'giris':('partial','Arka cam bölmede kapı biçimli açıklıklar ve kulplar görülüyor. Bunların sokaktaki müşteri ana girişi olduğu bilinmiyor.'),
          'dekor':('observed','Desenli gri/kremsi karo, ağaç gövdesi çevresinde yuvarlak ahşap eleman ve sarı ışık halkası görülüyor; bitki türü belirsiz.'),
          'teras':('partial','Koyu metal çerçeveli camlı bahçe hacmi ve üst kirişler görülüyor; tüm parsel/teras çevresi bilinmiyor.'),
          'oturma':('observed','Ön planda alçak ahşap koltuklar ve yuvarlak sehpa, sağ/arkada açık renk döşemeli oturma grupları görülüyor.'),
          'mobilya':('observed','Ahşap kolluklu örgü yüzeyli koltuklar, açık renk minderler, yuvarlak ahşap sehpa ve açık renk yuvarlak masa yüzeyleri görülüyor.'),
          'aydinlatma':('observed','Sıcak ışık veren örgü/hasır kubbemsi sarkıtlar ve ahşap halka içindeki sarı ışık görülüyor.')},
        'missing':['Tezgâh ve dış cephe bu fotoğrafta görünmüyor.','Cam açıklığın ana müşteri girişiyle ilişkisi ve gerçek dünya kapı noktası bilinmiyor.','Koltuk arka/yan detayları, lamba çapı, duvar/zemin ölçüleri ve tüm oda çevresi bilinmiyor.']}
}

catalog={'schema_version':'1.0.0','updated_at':datetime.now(timezone.utc).isoformat(),
 'source_kind':'Google Maps individual public photographs visually inspected',
 'user_instruction':'Kullanıcı son talimatıyla Google Maps fotoğraflarının model görsel referansı olmasını istedi.',
 'metric_calibrated':False,'unit_scale_to_metres':None,'world_transform':None,
 'model_scope':'Ölçeksiz görsel varlıklar ve görünen ilişkiler; gerçek ölçülü kat planı veya harita yerleşimi değildir.',
 'source_photos_embedded_in_model_textures':False,
 'licence_note':'Google fotoğraflarına açık lisans atanmadı. Atıf ve tarih tutulur; kaynak fotoğrafları model dokusu yapılmadı.',
 'categories':categories,'cafes':[]}

for ident in ['deluna','cups','bikavanoz','bam']:
    fact=facts[ident];record=records[ident];photo_path=ROOT/f'kaynaklar/google_maps/{ident}_referans.jpg'
    source={'id':f'gm-photo-{ident}-01','provider':'Google Maps','photo_url':record['photo_url'],
            'place_url':record['place_url'],'local_reference':str(photo_path.relative_to(ROOT)),
            'sha256':hashlib.sha256(photo_path.read_bytes()).hexdigest(),
            'uploader':fact['author'],'uploader_type':fact['uploader_type'],
            'photo_label_date':fact['photo_label_date'],'capture_date_label':fact['capture_date_label'],
            'rights_status':'not_open_licensed_no_reuse_permission_asserted',
            'inspection_status':'visually_inspected','source_coverage':'one_public_cover_photo_not_entire_gallery'}
    statuses={}
    for category,label in categories.items():
        if category in fact['observations']:
            state,description=fact['observations'][category]
            statuses[category]={'status':state,'modelled':True,'description':description,
                                'source_ids':[source['id']],'real_dimensions_m':None}
        else:
            statuses[category]={'status':'not_visible','modelled':False,
                                'description':'İncelenen fotoğrafta görünmüyor; geometri üretilmedi.',
                                'source_ids':[],'real_dimensions_m':None}
    catalog['cafes'].append({'id':ident,'name':fact['name'],'summary':fact['summary'],
                            'business_status':fact.get('business_status','Google Maps kaydı incelendi; güncel saha teyidi yok.'),
                            'source':source,'categories':statuses,'missing':fact['missing'],
                            'asset_file':fact['model_file'],'asset_scale_status':'uncalibrated_nominal_preview_units',
                            'measured_area_m2':None,'world_transform':None})

def write(path,value):
    (ROOT/path).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
write('kaynaklar/google_maps/gozlemler.json',catalog)
write('krokiler/fotograf_tabanli_modeller.json',catalog)
write('web/modeller.json',catalog)

path=ROOT/'kaynaklar/kafe_adaylari.json'
candidates=json.loads(path.read_text())
for cafe in candidates:
    item=next((a for a in catalog['cafes'] if a['id']==cafe['id']),None)
    if item is None:
        continue
    cafe['photos_url']=item['source']['photo_url']
    cafe['photos_status']='tekil_google_maps_fotografi_incelendi_olceksiz_model'
    cafe['photo_source_ids']=[item['source']['id']]
    cafe['photo_appearance_asset']=item['asset_file']
    cafe['reference_status']={k:('foto_incelendi_olceksiz_model_'+v['status'] if v['modelled'] else 'incelenen_fotografta_gorunmuyor') for k,v in item['categories'].items()}
    cafe['missing_shots']=item['missing']+['En az bir yatay referans uzunluğu ve kapıya bağlı ölçü zinciri gerekli; hiçbir model fotoğraftan metre ölçeğine kalibre edilmedi.']
    cafe['notes']=item['summary']+' '+item['business_status']+' Tekil Maps fotoğrafı incelendi; tüm kullanıcı galerisi taranmadı. Ölçeksiz model haritaya yerleştirilmedi; gerçek kapı bilinmiyor. Fotoğraf 3D dokuya gömülmedi.'
    if not any(s['url']==item['source']['photo_url'] for s in cafe['sources']):
        cafe['sources'].append({'url':item['source']['photo_url'],'title':f'Google Maps fotoğrafı — {item["source"]["uploader"]}',
                                'claim':item['summary']+' Fotoğraf tarihi '+item['source']['photo_label_date']+'.'})
    if cafe['id']=='bikavanoz':
        cafe['business_status']='google_maps_permanently_closed_not_field_verified'
        cafe['membership_status']='historical_google_maps_permanently_closed'
write('kaynaklar/kafe_adaylari.json',candidates)

with (ROOT/'krokiler/fotograf_obje_envanteri.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f);out.writerow(['kafe_id','kategori','durum','model_hazir','gozlem','foto_id','yukleyen','foto_tarihi','olcek_durumu','gercek_boyut_m','dunya_konumu'])
    for cafe in catalog['cafes']:
        for cat,details in cafe['categories'].items():
            out.writerow([cafe['id'],cat,details['status'],details['modelled'],details['description'],'|'.join(details['source_ids']),cafe['source']['uploader'],cafe['source']['photo_label_date'],'olceksiz',None,None])
print(json.dumps({'photos':len(catalog['cafes']),'customer_photos':sum(c['source']['uploader_type']=='customer' for c in catalog['cafes']),
                  'modelled_categories':sum(d['modelled'] for c in catalog['cafes'] for d in c['categories'].values()),
                  'not_visible_categories':sum(not d['modelled'] for c in catalog['cafes'] for d in c['categories'].values())},ensure_ascii=False))
