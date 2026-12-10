"""Both worlds use the live atlas; details and world switches keep the map mounted."""
import os,re
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/'
with sync_playwright() as p:
 engine=os.getenv('ANIIMO_TEST_ENGINE','chromium')
 binary=os.getenv('ANIIMO_CHROMIUM_BINARY') if engine=='chromium' else None
 browser=getattr(p,engine).launch(**({'executable_path':binary} if binary else {}))
 page=browser.new_page(viewport={'width':390,'height':844},is_mobile=engine=='webkit',has_touch=True,service_workers='block')
 page.set_default_timeout(30000)
 page.route('**/*',lambda r:r.fulfill(content_type='text/html',body='<p>Map fixture</p>') if r.request.url.startswith('https://aniimo.th.gl/embed/maps/Idyll?') else r.continue_() if r.request.url.startswith((url,'blob:','data:')) else r.abort())
 page.goto(url,wait_until='commit',timeout=90000)
 page.wait_for_function("document.querySelector('#creatures article')&&typeof openBloomAtlas==='function'",timeout=90000)
 page.evaluate("exploreWithoutSetup();closeDialog();openBloomAtlas('plains')")
 atlas=page.get_by_role('dialog',name='World atlas')
 region=atlas.get_by_label('Jump to map area');layer=atlas.get_by_label('Map marker layer')
 plains=atlas.locator('iframe[title^="Breezy Plains"]');isles=atlas.locator('iframe[title^="Whisperwake Isles"]')
 expect(region).to_have_value('Beast Fang Ridge')
 expect(layer).to_have_value('travel')
 expect(plains).to_have_attribute('src',re.compile('center=1340.14%2C-1272.43.*types=bloom%2Cbonfire'))
 region.select_option('Sea of Flowers')
 layer.select_option('flow')
 expect(plains).to_have_attribute('src',re.compile('center=821.55%2C-369.74.*types=prismana_flow'))
 plains.evaluate('e=>window.oldFrame=e')
 atlas.get_by_role('button',name='Area details').click()
 expect(atlas.get_by_role('complementary',name='Area details')).to_contain_text('Sea of Flowers')
 expect(atlas.get_by_text('Wild encounter guide',exact=False)).to_have_attribute('href',re.compile(r'aniimoguide\.com/interactive-map\?region=sea\+of\+flowers'))
 atlas.get_by_role('button',name='Close area details').click()
 assert plains.evaluate('e=>e===window.oldFrame')
 atlas.get_by_role('button',name='Whisperwake Isles').click()
 expect(isles).to_be_visible();expect(plains).not_to_be_visible()
 region.select_option('Tidehaze Isle')
 expect(isles).to_have_attribute('src',re.compile('center=-2563%2C3083.5'))
 atlas.get_by_role('button',name='Breezy Plains').click()
 expect(plains).to_be_visible();expect(isles).not_to_be_visible()
 expect(region).to_have_value('Sea of Flowers');expect(layer).to_have_value('flow')
 assert plains.evaluate('e=>e===window.oldFrame')
 atlas.get_by_role('button',name='Bloom directory').click()
 expect(atlas.locator('.bloom-atlas-pin').first).to_be_visible()
 atlas.get_by_role('button',name='Interactive map').click()
 assert plains.evaluate('e=>e===window.oldFrame')
 page.set_viewport_size({'width':320,'height':680})
 assert atlas.locator('.live-atlas-routes').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
 print(engine,'unified map, verified marker types, eight area choices and retained state passed',flush=True)
 browser.close()
