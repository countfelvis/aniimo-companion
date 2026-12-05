from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
import threading
from playwright.sync_api import sync_playwright
class QuietHandler(SimpleHTTPRequestHandler):
 def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(Path.cwd())))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as p:
 for width,height,engine in [(390,844,p.webkit),(1440,900,p.chromium)]:
  browser=engine.launch()
  page=browser.new_page(viewport={'width':width,'height':height},has_touch=width<750)
  errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) or r.request.url.startswith('data:') else r.abort())
  page.goto(url,wait_until='domcontentloaded',timeout=90000)
  page.wait_for_function("typeof openPathfinder==='function' && document.querySelector('#creatures .creature')",timeout=90000)
  page.evaluate("closeDialog();window.__beforePF=JSON.stringify(data);openPathfinder()")
  d=page.locator('#pathfinderDialog')
  assert d.is_visible()
  assert d.locator('.pf-metric').count()==3
  assert d.locator('.pf-row').count()>=2
  assert page.evaluate("JSON.stringify(data)===window.__beforePF")
  assert page.evaluate("pathfinderAtlasRows().filter(r=>r.kind==='bloom').length===36")
  assert page.evaluate("Object.keys(ANIIMO_PORTRAITS_HD).length===154")
  assert page.evaluate("Object.values(ANIIMO_PORTRAITS_HD).every(x=>x.startsWith('assets/portraits-hd/'))")
  assert page.evaluate("pathfinderAtlasRows().filter(r=>r.kind==='wild').some(r=>r.title.includes('Thornblade'))")
  assert page.evaluate("pathfinderAtlasRows().some(r=>r.kind==='alpha'&&r.title==='Alpha Minespine'&&r.world==='plains')")
  assert page.evaluate("pathfinderAtlasRows().some(r=>r.kind==='gear'&&r.title==='Auspicious Bell')")
  assert page.evaluate("[...document.querySelectorAll('#pathfinderDialog .pf-row-copy strong')].filter(n=>n.textContent.startsWith('Hunt ')).every(n=>pathfinderAtlasRows().some(r=>r.kind==='hunt'&&['active','permanent'].includes(r.status)&&'Hunt '+r.title===n.textContent))")
  d.locator('[data-pf-tab=atlas]').click()
  d.locator('input[type=search]').fill('Beast Fang Ridge')
  d.locator('select[aria-label="Location type"]').select_option('bloom')
  assert d.locator('.pf-row').count()==2
  d.locator('.pf-row').filter(has_text='Beast Fang Ridge').first.click()
  page.locator('#bloomAtlasDialog').wait_for(state='visible')
  page.locator('#bloomAtlasDialog .bloom-discovered').click()
  page.locator('#bloomAtlasDialog header button').click()
  page.wait_for_function("!document.getElementById('bloomAtlasDialog')")
  page.wait_for_function("!document.getElementById('pathfinderDialog')")
  page.evaluate("openPathfinder()")
  assert d.locator('.pf-metric').nth(1).inner_text().startswith('1/36')
  d.locator('[data-pf-tab=atlas]').click()
  d.locator('select[aria-label="Objective filter"]').select_option('weather')
  assert d.locator('.pf-row').count()>0
  d.locator('input[type=search]').fill('nothing matches this')
  assert d.locator('.pf-empty').is_visible()
  page.evaluate("document.documentElement.dataset.aniimoTheme='light'")
  assert d.evaluate("(e)=>e.scrollWidth<=e.clientWidth+2")
  d.locator('header button').click()
  assert not errors,errors
  print(f'PASS {engine.name} {width}x{height}: journal, atlas, filters, linked Bloom activation, light layout and read-only state')
  browser.close()
server.shutdown()
