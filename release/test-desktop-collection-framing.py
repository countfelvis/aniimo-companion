import os,sys,threading
from functools import partial
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
root=Path(sys.argv[1])
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
s=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
threading.Thread(target=s.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{s.server_port}/'
with sync_playwright() as p:
 e=os.getenv('ANIIMO_TEST_ENGINE','chromium')
 binary=os.getenv('ANIIMO_CHROMIUM_BINARY','/tmp/chromium')
 b=getattr(p,e).launch(**({'executable_path':binary} if e=='chromium' else {}))
 page=b.new_page(viewport={'width':1366,'height':950},service_workers='block')
 page.add_init_script("""for(const k of ['aniimo-companion-v1','aniimo-dev-v710rc426::aniimo-companion-dev-v155-data']){localStorage.setItem(k+'::portrait-style-choice-v1','yes');localStorage.setItem(k+'::portrait-backgrounds','off');}
 localStorage.setItem('aniimo-companion-v1::discord-prompt-dismissed-v044','yes');localStorage.setItem('aniimo-beta-v02::username-prompt-seen','1');""")
 page.route('**/*',lambda r:r.continue_() if r.request.url.startswith((url,'blob:','data:')) else r.abort())
 page.goto(url,wait_until='domcontentloaded',timeout=90000)
 page.wait_for_function("typeof refinedSearchMatch==='function'&&document.querySelector('#creatures article.premium-desktop')")
 page.evaluate("""()=>{exploreWithoutSetup();closeDialog();
  const ids=['Scorchhowl','Inferlupa','Stellarys','Pouchwisp'];
  const owned=['Inferlupa','Stellarys','Pouchwisp'];
  for(const id of ids){const c=data.creatures.find(x=>x.name===id);Object.assign(c,{caught:owned.includes(id),appearance:{variant:'Basic'},appearanceConfirmed:owned.includes(id)});if(id==='Stellarys'){c.bound='Fission Needle';c.boundItems=['Fission Needle']}}
  render();
  const grid=document.querySelector('#creatures');
  for(const card of grid.querySelectorAll('article'))if(!ids.includes(card.dataset.species))card.hidden=true;
  for(const id of ids){const card=grid.querySelector('article[data-species="'+id+'"]');card.hidden=false;grid.append(card)}
  grid.scrollIntoView();
 }""")
 names=['Scorchhowl','Inferlupa','Stellarys','Pouchwisp']
 grid=page.locator('#creatures')
 def validate():
  for name in names:
   c=grid.locator(f'article[data-species={name}]')
   expect(c).to_be_visible()
   c.locator('img.creature-art').evaluate('async e=>{e.loading="eager";await e.decode()}')
  values=grid.evaluate("""(g,names)=>names.map(id=>{
   const card=g.querySelector('[data-species="'+id+'"]'),f=card.querySelector('.premium-art'),p=f.querySelector('.art-window'),im=p.querySelector('img.creature-art');
   const box=p.getBoundingClientRect(),img=im.getBoundingClientRect(),style=getComputedStyle(im),feet=card.querySelector('.premium-equipment').getBoundingClientRect();
   const pad=(key)=>Number.parseFloat(style[key])||0;
   const bounds=[img.left+pad('paddingLeft'),img.top+pad('paddingTop'),img.right-pad('paddingRight'),img.bottom-pad('paddingBottom')];
   return {id,top:card.getBoundingClientRect().top,centered:Math.abs((bounds[0]+bounds[2])/2-(box.left+box.right)/2)<1.5&&Math.abs((bounds[1]+bounds[3])/2-(box.top+box.bottom)/2)<1.5,contained:bounds[0]>box.left+5&&bounds[1]>box.top+5&&bounds[2]<box.right-5&&bounds[3]<box.bottom-5,fit:style.objectFit,transform:style.transform,foot:feet.bottom,src:im.getAttribute('src')};
  })""",names)
  assert all(x['centered'] and x['contained'] and x['fit']=='contain' and x['transform']=='none' for x in values),values
  assert max(x['top'] for x in values)-min(x['top'] for x in values)<2,values
  assert max(x['foot'] for x in values)-min(x['foot'] for x in values)<2,values
  return values
 basic=validate()
 page.evaluate('document.fonts.ready')
 if shot:=os.getenv('ANIIMO_DESK_SHOT'):
  grid.screenshot(path=shot,animations='disabled',timeout=30000)
 # All bundled looks must use the same geometry. Render actual alternate looks
 # via the browser's collection renderer, not a mocked portrait node.
 page.evaluate("""ids=>{
  for(const id of ['Stellarys','Scorchhowl']){
   const c=data.creatures.find(x=>x.name===id);c.appearance={variant:'IV',unlocked:['IV']};
  }
  render();
  const grid=document.querySelector('#creatures');
  for(const c of grid.querySelectorAll('article'))if(!ids.includes(c.dataset.species))c.hidden=true;
  for(const id of ids){const card=grid.querySelector('article[data-species="'+id+'"]');card.hidden=false;grid.append(card)}
 }""",names)
 varied=validate()
 for i in (0,2):assert varied[i]['src']!=basic[i]['src'],varied
 for width in (1024,1680):
  page.set_viewport_size({'width':width,'height':900})
  validate()
 print(e,'1366px default and Sparkling art, 1024px and 1680px four-card fit, centered bounds and held-item alignment')
 b.close()
