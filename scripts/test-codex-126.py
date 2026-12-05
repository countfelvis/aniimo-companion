from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
import threading,os
from playwright.sync_api import sync_playwright
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(Path.cwd())))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as p:
 for width,height,engine in [(390,844,p.webkit),(1440,900,p.chromium)]:
  if os.getenv('ANIIMO_TEST_ENGINE') and os.getenv('ANIIMO_TEST_ENGINE')!=engine.name:continue
  browser=engine.launch()
  page=browser.new_page(viewport={'width':width,'height':height},has_touch=width<750,service_workers='block')
  page.set_default_timeout(120000)
  errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) or r.request.url.startswith(('data:','blob:')) else r.abort())
  page.goto(url,wait_until='commit',timeout=90000)
  page.wait_for_function("typeof window.aniimoBatchScanner?.appearanceMatch==='function' && document.querySelector('#creatures .creature')",timeout=90000)
  assert page.evaluate("()=>{const a=aniimoBatchScanner,c=data.creatures.find(c=>c.name==='Scorchhowl');return a.appearanceMatch('Sparkling Type VII',c)==='VII'&&a.appearanceMatch('Sparkling Type 7',c)==='VII'&&!a.appearanceMatch('Sparkling Type I Sparkling Type II',c)&&!a.appearanceMatch('Type VII',c)&&!a.appearanceMatch('Sparkling Umbral',c)&&a.personalityMatch('Personality: ESTJ',c)==='ESTJ'&&!a.personalityMatch('ESTJ',c)}")
  assert page.evaluate("aniimoBatchScanner.identify('Scorchhowl Prismana Sparkling Type VII').target==='Scorchhowl'")
  page.evaluate("""()=>{closeDialog();window.__before=JSON.stringify(data);window.__calls=0;scanAniimoScreenshot=async(img,progress,{session})=>{session.worker||={terminate:async()=>{}};return ++window.__calls===1?{identity:'Scorchhowl Prismana Sparkling Type VII',values:[5,5,5,5,5,5],bonus:[0,0,0,0,0,0],level:60,stars:2,spent:0,cp:2229,arcs:[]}:{kind:'profile',identity:'Scorchhowl Prismana Personality: ESTJ'};};openAniimoBatchScanner()}""")
  files=list(Path('assets/artwork').glob('*.webp'))[:2]
  d=page.locator('#batchScannerDialog')
  d.locator('[data-batch-files]').set_input_files([{'name':'first.webp','mimeType':'image/webp','buffer':files[0].read_bytes()},{'name':'second.webp','mimeType':'image/webp','buffer':files[1].read_bytes()}])
  d.locator('[data-batch-files]').set_input_files({'name':'duplicate.webp','mimeType':'image/webp','buffer':files[0].read_bytes()})
  assert d.locator('.batch-row').count()==3
  d.locator('[data-batch-start]').click()
  page.wait_for_function("document.querySelectorAll('#batchScannerDialog .batch-confirm input').length===2",timeout=90000)
  page.wait_for_function("document.querySelector('#batchScannerDialog [data-batch-status]').textContent.includes('Scan complete')",timeout=90000)
  assert d.locator('.batch-row').filter(has_text='Duplicate screenshot').count()==1,(d.locator('.batch-row').all_inner_texts(),page.evaluate('window.__calls'))
  assert page.evaluate('window.__calls===2')
  assert d.locator('select[aria-label="Appearance"]').first.input_value()=='VII'
  assert d.locator('select[aria-label="Personality"]').last.input_value()=='ESTJ'
  assert d.locator('.batch-look-preview img').count()==1
  assert page.evaluate("JSON.stringify(data)===window.__before")
  d.locator('.batch-confirm input').first.check()
  d.locator('.batch-confirm input').last.check()
  assert d.locator('[data-batch-apply]').is_enabled()
  d.locator('[data-batch-apply]').click()
  assert page.evaluate("()=>{const c=data.creatures.find(c=>c.name==='Scorchhowl');return c.appearance.variant==='VII'&&c.appearance.unlocked.includes('VII')&&c.appearance.unlocked.includes('Basic')&&c.personality==='ESTJ'&&data.builds.Scorchhowl.cp===2229&&rc392Persisted()}")
  d.locator('[data-batch-undo]').click()
  assert page.evaluate("JSON.stringify(data)===window.__before&&rc392Persisted()")
  assert d.locator('.batch-confirm input').count()==2
  assert not errors,errors
  print(f'PASS {engine.name} {width}x{height}: appearance parsing, personality, complementary import, no draft writes, preserved unlocked looks and guarded undo')
  browser.close()
server.shutdown()
