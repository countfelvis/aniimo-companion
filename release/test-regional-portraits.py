"""Exact regional defaults decode as full-body frames; shelf is larger but still fits a phone."""
import os, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
root=Path(os.getenv('ANIIMO_TEST_ROOT',Path(__file__).resolve().parents[1]))
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
s=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
threading.Thread(target=s.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{s.server_port}/'
wanted=[('Buffby-valley',1061301,316,303),('Buffby-springwater',1061302,318,306),('Squashel-valley',1051201,318,356),('Squashel-coastal',1051202,317,356),('Malevsera-seacliff',1042301,223,368)]
expect.set_options(timeout=18000)
with sync_playwright() as p:
    engine=os.getenv('ANIIMO_TEST_ENGINE','chromium')
    binary=os.getenv('ANIIMO_CHROMIUM_BINARY')
    mobile=engine=='webkit'
    b=getattr(p,engine).launch(**({'executable_path':binary} if engine=='chromium' and binary else {}))
    page=b.new_page(viewport={'width':390 if mobile else 1366,'height':844},is_mobile=mobile,has_touch=mobile,service_workers='block')
    page.set_default_timeout(35000)
    page.add_init_script("""for(const k of ['aniimo-companion-v1','aniimo-dev-v710rc426::aniimo-companion-dev-v155-data']) localStorage.setItem(k+'::portrait-style-choice-v1','yes');
       localStorage.setItem('aniimo-companion-v1::discord-prompt-dismissed-v044','yes');localStorage.setItem('aniimo-beta-v02::username-prompt-seen','1');""")
    page.route('**/*',lambda r:r.continue_() if r.request.url.startswith((url,'blob:','data:')) else r.abort())
    page.goto(url,wait_until='commit',timeout=90000)
    page.wait_for_function("document.querySelector('#season2FirstLook [data-form]')&&typeof render==='function'",timeout=90000)
    page.evaluate('exploreWithoutSetup();closeDialog()')
    shelf=page.locator('#season2FirstLook')
    expect(shelf).to_be_visible()
    for id,game_id,w,h in wanted:
        card=shelf.locator(f'[data-form="{id}"]')
        expect(card).to_have_count(1)
        img=card.locator('img')
        expect(img).to_have_attribute('src',f'assets/portraits-hd/{id.lower()}-season2.webp')
        assert page.evaluate('id=>formFor(id).gameFormId',id)==game_id
        card.evaluate('e=>e.scrollIntoView({block:"nearest",inline:"center"})')
        img.evaluate("e=>e.loading='eager'")
        page.wait_for_function('([id,w,h])=>{const e=document.querySelector(`[data-form="${id}"] img`);return e?.naturalWidth===w&&e.naturalHeight===h}',arg=[id,w,h],timeout=30000)
        assert card.locator('.first-look-art').evaluate('e=>e.getBoundingClientRect().height')>=75
        expect(card.get_by_text('Artwork pending')).to_have_count(0)
    if mobile:
        shelf.locator('[data-form="Buffby-valley"]').evaluate('e=>e.scrollIntoView({block:"nearest",inline:"start"})')
        if os.getenv('ANIIMO_CAPTURE'): page.screenshot(path=os.environ['ANIIMO_CAPTURE'])
        page.set_viewport_size({'width':320,'height':720})
        assert shelf.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
        assert shelf.evaluate('e=>e.getBoundingClientRect().height<210')
    tile=shelf.locator('[data-form="Squashel-coastal"]')
    tile.click()
    expect(page.locator('#dialog')).to_contain_text('Coastal')
    expect(tile).to_have_count(0)
    assert not page.evaluate("data.creatures.find(c=>c.name==='Squashel-coastal').caught")
    coverage=page.evaluate("""()=>{
      const rows=data.creatures.filter(c=>formFor(c.name)?.catalogAddedIn===2);
      let verified=0,missing=0,wrong=[];
      for(const c of rows)for(const v of appearanceOptionsFor(c).slice(1)){
        const f=formFor(c.name),src=builtInArt(c,v);
        const entry={...c,appearance:{variant:v}};
        if(src){
          verified++;
          if(!(src.includes('/'+f.gameFormId+'/')||src.startsWith('portrait-packs/season2-v1/'+f.species.toLowerCase()+'-prismana-'))||activePortraitFor(entry)!==artFor(entry,v))wrong.push([c.name,v,src]);
        }else{
          missing++;
          if(activePortraitFor(entry)||portraitFor(entry).includes('<img'))wrong.push([c.name,v,'unverified fallback']);
        }
      }
      return {verified,missing,wrong};
    }""")
    assert coverage=={'verified':445,'missing':65,'wrong':[]},coverage
    page.evaluate('''closeDialog();openAppearance('Squashel-coastal')''')
    gallery=page.locator('#appearanceGallery')
    expect(gallery.locator('[data-preview-look=VI]')).to_contain_text('Artwork not yet verified')
    expect(gallery.locator('[data-preview-look=VI] img')).to_have_count(0)
    expect(gallery.locator('[data-preview-look=Basic] img')).to_have_attribute('src','assets/portraits-hd/squashel-coastal-season2.webp')
    print(engine,'five exact regional portraits decode; larger shelf fits the screen and preserves form behavior',flush=True)
    b.close()
