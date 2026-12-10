"""Same-origin beta upgrade, isolated read-only rollback, offline fallback and re-upgrade."""
import argparse
import os
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

parser=argparse.ArgumentParser(description=__doc__)
for name in ('reference','candidate','recovery'):
    parser.add_argument(name,type=Path)
args=parser.parse_args()
roots={name:getattr(args,name).resolve() for name in ('reference','candidate','recovery')}
scope='/aniimo-companion-beta/'
state={'stage':'reference'}
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
    def end_headers(self):
        self.send_header('Cache-Control','no-cache')
        super().end_headers()
    def do_GET(self):
        if state.get('outage'):
            self.send_error(503,'Simulated beta origin outage')
        else:
            super().do_GET()
    def translate_path(self,path):
        suffix=urlsplit(path).path.removeprefix(scope)
        return str(roots[state['stage']]/suffix)
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}{scope}'
engine=os.getenv('ANIIMO_TEST_ENGINE','chromium')
binary=os.getenv('ANIIMO_CHROMIUM_BINARY')
opts={'executable_path':binary} if engine=='chromium' and binary else {}
snapshot="""ids=>Object.fromEntries(ids.map(id=>{
 const c=data.creatures.find(x=>x.name===id), b=data.builds[id];
 return [id,[c.caught,c.favorite,chosenAppearance(c),b.cp,b.innate, boundList(c)]];
}))"""
expected={
 'Inferlupa':[True,True,'VI',2498,[8,6,5,7,5,9],['Ferocious Fang']],
 'Malevsera':[True,True,'Shadow',2644,[9,7,6,8,5,9],['Waveguard Shield']],
 'Wavwal-tempest':[True,True,'Basic',2345,[4,6,8,7,6,5],['Ring of Tidal Surge']],
}
seed="""([rows,items])=>{for(const [id,[caught,favorite,look,cp,innate,bound]] of Object.entries(rows)){
 const c=data.creatures.find(x=>x.name===id);
 Object.assign(c,{caught,favorite,appearance:{variant:look},appearanceConfirmed:true,bound:bound[0],boundItems:bound,boundDisplay:bound[0],bindingReviewed:true});
 if(look!=='Basic'){const owned=unlockedLooks(c);if(!owned.includes(look))c.appearanceUnlocked=[...owned,look]}
 Object.assign(buildFor(id),{level:70,cp,innate,userConfirmedBuild:true});
 }
 Object.assign(data.items,items);save();}"""
import re
def version(root):
    return re.search(r'<span class="version-mark">([^<]+)</span>',(root/'index.html').read_text())[1]
