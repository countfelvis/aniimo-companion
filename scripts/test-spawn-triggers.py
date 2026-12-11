"""Special spawn requirements surface on exact-form acquisition and in the Atlas."""
import os,re
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright,expect
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
root=Path(__file__).resolve().parents[1]
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/'
with sync_playwright() as p:
 engine=os.environ.get('ANIIMO_TEST_ENGINE','chromium')
 path=os.environ.get('ANIIMO_CHROMIUM_BINARY') if engine=='chromium' else None
 browser=getattr(p,engine).launch(**({'executable_path':path} if path else {}))
 page=browser.new_page(viewport={'width':390,'height':844},is_mobile=engine=='webkit',has_touch=True,service_workers='block')
 page.set_default_timeout(35000)
 page.route('**/*',lambda r:r.continue_() if r.request.url.startswith((url,'blob:','data:')) else r.abort())
 page.goto(url,wait_until='commit',timeout=90000)
 page.wait_for_function("document.querySelector('#creatures article')&&typeof aniimoWildTriggers==='function'&&typeof openPathfinder==='function'",timeout=90000)
 page.evaluate("exploreWithoutSetup();closeDialog()")
 page.get_by_role('button',name='Open Pathfinder').click()
 count=page.evaluate("data.creatures.filter(c=>aniimoWildTriggers(c.name).length).length")
 assert count>=30,count
 assert page.evaluate("""()=>!aniimoWildTriggers('Ignitis-basic').length&&aniimoWildTriggers('Eklue-basic').length===1&&acquisitionFor('Eklue-basic').some(r=>r.location==='Cloudreach Falls')&&acquisitionFor('Coraliz-grotto').some(r=>r.location==='Tidehaze Isle')""")
 atlas=page.locator('#pathfinderDialog')
 atlas.get_by_text('Filters',exact=True).click()
 atlas.get_by_label('Objective filter').select_option('trigger')
 atlas.get_by_label('Search exploration atlas').fill('Ignitis')
 highland=atlas.locator('[data-pf-record^="c:Ignitis-highland:"]')
 expect(highland).to_have_count(1)
 expect(highland).to_contain_text('Basic Ignitis and defeat six Highland Wisptis')
 expect(atlas.locator('[data-pf-record^="c:Ignitis-basic:"]')).to_have_count(0)
 highland.click()
 brief=atlas.locator('.pf-hunt-brief:visible')
 expect(brief).to_contain_text('Before you go')
 expect(brief).to_contain_text('Basic Ignitis and defeat six Highland Wisptis')
 expect(brief).to_contain_text('Exact form layer')
 brief.get_by_role('button',name='Open world map').click()
 world=page.get_by_role('dialog',name='World atlas')
 expect(world.get_by_label('Jump to map area')).to_have_value('')
 expect(world.get_by_label('Selected encounter')).to_contain_text('No verified area jump')
 world.get_by_role('button',name='Back to Pathfinder').click()
 expect(brief.get_by_role('button',name='Open world map')).to_be_focused()
 brief.get_by_role('button',name='Full acquisition').click()
 note=page.locator('#dialog .codex-spawn-trigger')
 expect(note).to_contain_text('Spawn trigger')
 expect(page.locator('#dialog .guide611-route-title').first).to_contain_text('Blitzwood / Zephyrus Landbridge')
 page.locator('#dialog .guide611-source-details summary').first.click()
 expect(page.locator('#dialog .guide611-source-details a').first).to_have_attribute('href',re.compile('ignitis/highland-form'))
 assert page.locator('#dialog .codex-coordinates').count()==0
 page.evaluate("closeDialog();openPathfinder('atlas')")
 search=atlas.get_by_label('Search exploration atlas')
 expect(atlas.get_by_label('Objective filter')).not_to_be_visible()
 search.fill('basic jartillary')
 tidal=atlas.locator('[data-pf-record^="c:Jartillary-basic:"]').filter(has_text='Tidehaze Isle').first
 tidal.click()
 expect(brief).to_contain_text('Trigger partly verified')
 brief.get_by_role('button',name='Show area on map').click()
 expect(world.get_by_label('Jump to map area')).to_have_value('Tidehaze Isle')
 expect(world.get_by_label('Selected encounter')).to_contain_text('fog-clearing step is not confirmed')
 world.get_by_role('button',name='Find wild Aniimo').click()
 expect(world.get_by_role('searchbox',name='Search wild encounters')).to_be_focused()
 world.get_by_role('button',name='Back to Pathfinder').click()
 expect(search).to_have_value('basic jartillary')
 page.evaluate("document.querySelector('#pathfinderDialog').close()")
 for id,text in [('Dreaple-basic','catch 30 Emberpup-family'),('Dewple-waterfall','enter the geyser'),('Pouchwisp-coraldune','all three Vein Corals'),('Jartillary-basic','exact fog-clearing step is not confirmed'),('Squashel','Nurture the local Bloom')]:
  page.evaluate("id=>{closeDialog();openAcquisition(id)}",id)
  expect(note.filter(has_text=text)).to_have_count(1)
 print(engine,count,'Nova forms with sourced triggers; exact form, filtering, acquisition and no fabricated pins passed')
 browser.close()
