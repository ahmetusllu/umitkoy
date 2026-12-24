"""Exercise the real WebGL viewer and the design-only walking path in Chromium."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
from datetime import datetime, timezone
import json
import os

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
checks=[]
errors=[]
requests=[]
bad_responses=[]
def check(name,passed,details=None):
    checks.append({'name':name,'passed':bool(passed),'details':details})

try:
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.on('console',lambda message:errors.append(message.text) if message.type=='error' else None)
        page.on('request',lambda request:requests.append(request.url))
        page.on('response',lambda response:bad_responses.append({'url':response.url,'status':response.status}) if response.status>=400 else None)
        page.goto(base+'/web/',wait_until='networkidle')
        page.wait_for_function('window.__atlas && window.__atlas.ready')
        page.wait_for_function('window.__atlas.getRenderInfo().triangles > 0')
        check('webgl_scene_rendered',page.evaluate('window.__atlas.getRenderInfo().triangles > 0'),page.evaluate('window.__atlas.getRenderInfo()'))
        check('correct_3d_building_count',page.evaluate('window.__atlas.sceneData.buildings.length')==9)
        check('pilot_label_marks_poi_not_door','kapı konumu değil' in page.locator('#callout').inner_text())
        check('four_additional_candidate_cards',page.locator('.candidate').count()==4,page.locator('.candidate').count())
        photo_links=page.locator('a').evaluate_all('(a)=>a.filter(x=>x.textContent.includes("Tekil fotoğraf")).map(x=>x.href)')
        check('four_inspected_google_photos_are_direct_links',len(photo_links)==4 and all('!3m8!1e2' in u for u in photo_links),len(photo_links))
        page.screenshot(path=str(ROOT/'dogrulama/onizleme.png'),full_page=True)

        page.locator('#design').uncheck()
        check('hiding_assumptions_disables_walk',page.locator('#walk').is_disabled() and not page.evaluate('window.__atlas.getState().showDesign'))
        page.locator('#design').check()
        page.locator('#viewplan').click()
        check('plan_tab_displays_metric_svg',page.locator('#plan').is_visible() and page.evaluate('document.querySelector("#plan img").naturalWidth')==1400)
        page.screenshot(path=str(ROOT/'dogrulama/plan.png'),full_page=True)
        page.locator('#view3d').click()
        page.locator('#walk').click()
        check('walk_starts_at_designed_station',page.evaluate('window.__atlas.getState().mode')=='walk')
        page.keyboard.down('KeyW')
        page.wait_for_function('window.__atlas.getState().progress > 0.3')
        page.keyboard.up('KeyW')
        check('keyboard_advances_walk',page.evaluate('window.__atlas.getState().progress')>.3,page.evaluate('window.__atlas.getState().progress'))
        samples=page.evaluate('''()=>{
          const a=window.__atlas; const total=a.getState().routeLength; let collisions=0;
          for(let i=0;i<=200;i++)if(a.collision(a.routeAt(total*i/200)))collisions++;
          return {samples:201,collisions,total};
        }''')
        check('browser_201_capsule_positions_clear',samples['collisions']==0,samples)
        page.evaluate('window.__atlas.setProgress(window.__atlas.getState().routeLength)')
        page.wait_for_function('!document.getElementById("walk-end").hidden')
        check('walk_stops_with_missing_real_door_notice',page.locator('#walk-end').is_visible() and 'Gerçek kapı' in page.locator('#walk-end').inner_text())
        check('actual_interior_route_still_unverified',page.evaluate('window.__atlas.sceneData.route.continuous_street_to_interior_verified') is False)
        page.screenshot(path=str(ROOT/'dogrulama/yuruyus.png'),full_page=True)
        page.keyboard.down('KeyW')
        page.wait_for_timeout(200)
        page.keyboard.up('KeyW')
        state=page.evaluate('window.__atlas.getState()')
        check('walk_cannot_continue_through_unknown_door',abs(state['progress']-state['routeLength'])<.00001,state)
        page.locator('#walk-exit').click()
        check('walk_exit_restores_overview',page.evaluate('window.__atlas.getState().mode')=='overview')

        page.set_viewport_size({'width':390,'height':844})
        page.wait_for_timeout(300)
        check('mobile_no_horizontal_overflow',page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'),page.evaluate('({width:innerWidth,scroll:document.documentElement.scrollWidth})'))
        page.screenshot(path=str(ROOT/'dogrulama/mobil.png'),full_page=True)
        check('no_javascript_or_console_errors',not errors,errors)
        check('all_local_resources_loaded',not bad_responses,bad_responses)
        external=[u for u in requests if not u.startswith(base)]
        check('no_external_media_or_cdn_requests',not external,external)
        browser_version=browser.version
        browser.close()
finally:
    server.shutdown()

result={'checked_at':datetime.now(timezone.utc).isoformat(),'browser':'Chromium '+browser_version,
        'renderer':'WebGL2 via SwiftShader, headless functional check; no hardware performance claim',
        'passed':all(c['passed'] for c in checks),'checks_count':len(checks),'checks':checks,
        'field_verified':False,'real_door_to_interior_route_verified':False}
(ROOT/'dogrulama/tarayici.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
for c in checks:print(('PASS' if c['passed'] else 'FAIL'),c['name'],json.dumps(c['details'],ensure_ascii=False))
raise SystemExit(0 if result['passed'] else 1)
