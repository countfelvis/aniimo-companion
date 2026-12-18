"""Exact-form, read-only build suggestions with no new bindings or selected personalities."""
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import os
from playwright.sync_api import expect,sync_playwright

class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
root=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as p:
 engine=os.environ.get('ANIIMO_TEST_ENGINE','chromium')
 binary=os.environ.get('ANIIMO_CHROMIUM_BINARY') if engine=='chromium' else None
 browser=getattr(p,engine).launch(**({'executable_path':binary} if binary else {}))
 page=browser.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=engine=='webkit',service_workers='block')
 page.set_default_timeout(35000)
 page.route('**/*',lambda r:r.continue_() if r.request.url.startswith((url,'blob:','data:')) else r.abort())
 page.goto(url,wait_until='commit',timeout=90000)
 page.wait_for_function("document.querySelector('#creatures article')&&typeof season2BuildSuggestions==='object'&&!!document.querySelector('.workshop-compare')",timeout=90000)
 page.evaluate("exploreWithoutSetup();closeDialog();setCollectionLayout('large')")
 page.evaluate("document.getElementById('search').value='Frostwingel';render()")
 assert page.evaluate("""()=>{const c=ANIIMO_CATALOG, keys=Object.entries(c.companionForms).filter(([n,f])=>f.catalogAddedIn===2&&f.stage==='Nova').map(([n])=>n);
  return keys.length===42&&keys.every(k=>{const p=season2BuildSuggestions[k];return p&&c.personalityTypes.includes(p.type)&&Object.hasOwn(c.initialItems,p.item)&&p.source})&&
  Object.values(season2BuildSuggestions).filter(p=>p.preview).length===4&&season2BuildSuggestions.Tempestra?.item==="Ocean's Call"&&!!season2BuildSuggestions['Conchkid-basic']}""")
 # Exercise the same card menu and skill disclosure a player uses.
 page.clock.install(time=__import__('datetime').datetime.fromisoformat('2026-12-18T15:11:00+00:00'))
 for name, form, number, move in (
     ('Tempestra','Tempestra',10010,'Hold the Note'),
     ('Conchkid','Conchkid-basic',10009,'Sound of Relief')):
  assert page.evaluate("""([id,n])=>data.creatures.filter(c=>c.name===id).length===1
      && formFor(id).catalog[0]===n && acquisitionFor(id).some(r=>acquisitionLiveStatus(r)==='active')""",[form,number])
  if form.endswith('-basic'):
   page.evaluate("id=>setNovaCollectionVisibility(id,true)",form)
  page.evaluate("n=>{document.getElementById('search').value=n;render()}",name)
  card=page.locator(f'#creatures article[data-species="{form}"]')
  expect(card).to_have_count(1)
  card.locator('details.premium-menu summary').click()
  card.get_by_role('button',name='Skills',exact=True).click()
  guide=page.locator('dialog.skill-guide6315[open]')
  row=guide.locator('details.sg-skill').filter(has=page.locator('summary',has_text=move)).first
  row.locator('summary').click()
  expect(row.locator('.sg-description')).to_be_visible()
  guide.get_by_role('button',name='Close').click()
 assert page.evaluate("""()=>personalityRecommendations['Eklue-basic']?.type==='INTJ'&&personalityRecommendations['Squashel-basic']?.type==='ENTP'""")
 assert page.evaluate("""()=>{const matches=Object.entries(season2BuildSuggestions).filter(([,p])=>p.inherits);
 return matches.length===18&&matches.every(([id,p])=>p.item===(all.find(c=>c.name===p.inherits)?.ideal||newPrismanaInfo[p.inherits]?.item)&&personalityRecommend(id)===personalityRecommend(p.inherits)&&!p.alternate)}""")

 page.evaluate("document.getElementById('search').value='Frostwingel';render()")
 page.evaluate("""()=>{const c=data.creatures.find(x=>x.name==='Eklue');c.caught=true;c.personality='ISFJ';c.bound='Spirited Feather';c.boundItems=['Spirited Feather'];data.items['Spirited Feather']=1;save();render();window.beforeTrial=JSON.stringify({c,items:data.items})}""")
 expect(page.locator('#creatures article[data-species=Frostwingel] .premium-item-button').first).to_contain_text('Suggested to try')
 page.locator('#creatures article[data-species=Frostwingel] .premium-item-button').first.click()
 expect(page.locator('#dialog .research-panel').first).to_contain_text('Waveguard Shield')
 expect(page.locator('#dialog .research-panel').first).to_contain_text('not a verified best build')
 expect(page.locator('#dialog #recommendedBound')).not_to_be_checked()
 page.evaluate("closeDialog();document.getElementById('search').value='';render();openPersonalityFromCard('Eklue')")
 expect(page.locator('#dialog [data-personality=ISFJ]')).to_have_attribute('aria-pressed','true')
 expect(page.locator('#dialog [data-personality=INTJ]')).to_have_attribute('aria-pressed','false')
 expect(page.locator('#dialog [data-personality=INTJ]')).to_contain_text('Suggested')
 page.evaluate('closeDialog()')
 page.locator('#tabs').get_by_role('button',name='Workshop',exact=True).click()
 w=page.locator('#items .workshop-compare')
 w.locator('summary').click()
 options=w.get_by_label('Aniimo form')
 for id,item in [('Frostwingel','Waveguard Shield'),('Frostwingel-basic','Ferocious Fang'),('Tempelody-basic','Spirited Feather'),('Jabster-reefspire','Gargantuan Horn'),('Eklue','Auspicious Bell'),('Dewple-coastal','Ferocious Fang'),('Squashel','Gargantuan Horn')]:
  options.select_option(id)
  expect(w.locator('.workshop-compare-card').nth(1)).to_contain_text(item)
 options.select_option('Scrubbit')
 expect(w.locator('.workshop-compare-card').nth(1)).to_contain_text('Provisional')
 expect(w.locator('.workshop-compare-card').nth(1)).to_contain_text('Omenbone Flute')
 assert page.evaluate("""()=>window.beforeTrial===JSON.stringify({c:data.creatures.find(c=>c.name==='Eklue'),items:data.items})""")
 assert page.evaluate("""()=>{const f=data.creatures.find(c=>c.name==='Frostwingel');return !f.bound&&!f.ideal&&!f.personality&&personalityGet('Frostwingel')===''}""")
 print(engine,'42 exact suggestions, 4 provisional, current values preserved and no auto-binding passed',flush=True)
 browser.close()