reference_version=version(roots['reference'])
candidate_version=version(roots['candidate'])
cache_prefix='aniimo-beta-season2-'
candidate_worker=re.search(r"VERSION='aniimo-beta-season2-([^']+)'",(roots['candidate']/'sw.js').read_text())[1]
with sync_playwright() as p:
    b=getattr(p,engine).launch(**opts)
    context=b.new_context(viewport={'width':390 if engine=='webkit' else 1440,'height':844},is_mobile=engine=='webkit',has_touch=engine=='webkit',accept_downloads=True)
    external=[]
    def route(r):
        if r.request.url.startswith((url,'blob:','data:')): r.continue_()
        else: external.append((state['stage'],r.request.url));r.abort()
    context.route('**/*',route)
    page=context.new_page()
    page.set_default_timeout(30000)
    def boot(version):
        page.goto(url,wait_until='commit',timeout=90000)
        page.wait_for_function("typeof data!=='undefined'&&data&&!!document.querySelector('#creatures article')",timeout=90000)
        expect(page.locator('.app-header .version-mark').first).to_have_text(version)
        prompt=page.locator('#betaCloudLater')
        if prompt.is_visible(): prompt.click()
    def worker(name):
        page.evaluate("async()=>{const r=await navigator.serviceWorker.getRegistration();if(r)await r.update().catch(()=>{})}")
        page.wait_for_function("""async([name,prefix])=>{
            const keys=(await caches.keys()).filter(k=>k.startsWith(prefix)&&k!==prefix+'portrait-webp-v1');
            return !!navigator.serviceWorker.controller&&keys.length===1&&keys[0]===prefix+name;
        }""",arg=[name,cache_prefix],timeout=70000)
    def recovery():
        page.goto(url,wait_until='domcontentloaded',timeout=90000)
        expect(page.get_by_role('heading',name='Collection recovery')).to_be_visible()
    boot(reference_version)
    old={name:expected[name] for name in ['Inferlupa']}
    page.evaluate(seed,[old,{'Ferocious Fang':2}])
    assert page.evaluate(snapshot,list(old))==old
    state['stage']='candidate'
    boot(candidate_version)
    assert page.evaluate(snapshot,list(old))==old
    worker(candidate_worker)
    page.evaluate('exploreWithoutSetup();closeDialog()')
    entry=page.locator('.signature-explore').first
    # The Collection can still be in its welcome layout; verify the actual Atlas entry handler.
    entry.evaluate('b=>b.click()')
    expect(page.get_by_role('button',name='Atlas',exact=True)).to_have_attribute('aria-pressed','true')
    page.get_by_role('button',name='Close Pathfinder').click()
    items={'Ferocious Fang':2,'Waveguard Shield':3,'Ring of Tidal Surge':1}
    page.evaluate(seed,[expected,items])
    boot(candidate_version)
    assert page.evaluate(snapshot,list(expected))==expected
    disk=page.evaluate("Object.fromEntries(Object.entries(localStorage))")
    raw=disk['aniimo-companion-v1']
    assert 'Wavwal-tempest' in raw
    print(engine,'current beta → exact candidate; old save, new forms and Atlas verified',flush=True)
    state['stage']='recovery'
    recovery()
    worker('recovery1')
    expect(page.locator('#caught')).to_contain_text('Inferlupa')
    expect(page.locator('#caught')).to_contain_text('Malevsera')
    expect(page.locator('#caught')).to_contain_text('Wavwal · Tempest')
    expect(page.locator('#caught')).to_contain_text('Appearance: Shadow')
    expect(page.locator('#caught')).to_contain_text('2644 CP')
    expect(page.locator('#caught')).to_contain_text('ATK 9')
    page.get_by_text('Held item inventory').click()
    expect(page.locator('#items')).to_contain_text('Waveguard Shield ×3')
    page.get_by_label('Find an Aniimo').fill('tempest wavwal')
    expect(page.locator('#caught li')).to_have_count(1)
    expect(page.locator('#caught')).to_contain_text('Bound: Ring of Tidal Surge')
    with page.expect_download() as info:
        page.get_by_role('button',name='Download local save').click()
    assert info.value.path().read_bytes()==raw.encode()
    assert page.evaluate("Object.fromEntries(Object.entries(localStorage))")==disk
    assert not [entry for entry in external if entry[0]=='recovery'],external
    # WebKit's automation transport bypasses worker navigations in simulated offline mode.
    # Test the same worker cache fallback by failing the origin itself.
    if engine=='webkit': state['outage']=True
    else: context.set_offline(True)
    recovery()
    expect(page.locator('#caught')).to_contain_text('Wavwal · Tempest')
    assert page.evaluate("Object.fromEntries(Object.entries(localStorage))")==disk
    if engine=='webkit': state['outage']=False
    else: context.set_offline(False)
    print(engine,'rollback opens both seasons, works offline, exports original bytes and makes no account or save writes',flush=True)
    state['stage']='candidate'
    boot(candidate_version)
    worker(candidate_worker)
    assert page.evaluate(snapshot,list(expected))==expected
    assert page.evaluate("keys=>Object.fromEntries(keys.map(k=>[k,data.items[k]]))",list(items))==items
    context.close()
    state['stage']='recovery'
    guest=b.new_page(service_workers='block')
    guest.goto(url)
    expect(guest.get_by_role('status')).to_contain_text('No local save')
    expect(guest.get_by_role('button',name='Download local save')).to_be_hidden()
    guest.evaluate("localStorage.setItem('aniimo-companion-v1','{broken')")
    guest.reload()
    expect(guest.get_by_role('status')).to_contain_text('cannot be previewed')
    expect(guest.get_by_role('button',name='Download local save')).to_be_visible()
    assert guest.evaluate("localStorage.getItem('aniimo-companion-v1')")=='{broken'
    print(engine,'re-upgrade preserved both seasons and items; empty and malformed saves stay untouched',flush=True)
    b.close()
server.shutdown()
