"""Verify the Google Maps photo archive web view and data integrity."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
from datetime import datetime, timezone
import json

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{server.server_port}'
archive = json.loads((ROOT / 'web/fotograf-arsivi.json').read_text())
checks = []
errors = []
requests = []
bad_responses = []

def check(name, condition, details=None):
    checks.append({'name': name, 'passed': bool(condition), 'details': details})

try:
    check('all_records_visually_reviewed', all(p['visually_reviewed'] for p in archive['photos']),
          {'total': len(archive['photos']), 'reviewed': sum(p['visually_reviewed'] for p in archive['photos'])})
    check('all_unique_images_have_categories',
          all(len(p['categories']) > 0 for p in archive['photos'] if not p['duplicate_of']),
          {'unique': archive['counts']['unique_images']})

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
        page = browser.new_page(viewport={'width': 1440, 'height': 1000})
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.on('console', lambda msg: errors.append(msg.text) if msg.type == 'error' else None)
        page.on('request', lambda req: requests.append(req.url))
        page.on('response', lambda res: bad_responses.append({'url': res.url, 'status': res.status}) if res.status >= 400 else None)

        page.goto(base + '/web/fotograf-arsivi.html', wait_until='networkidle')
        page.wait_for_function('window.__photoArchive?.ready')

        unique_count = archive['counts']['unique_images']
        total_count = archive['counts']['records']
        check('initial_unique_cards_rendered', page.locator('.card').count() == unique_count,
              {'rendered': page.locator('.card').count(), 'expected': unique_count})

        loaded_images = page.evaluate('''async () => {
            const imgs = [...document.querySelectorAll('.card img')];
            await Promise.all(imgs.map(img => img.complete ? Promise.resolve() : new Promise(r => { img.onload = r; img.onerror = r; })));
            return imgs.map(img => ({ src: img.getAttribute('src'), ok: img.complete && img.naturalWidth > 0 }));
        }''')
        check('all_unique_images_loaded', len(loaded_images) == unique_count and all(i['ok'] for i in loaded_images),
              {'failed': [i for i in loaded_images if not i['ok']]})

        page.screenshot(path=str(ROOT / 'dogrulama/arsiv.png'))

        page.select_option('#cafe', 'bam')
        bam_unique = archive['counts']['unique_by_cafe']['bam']
        check('cafe_filter_bam', page.locator('.card').count() == bam_unique,
              {'rendered': page.locator('.card').count(), 'expected': bam_unique})

        page.select_option('#cafe', 'all')
        page.select_option('#category', 'tezgah')
        tezgah_count = sum(1 for ph in archive['photos'] if not ph['duplicate_of'] and 'tezgah' in ph['categories'])
        check('category_filter_tezgah', page.locator('.card').count() == tezgah_count,
              {'rendered': page.locator('.card').count(), 'expected': tezgah_count})

        page.select_option('#category', 'all')
        page.check('#show-duplicates')
        check('show_duplicates_toggle', page.locator('.card').count() == total_count,
              {'rendered': page.locator('.card').count(), 'expected': total_count})

        page.uncheck('#show-duplicates')
        page.locator('.card .image-button').first.click()
        check('modal_opens_on_click', page.evaluate('document.getElementById("viewer").open === true'))
        page.locator('#close').click()
        check('modal_closes_on_button', page.evaluate('document.getElementById("viewer").open === false'))

        page.set_viewport_size({'width': 390, 'height': 844})
        page.wait_for_timeout(200)
        check('mobile_archive_no_horizontal_overflow',
              page.evaluate('document.documentElement.scrollWidth <= innerWidth'),
              page.evaluate('({width: innerWidth, scroll: document.documentElement.scrollWidth})'))
        page.screenshot(path=str(ROOT / 'dogrulama/arsiv_mobil.png'))

        check('no_archive_javascript_errors', not errors, errors)
        check('all_archive_resources_loaded', not bad_responses, bad_responses)
        check('no_external_network_needed_for_archive',
              all(u.startswith(base) for u in requests),
              [u for u in requests if not u.startswith(base)])

        version = browser.version
        browser.close()
finally:
    server.shutdown()

report = {
    'checked_at': datetime.now(timezone.utc).isoformat(),
    'browser': 'Chromium ' + version,
    'passed': all(c['passed'] for c in checks),
    'checks_count': len(checks),
    'checks': checks,
}
(ROOT / 'dogrulama/fotograf_arsivi.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
for c in checks:
    print(('PASS' if c['passed'] else 'FAIL'), c['name'], json.dumps(c['details'], ensure_ascii=False))
raise SystemExit(0 if report['passed'] else 1)
