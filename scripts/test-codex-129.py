from pathlib import Path
from PIL import Image
from io import BytesIO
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
 chromium_path=os.environ.get('ANIIMO_CHROMIUM_PATH') if engine.name=='chromium' else None
 browser=engine.launch(**({'executable_path':chromium_path} if chromium_path else {}))
 page=browser.new_page(viewport={'width':width,'height':height},has_touch=width<750,service_workers='block')
 page.set_default_timeout(120000)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) or r.request.url.startswith(('data:','blob:')) else r.abort())
 page.goto(url,wait_until='commit',timeout=90000)
 page.wait_for_function("typeof window.openPathfinder==='function' && document.querySelector('#creatures .creature')",timeout=120000)
 page.evaluate("window.exploreWithoutSetup?.();closeDialog()")
 assert page.evaluate("""()=>{const first=portableSnapshot36();checkPortableSchema36(first);const absent=first.creatures.at(-1);const older=structuredClone(first);older.creatures.pop();const restored=prepareBackup(older);return restored.next.creatures.length===first.creatures.length&&restored.next.creatures.some(c=>c.name===absent.name&&c.caught===absent.caught)}"""), 'Older saves must preserve data and regain new catalog defaults'
 # Check upcoming exclusions without treating already released Season 2 cards as unreleased.
 assert page.evaluate("""()=>!data.creatures.some(c=>['Tempestra','Conchkid'].includes(c.name))"""), 'Unreleased species must not be present'
 # Scanner regression: explicit appearance labels, ambiguity and independent draft arrays.
 assert page.evaluate("""()=>{const s=window.aniimoBatchScanner,c=data.creatures.find(c=>c.name==='Scorchhowl');const options=appearanceOptionsFor(c);if(!options.includes('VII')||!options.includes('IV'))return false;const source={values:[8,7,6,5,4,3],arcs:[{value:2,confidence:.95},{value:1,confidence:.2}],bonus:[1,0,2,0,0,0],level:60,stars:2,spent:3,cp:2229};const d=s.draftFrom(source);d.gold[1]=1;return s.appearanceMatch('Sparkling Type: VII',c)==='VII'&&s.appearanceMatch('Current appearance: Sparkling Type - 4',c)==='IV'&&s.appearanceMatch('Rank VII',c)===''&&s.appearanceMatch('Sparkling VII Sparkling IV',c)===''&&d.vals.join(',')==='8,7,6,5,4,3'&&d.bonus.join(',')==='1,0,2,0,0,0'&&d.gold[0]===2&&d.gold[1]===1&&source.arcs[1].confidence===.2&&d.cp===2229&&d.stars===2}"""), 'Scanner appearance or draft correction regression'
 page.evaluate("openPathfinder('journal')")
 journal=page.locator('#pathfinderDialog')
 assert 'Waypoints tracked' not in journal.inner_text() and 'Discover ' not in journal.inner_text()
 journal.locator('.pf-header button').click()
 page.wait_for_function("!document.getElementById('pathfinderDialog')")
 page.evaluate("openPathfinder('season')")
 d=page.locator('#pathfinderDialog')
 assert d.locator('.pf-season-entry').count()==16
 assert d.get_by_text('Tempestra',exact=True).count()==1
 assert d.get_by_text('Frostbound Reaches',exact=True).count()==1
 assert d.get_by_role('button',name='Export collection backup').is_visible()
 d.locator('.pf-header button').click()
 page.wait_for_function("!document.getElementById('pathfinderDialog')")
 # Use real production card templates with a deterministic complete profile and mixed uncaught cards.
 page.evaluate("""()=>{window.exploreWithoutSetup?.();closeDialog();const c=data.creatures.find(c=>c.name==='Scorchhowl');c.caught=true;c.personality='ESTJ';c.appearanceConfirmed=true;c.bound='Explosive Gauntlet';data.builds.Scorchhowl={level:60,stars:2,cp:2229,innate:[8,8,5,4,3,4],spent:[0,0,0,0,0,0],bonuses:[0,0,0,0,0,0],observedSpent:0,userConfirmedBuild:true};const original=profileChecklist;profileChecklist=c=>c.name==='Scorchhowl'?[{done:true}]:original(c);window.__visualCards=['Scorchhowl','Inferlupa','Stellarys','Pouchwisp','Cornet','Glameep','Glacy','Irisal'].map(n=>data.creatures.find(c=>c.name===n));window.__visualMode=mode=>{if(mode==='desktop'){const g=document.getElementById('creatures'),old=g.querySelector('[data-species=Scorchhowl]');const template=document.createElement('template');template.innerHTML=premiumCard(c,'desktop');old.replaceWith(template.content.firstElementChild);}else setCollectionLayout(mode);closeDialog();};}""")
 out=Path('/tmp/aniimo-visual-129');out.mkdir(exist_ok=True)
 for mode in (['large','cards','compact'] if width<750 else ['desktop']):
  print('Checking',engine.name,mode,flush=True)
  page.evaluate('mode=>__visualMode(mode)',mode)
  page.wait_for_function("mode=>document.querySelector('#creatures [data-species=Scorchhowl]')?.classList.contains('premium-'+mode)",arg=mode,timeout=120000)
  print('Layout ready',mode,flush=True)
  c=page.locator('#creatures [data-species="Scorchhowl"]')
  second=page.locator('#creatures [data-species="Inferlupa"]')
  assert c.is_visible()
  page.evaluate('closeDialog()')
  for card in [c,second]:
   badge=card.locator('.showcase-source-badge')
   assert badge.is_visible(),(engine.name,mode,'acquisition badge',badge.evaluate('(e)=>{let a=[];for(let n=e;n&&a.length<6;n=n.parentElement)a.push([n.className,getComputedStyle(n).display,n.getBoundingClientRect().width,n.getBoundingClientRect().height]);return a}'))
   actual=card.evaluate('(el)=>({bg:getComputedStyle(el).backgroundImage,border:getComputedStyle(el).borderTopWidth,width:el.getBoundingClientRect().width,scroll:el.scrollWidth})')
   assert actual['width']>0 and actual['scroll']<=actual['width']+3,(mode,actual)
   assert actual['bg']!='none' and float(actual['border'].replace('px',''))>=1,(mode,actual)
  if width<750 and mode=='large':
   heights=page.locator('#creatures article.premium-large:not(:has(.showcase-move-panel:not([hidden])))').evaluate_all('(cards)=>cards.map(c=>c.getBoundingClientRect().height)')
   assert heights and max(heights)-min(heights)<=1, ('Collapsed one-card heights differ', min(heights),max(heights))
   rank=c.locator('.battle631-rank').bounding_box();level=c.locator('.battle631-level').bounding_box()
   assert abs((rank['y']+rank['height']/2)-(level['y']+level['height']/2))<12,(rank,level)
   guide=second.get_by_role('button',name='Acquisition details for Inferlupa')
   assert guide.is_visible() and 'Nimbus Fields' in guide.inner_text()
   assert guide.evaluate('''e=>{
    const guide=e.getBoundingClientRect(), equipment=e.closest('.premium-info').querySelector('.premium-item-button').getBoundingClientRect();
    return guide.height>=44 && equipment.top-guide.bottom>=0 && equipment.top-guide.bottom<=28;
   }'''), 'One-card acquisition and held item must read as one group'
   region=page.locator('#creatures [data-species="Pouchwisp"] select[aria-label^="Switch region"]')
   assert region.is_visible()
   region.select_option('breezy')
   assert page.locator('#creatures [data-species="Pouchwisp"] .card-destination-copy strong').inner_text()=='Tideblossom Coast'
   region.select_option('whisperwake')
   assert page.locator('#creatures [data-species="Pouchwisp"] .card-destination-copy strong').inner_text()=='Rosy Mirelands'
  if width<750 and mode=='cards':
   a=c.locator('.premium-art').bounding_box();b=second.locator('.premium-art').bounding_box()
   assert abs(a['y']-b['y'])<=4,(a,b)
  if mode in ['cards','compact']:
   for n in ['Glameep','Glacy','Stellarys','Cornet','Pouchwisp']:
    img=page.locator(f'#creatures [data-species="{n}"] img.creature-art').first
    assert img.evaluate("(e)=>getComputedStyle(e).objectFit==='contain'"),n
   stellarys=page.locator('#creatures [data-species="Stellarys"] .premium-art[data-built-in-basic] img.creature-art').first
   assert stellarys.evaluate('''e=>{const art=e.getBoundingClientRect(), frame=e.closest('.premium-art').getBoundingClientRect();return art.height>0 && art.top>=frame.top-1 && art.bottom<=frame.bottom+1}'''), 'Tall standard Stellarys silhouette must stay inside the frame'
  if mode=='compact':
   glameep=page.locator('#creatures [data-species="Glameep"] .premium-art[data-built-in-basic] img.creature-art').first
   assert glameep.evaluate('''e=>{const s=getComputedStyle(e), art=e.getBoundingClientRect(), frame=e.closest('.premium-art').getBoundingClientRect();return parseFloat(s.paddingBottom)>parseFloat(s.paddingTop)+5 && art.top>=frame.top-1 && art.bottom<=frame.bottom+1}'''), 'Tall portrait needs floor clearance within the frame'
  page.screenshot(path=str(out/f'{engine.name}-{mode}.png'),timeout=120000,animations='disabled',scale='css')
 filter_trigger=page.locator('#collectionFilterTrigger')
 filter_trigger.click()
 filters=page.locator('#collectionFilterPanel')
 assert filters.is_visible()
 assert filters.locator('.filter-quick button').count()==3
 not_caught=filters.get_by_role('button',name='Not caught',exact=True)
 assert not_caught.evaluate('''e=>{const r=e.getBoundingClientRect(); return e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}'''), 'Quick filter must be in the viewport and above the card gallery'
 not_caught.click()
 assert page.locator('#collectionActiveFilters button').count()>=1
 assert filters.locator('.filter-quick button').first.get_attribute('aria-pressed')=='true'
 page.keyboard.press('Escape')
 assert not filters.is_visible()
 assert filter_trigger.evaluate('e=>document.activeElement===e')
 filter_trigger.click()
 page.mouse.click(5,5)
 assert not filters.is_visible()
 page.locator('#collectionActiveFilters button').first.click()
 assert page.locator('#collectionActiveFilters button').count()==0
 assert page.locator('#creatures .destination-switch').count()==0
 if width>=750: assert page.locator('#creatures [data-species=Inferlupa] .destination-eyebrow').count()>=1
 page.evaluate("localStorage.setItem(SAVE_KEY+'::bloom-progress-v1',JSON.stringify(['plains:Beast Fang Ridge']))")
 assert not page.locator('#season2Preview').evaluate('(e)=>e.open'), 'Season preview should start collapsed'
 page.evaluate("closeDialog();openBloomAtlas('plains','The Argent Strait',{reference:true})")
 assert page.locator('#bloomAtlasDialog .bloom-atlas-pin').count()==1, 'Argent Strait must have one Bloom'
 assert page.locator('#bloomAtlasDialog .bloom-atlas-row').count()==1
 page.locator('#bloomAtlasDialog header button').click()
 page.wait_for_function("!document.getElementById('bloomAtlasDialog')")
 page.evaluate("closeDialog();openBloomAtlas('plains','Beast Fang Ridge',{reference:true})")
 d=page.locator('#bloomAtlasDialog')
 assert d.locator('.bloom-atlas-row').count()==1
 assert d.locator('[data-bloom-progress], [data-bloom-unvisited], .bloom-discovered').count()==0
 assert d.locator('.bloom-atlas-pin').count()==1
 page.wait_for_function("document.querySelector('.bloom-map-scene img')?.naturalWidth>0")
 assert d.locator('.bloom-map-scene img').get_attribute('src').endswith('.jpg')
 page.evaluate("()=>document.querySelector('.bloom-map-scene img').decode()")
 terrain=Image.open(BytesIO(d.locator('.bloom-atlas-plot').screenshot(animations='disabled'))).convert('RGB')
 assert len(set(terrain.resize((64,64)).getdata()))>100, 'Plains terrain lacks rendered color variation'
 d.locator('[data-map-fit]').click()
 d.locator('[data-map-zoom=\"1\"]').click()
 assert 'scale(1.4)' in d.locator('.bloom-map-scene').get_attribute('style')
 d.locator('[data-map-fit]').click()
 assert 'scale(1)' in d.locator('.bloom-map-scene').get_attribute('style')
 # Off-center pinch should translate the terrain as well as scale it.
 assert page.evaluate("""()=>{const p=document.querySelector('.bloom-atlas-plot'),r=p.getBoundingClientRect(),x=r.left+r.width*.7,y=r.top+r.height*.6;const emit=(type,id,a,b)=>p.dispatchEvent(new PointerEvent(type,{pointerId:id,clientX:a,clientY:b,button:0,pointerType:'touch',bubbles:true}));emit('pointerdown',1,x-20,y);emit('pointerdown',2,x+20,y);emit('pointermove',2,x+60,y);const m=new DOMMatrix(getComputedStyle(p.querySelector('.bloom-map-scene')).transform);emit('pointerup',1,x-20,y);emit('pointerup',2,x+60,y);return m.a>1.9&&m.e<0&&m.f<0}"""), 'Pinch must anchor at gesture midpoint'
 d.locator('[data-map-fit]').click()
 assert d.locator('.bloom-discovered').count()==0
 assert d.locator('.bloom-atlas-detail > a').first.get_attribute('href').endswith('idyll-bloom-beast-fang-ridge-01fe46b4b551/')
 d.locator('[data-bloom-world=isles]').click()
 page.wait_for_function("document.querySelector('.bloom-map-scene img')?.naturalWidth>0")
 assert d.locator('.bloom-atlas-pin').count()<=5
 # A regional reference may exist without a verified position. It must never surface as a pin.
 for world in ('plains','isles'):
  d.locator(f'[data-bloom-world={world}]').click()
  assert d.locator('.bloom-atlas-pin:not([data-bloom-entrance])').evaluate_all('''pins=>{
   const regions=pins.map(p=>p.dataset.bloomRegion);
   return regions.every(Boolean) && new Set(regions).size===regions.length;
  }'''), (world,'duplicate rendered Bloom marker')
  assert d.locator('.bloom-atlas-pin').evaluate_all('''(pins,world)=>{
   const names=new Set(pins.map(p=>p.dataset.bloomName));
   return window.bloomAtlasEntries[world].filter(e=>e.approximateRegion)
      .every(e=>!names.has(e.name) && !('x' in e) && !('z' in e));
  }''',world), (world,'unverified Bloom published as a marker')
 assert page.evaluate("()=>Object.values(window.bloomAtlasEntries).every(entries=>{const keys=entries.filter(p=>!p.entrance).map(p=>p.region.toLowerCase().replace(/^the /,''));return new Set(keys).size===keys.length})")
 assert d.locator('.bloom-map-scene img').get_attribute('src').endswith('.webp')
 page.evaluate("()=>document.querySelector('.bloom-map-scene img').decode()")
 page.wait_for_timeout(500)
 assert d.locator('.bloom-map-scene img').is_visible()
 assert d.locator('.bloom-map-scene').evaluate("(e)=>getComputedStyle(e).backgroundImage.includes('webp')")
 terrain=Image.open(BytesIO(d.locator('.bloom-atlas-plot').screenshot(animations='disabled'))).convert('RGB')
 green=sum(1 for r,g,b in terrain.getdata() if g>r+12 and g>b+12)
 assert green>terrain.width*terrain.height*.012,('Terrain is not visibly painted',green,terrain.size)
 page.screenshot(path=str(out/f'{engine.name}-atlas.png'),timeout=120000,animations='disabled')
 d.locator('header button').click()
 assert page.evaluate("localStorage.getItem(SAVE_KEY+'::bloom-progress-v1')")=='["plains:Beast Fang Ridge"]'
 assert page.locator('.layout-toolbar [data-open-batch-scan]').count()==1
 assert page.locator('.layout-toolbar [data-open-pathfinder]').count()==0
 assert page.locator('.layout-toolbar .signature-explore').count()==1
 page.evaluate("document.querySelector('#tabs [data-tab=settings]').click()")
 assert page.locator('#settingsAppearance .theme-choice').is_visible()
 assert page.locator('.batch-settings-action').is_visible()
 page.screenshot(path=str(out/f'{engine.name}-settings.png'),timeout=120000,animations='disabled')
 assert not errors,errors
 print(f'PASS {engine.name} {width}x{height}: card borders, acquisition badges, portrait containment, alignment, settings')
 browser.close()
server.shutdown()
