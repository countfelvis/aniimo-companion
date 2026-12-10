"""Exercise the compact in-progress card and the setup-draft banner on phones."""
import os, threading
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright, expect
from urllib.parse import urlsplit
root=Path(__file__).resolve().parents[1]
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def translate_path(self,path):
  q=urlsplit(path).path.removeprefix('/')
  return str(root/(q or 'index.html'))
server=ThreadingHTTPServer(('127.0.0.1',0),H)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
engine=os.environ.get('ANIIMO_TEST_ENGINE','chromium')
chromium=os.environ.get('ANIIMO_CHROMIUM_PATH')
with sync_playwright() as p:
 browser=getattr(p,engine).launch(**({'executable_path':chromium} if engine=='chromium' and chromium else {}))
 page=browser.new_page(viewport={'width':390,'height':844},service_workers='block',has_touch=True,is_mobile=engine=='webkit')
 page.set_default_timeout(30000)
 page.route('**/*',lambda r:r.continue_() if r.request.url.startswith((url,'blob:','data:')) else r.abort())
 page.goto(url,wait_until='commit',timeout=90000)
 page.wait_for_function("document.querySelector('#creatures article')&&typeof rc485Write==='function'",timeout=90000)
 page.evaluate("""()=>{exploreWithoutSetup();closeDialog();rc485Write('equipment');const c=data.creatures.find(c=>c.name==='Inferlupa');c.caught=true;setCollectionLayout('large')}""")
 banner=page.locator('#catchOnboarding')
 expect(banner).to_contain_text('Equipment · Progress saved')
 expect(banner.locator('button.primary')).to_be_visible(timeout=20000)
 card=page.locator('#creatures article[data-species=Inferlupa]')
 expect(card).to_have_attribute('data-state','progress')
 checklist=card.get_by_text('Checklist',exact=True)
 expect(checklist).to_be_visible(timeout=20000)
 expect(card.locator('.showcase-setup-list')).not_to_be_visible(timeout=20000)
 print('390px banner/card heights (CSS px)',banner.bounding_box()['height'],card.bounding_box()['height'],flush=True)
 assert banner.bounding_box()['height']<=75
 assert card.bounding_box()['height']<=365
 checklist.click()
 expect(card.locator('.showcase-setup-list')).to_be_visible(timeout=20000)
 checklist.click()
 card.get_by_role('button',name='Skills for Inferlupa').click()
 expect(card.locator('.showcase-move-panel')).to_be_visible(timeout=20000)
 banner.locator('button.primary').click()
 expect(page.locator('#itemWizardQuantityForm')).to_be_visible(timeout=20000)
 page.evaluate("""()=>{closeDialog();setCollectionLayout('cards')}""")
 for name in ('Cornet','Glacy'):
  c=page.locator(f'#creatures article[data-species={name}]')
  expect(c.locator('.art-window img')).to_be_visible(timeout=20000)
  style=c.locator('.art-window img').evaluate("e=>{const s=getComputedStyle(e);return [s.translate,s.scale,s.paddingTop]}")
  print(name,style,flush=True)
  assert (style[0]=='0px 5%' if name=='Cornet' else style[1]=='1.1')
 page.set_viewport_size({'width':320,'height':680})
 page.evaluate("""()=>{setCollectionLayout('large')}""")
 assert banner.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
 assert card.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
 print(engine,'layout, setup resume, checklists, skills and portrait framing passed',flush=True)
 browser.close()
