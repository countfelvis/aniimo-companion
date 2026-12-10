from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
import os,threading
from playwright.sync_api import sync_playwright
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(Path.cwd())))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as p:
 engine=p.webkit if os.environ.get('ANIIMO_TEST_ENGINE')=='webkit' else p.chromium
 width,height=(390,844) if engine.name=='webkit' else (1440,900)
 browser=engine.launch()
 page=browser.new_page(viewport={'width':width,'height':height},has_touch=width<750,service_workers='block')
 page.set_default_timeout(120000)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) or r.request.url.startswith(('data:','blob:')) else r.abort())
 page.goto(url,wait_until='commit',timeout=90000)
 page.wait_for_function("typeof window.openPathfinder==='function' && document.querySelector('#creatures .creature')",timeout=120000)
 # Use real production card templates with a deterministic complete profile and mixed uncaught cards.
 page.evaluate("""()=>{window.exploreWithoutSetup?.();closeDialog();const c=data.creatures.find(c=>c.name==='Scorchhowl');c.caught=true;c.personality='ESTJ';c.appearanceConfirmed=true;c.bound='Explosive Gauntlet';data.builds.Scorchhowl={level:60,stars:2,cp:2229,innate:[8,8,5,4,3,4],spent:[0,0,0,0,0,0],bonuses:[0,0,0,0,0,0],observedSpent:0,userConfirmedBuild:true};const original=profileChecklist;profileChecklist=c=>c.name==='Scorchhowl'?[{done:true}]:original(c);window.__visualCards=['Scorchhowl','Inferlupa','Stellarys','Pouchwisp','Cornet','Glameep','Glacy','Irisal'].map(n=>data.creatures.find(c=>c.name===n));window.__visualMode=mode=>{if(mode==='desktop'){const g=document.getElementById('creatures'),old=g.querySelector('[data-species=Scorchhowl]');const template=document.createElement('template');template.innerHTML=premiumCard(c,'desktop');old.replaceWith(template.content.firstElementChild);}else setCollectionLayout(mode);closeDialog();};}""")
 out=Path('/tmp/aniimo-visual-128');out.mkdir(exist_ok=True)
 for mode in (['large','cards','compact'] if width<750 else ['desktop']):
  print('Checking',engine.name,mode,flush=True)
  page.evaluate('mode=>__visualMode(mode)',mode)
  page.wait_for_function("mode=>document.querySelector('#creatures [data-species=Scorchhowl]')?.classList.contains('premium-'+mode)",arg=mode,timeout=120000)
  print('Layout ready',mode,flush=True)
  c=page.locator('#creatures [data-species="Scorchhowl"]')
  second=page.locator('#creatures [data-species="Inferlupa"]')
  assert c.is_visible()
  page.evaluate('closeDialog()')
  page.screenshot(path=str(out/f'{engine.name}-{mode}.png'),timeout=120000,animations='disabled')
  for card in [c,second]:
   badge=card.locator('.showcase-source-badge')
   assert badge.is_visible(),(engine.name,mode,'acquisition badge',badge.evaluate('(e)=>{let a=[];for(let n=e;n&&a.length<6;n=n.parentElement)a.push([n.className,getComputedStyle(n).display,n.getBoundingClientRect().width,n.getBoundingClientRect().height]);return a}'))
   actual=card.evaluate('(el)=>({bg:getComputedStyle(el).backgroundImage,border:getComputedStyle(el).borderTopWidth,width:el.getBoundingClientRect().width,scroll:el.scrollWidth})')
   assert actual['width']>0 and actual['scroll']<=actual['width']+3,(mode,actual)
   assert actual['bg']!='none' and float(actual['border'].replace('px',''))>=1,(mode,actual)
  if width<750 and mode=='large':
   rank=c.locator('.battle631-rank').bounding_box();level=c.locator('.battle631-level').bounding_box()
   assert abs((rank['y']+rank['height']/2)-(level['y']+level['height']/2))<12,(rank,level)
  if width<750 and mode=='cards':
   a=c.locator('.premium-art').bounding_box();b=second.locator('.premium-art').bounding_box()
   assert abs(a['y']-b['y'])<=4,(a,b)
  if mode in ['cards','compact']:
   for n in ['Glameep','Glacy','Stellarys','Cornet','Pouchwisp']:
    img=page.locator(f'#creatures [data-species="{n}"] img.creature-art').first
    assert img.evaluate("(e)=>getComputedStyle(e).objectFit==='contain'"),n
  page.screenshot(path=str(out/f'{engine.name}-{mode}.png'),timeout=120000,animations='disabled')
 page.evaluate("closeDialog();openBloomAtlas('plains','Beast Fang Ridge',{reference:true})")
 d=page.locator('#bloomAtlasDialog')
 assert d.locator('.bloom-atlas-row').count()==2
 assert d.locator('[data-bloom-progress]').text_content()=='0 / 27 Blooms activated'
 page.wait_for_function("document.querySelector('.bloom-map-scene img')?.naturalWidth>0")
 assert d.locator('.bloom-map-scene img').get_attribute('src').endswith('.jpg')
 def assert_terrain_visible():
  image=d.locator('.bloom-map-scene img')
  image.scroll_into_view_if_needed()
  page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))")
  metrics=image.evaluate("""e=>{const r=e.getBoundingClientRect(),p=e.closest('.bloom-atlas-plot').getBoundingClientRect(),s=getComputedStyle(e);return {width:r.width,height:r.height,plotWidth:p.width,plotHeight:p.height,opacity:s.opacity,visibility:s.visibility,display:s.display,naturalWidth:e.naturalWidth}}""")
  assert metrics['naturalWidth']>0 and metrics['width']>=metrics['plotWidth']-4 and metrics['height']>=metrics['plotHeight']-4,metrics
  assert metrics['opacity']=='1' and metrics['visibility']=='visible' and metrics['display']!='none',metrics
  assert image.is_visible(),metrics
  import io
  from PIL import Image
  pixels=Image.open(io.BytesIO(d.locator('.bloom-atlas-plot').screenshot())).convert('RGB')
  sample=pixels.crop((int(pixels.width*.1),int(pixels.height*.1),int(pixels.width*.9),int(pixels.height*.9))).resize((64,64))
  assert len(set(sample.getdata()))>100, 'Terrain screenshot lacks expected color variation'
 assert_terrain_visible()

 d.locator('[data-map-zoom=\"1\"]').click()
 assert 'scale(1.4)' in d.locator('.bloom-map-scene').get_attribute('style')
 d.locator('[data-map-fit]').click()
 assert 'scale(1)' in d.locator('.bloom-map-scene').get_attribute('style')
 d.locator('.bloom-discovered').click()
 assert d.locator('[data-bloom-progress]').text_content()=='1 / 27 Blooms activated'
 assert d.locator('.bloom-atlas-detail > a').first.get_attribute('href').endswith('idyll-bloom-beast-fang-ridge-01fe46b4b551/')
 d.locator('[data-bloom-world=isles]').click()
 page.wait_for_function("document.querySelector('.bloom-map-scene img')?.naturalWidth>0")
 assert d.locator('.bloom-atlas-pin').count()==9
 assert d.locator('.bloom-map-scene img').get_attribute('src').endswith('.webp')
 assert_terrain_visible()
 page.screenshot(path=str(out/f'{engine.name}-atlas.png'),timeout=120000,animations='disabled')
 d.locator('header button').click()
 assert page.locator('.layout-toolbar [data-open-batch-scan]').count()==1
 assert page.locator('.layout-toolbar [data-open-pathfinder]').count()==1
 page.evaluate("document.querySelector('#tabs [data-tab=settings]').click()")
 assert page.locator('#settingsAppearance .theme-choice').is_visible()
 assert page.locator('.batch-settings-action').is_visible()
 page.screenshot(path=str(out/f'{engine.name}-settings.png'),timeout=120000,animations='disabled')
 assert not errors,errors
 print(f'PASS {engine.name} {width}x{height}: card borders, acquisition badges, portrait containment, alignment, settings')
 browser.close()
server.shutdown()
