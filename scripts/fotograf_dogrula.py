"""Render all photo appearance assets, test categories, and export real GLB files."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
from datetime import datetime, timezone
import hashlib
import json
import struct

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*_):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
catalog=json.loads((ROOT/'web/modeller.json').read_text())
checks=[];errors=[];requests=[];bad_responses=[];exports=[]
def check(name,condition,details=None):
    checks.append({'name':name,'passed':bool(condition),'details':details})

def inspect_glb(path):
    data=path.read_bytes();magic,version,total=struct.unpack_from('<4sII',data)
    assert magic==b'glTF' and version==2 and total==len(data)
    chunk_len,chunk_type=struct.unpack_from('<I4s',data,12)
    assert chunk_type==b'JSON'
    doc=json.loads(data[20:20+chunk_len].decode('utf-8'))
    assert doc.get('meshes') and doc.get('buffers')
    assert all('uri' not in b for b in doc['buffers'])
    assert all('uri' not in image for image in doc.get('images',[]))
    root=next(n for n in doc['nodes'] if n.get('extras',{}).get('metric_calibrated') is False)
    assert root['extras']['world_transform'] is None
    assert root['extras']['interior_area_m2'] is None
    assert root['extras']['source']['provider']=='Google Maps'
    assert root['extras']['source']['photo_url'].startswith('https://www.google.com/maps/')
    for accessor in doc.get('accessors',[]):
        assert accessor['count']>0
        for field in ['min','max']:
            assert all(isinstance(x,(int,float)) and abs(x)<1e8 for x in accessor.get(field,[]))
    return {'file':str(path.relative_to(ROOT)),'bytes':len(data),'meshes':len(doc['meshes']),
            'source_id':root['extras']['source_id'],'source_uploader':root['extras']['source']['uploader'],
            'sha256':hashlib.sha256(data).hexdigest(),'metric_calibrated':False}

try:
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.on('console',lambda message:errors.append(message.text) if message.type=='error' else None)
        page.on('request',lambda request:requests.append(request.url))
        page.on('response',lambda response:bad_responses.append({'url':response.url,'status':response.status}) if response.status>=400 else None)
        page.goto(base+'/web/model-inceleme.html',wait_until='networkidle')
        page.wait_for_function('window.__photoModels?.ready')
        for cafe in catalog['cafes']:
            ident=cafe['id'];page.select_option('#cafe',ident);page.wait_for_timeout(200)
            page.wait_for_function('window.__photoModels.getInfo().triangles>0')
            page.wait_for_function('document.getElementById("source-photo").complete && document.getElementById("source-photo").naturalWidth>400')
            check(ident+'_actual_meshes_rendered',page.evaluate('__photoModels.getMeshes()')>0,page.evaluate('__photoModels.getInfo()'))
            check(ident+'_uploader_displayed',page.locator('#photo-author').inner_text()==cafe['source']['uploader'])
            check(ident+'_uncalibrated_world_position_null',page.evaluate('__photoModels.getState().metric_calibrated===false && __photoModels.getState().world_transform===null'))
            check(ident+'_eight_categories',page.locator('.category').count()==8)
            for category,detail in cafe['categories'].items():
                page.locator(f'[data-category="{category}"]').click()
                state=page.evaluate('({meshes:__photoModels.getMeshes(),hidden:document.getElementById("unseen").hidden})')
                expected=detail['modelled']
                check(ident+'_'+category+'_geometry_matches_evidence',(state['meshes']>0 and state['hidden']) if expected else (state['meshes']==0 and not state['hidden']),state)
                isolated=page.evaluate('''key=>__photoModels.getRoot().children.filter(o=>o.visible).every(o=>o.userData.category===key || o.userData.categories?.includes(key))''',category)
                check(ident+'_'+category+'_only_selected_category_visible',isolated)
            page.locator('#all').click();page.wait_for_timeout(250)
            page.screenshot(path=str(ROOT/f'dogrulama/model_{ident}.png'))
            with page.expect_download(timeout=60000) as download:
                page.locator('#download').click()
            downloaded=download.value;downloaded.save_as(ROOT/cafe['asset_file'])
            check(ident+'_glb_downloaded',downloaded.failure() is None)
            try:
                result=inspect_glb(ROOT/cafe['asset_file']);exports.append(result)
                check(ident+'_glb_structure_and_provenance',True,result)
            except Exception as e:check(ident+'_glb_structure_and_provenance',False,str(e))
            source_path=ROOT/cafe['source']['local_reference']
            check(ident+'_source_hash',hashlib.sha256(source_path.read_bytes()).hexdigest()==cafe['source']['sha256'])
        page.select_option('#cafe','bikavanoz')
        check('closed_business_is_explicitly_historical','kalıcı olarak kapalı' in page.locator('#business-note').inner_text())
        page.select_option('#cafe','deluna')
        page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(350)
        check('mobile_model_view_no_horizontal_overflow',page.evaluate('document.documentElement.scrollWidth<=innerWidth'),page.evaluate('({width:innerWidth,scroll:document.documentElement.scrollWidth})'))
        page.screenshot(path=str(ROOT/'dogrulama/model_mobil.png'),full_page=True)
        check('no_photo_view_javascript_errors',not errors,errors)
        check('all_photo_view_resources_loaded',not bad_responses,bad_responses)
        check('no_external_network_needed_for_photo_models',all(u.startswith(base) or u.startswith('blob:') for u in requests),[u for u in requests if not u.startswith(base) and not u.startswith('blob:')])
        check('two_customer_and_two_business_photos',sum(c['source']['uploader_type']=='customer' for c in catalog['cafes'])==2 and len(catalog['cafes'])==4)
        check('no_counter_invented',all(not c['categories']['tezgah']['modelled'] for c in catalog['cafes']))
        version=browser.version;browser.close()
finally:server.shutdown()

report={'checked_at':datetime.now(timezone.utc).isoformat(),'browser':'Chromium '+version,
        'passed':all(c['passed'] for c in checks),'checks_count':len(checks),'checks':checks,
        'exports':exports,'metric_calibrated':False,'real_entrance_route_verified':False}
(ROOT/'dogrulama/fotograf_modelleri.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
for c in checks:print(('PASS' if c['passed'] else 'FAIL'),c['name'],json.dumps(c['details'],ensure_ascii=False))
raise SystemExit(0 if report['passed'] else 1)
