"""The marked regional images have source padding and fit their entire silhouette."""
import os,threading
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
root=Path(os.getenv('ANIIMO_TEST_ROOT',Path(__file__).resolve().parents[1]))
s=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
threading.Thread(target=s.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{s.server_port}/'
circled={
 'Coraliz-grotto':[365,281,11,10,327,273],
 'Eklue-snowfield':[378,284,72,69,315,274],
 'Eklue-coastal':[377,285,74,69,308,273],
}
fits="""(e,[w,h,l,t,r,b])=>{
 const area=e.querySelector('.first-look-art').getBoundingClientRect();
 const img=e.querySelector('img'),rect=img.getBoundingClientRect();
 const x=rect.left+rect.width*l/w,y=rect.top+rect.height*t/h;
 const right=rect.left+rect.width*r/w,bottom=rect.top+rect.height*b/h;
 return [x-area.left,y-area.top,area.right-right,area.bottom-bottom,bottom-y,right-x,img.naturalWidth,img.naturalHeight];
}"""
with sync_playwright() as p:
    engine=os.getenv('ANIIMO_TEST_ENGINE','chromium')
    binary=os.getenv('ANIIMO_CHROMIUM_BINARY')
    mobile=engine=='webkit'
    b=getattr(p,engine).launch(**({'executable_path':binary} if engine=='chromium' and binary else {}))
    page=b.new_page(viewport={'width':390 if mobile else 1366,'height':844},is_mobile=mobile,has_touch=mobile,service_workers='block')
    page.set_default_timeout(30000)
    page.add_init_script("""for(const k of ['aniimo-companion-v1','aniimo-dev-v710rc426::aniimo-companion-dev-v155-data']) localStorage.setItem(k+'::portrait-style-choice-v1','yes');
      localStorage.setItem('aniimo-companion-v1::discord-prompt-dismissed-v044','yes');localStorage.setItem('aniimo-beta-v02::username-prompt-seen','1');""")
    page.route('**/*',lambda r:r.continue_() if r.request.url.startswith((url,'blob:','data:')) else r.abort())
    page.goto(url,wait_until='commit',timeout=90000)
    page.wait_for_function("document.querySelector('#season2FirstLook [data-shelf-fit=measured]')&&typeof render==='function'",timeout=90000)
    page.evaluate('exploreWithoutSetup();closeDialog()')
    shelf=page.locator('#season2FirstLook')
    for width in ([390,320] if mobile else [1366]):
        if mobile: page.set_viewport_size({'width':width,'height':844})
        for id,box in circled.items():
            tile=shelf.locator(f'[data-form="{id}"]')
            tile.evaluate('e=>{e.querySelector("img").loading="eager";e.scrollIntoView({block:"nearest",inline:"center"})}')
            page.wait_for_function('id=>document.querySelector(`[data-form="${id}"] img`)?.naturalWidth>0',arg=id)
            expect(tile.locator('.first-look-art')).to_have_attribute('data-shelf-fit','measured')
            margins=tile.evaluate(fits,box)
            assert min(margins[:4])>=4 and margins[4]>45 and margins[-2:]==box[:2],(engine,width,id,margins)
        assert shelf.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    if mobile and os.getenv('ANIIMO_CAPTURE'):
        page.set_viewport_size({'width':390,'height':844})
        shelf.locator('[data-form="Coraliz-grotto"]').evaluate('e=>e.scrollIntoView({block:"nearest",inline:"start"})')
        page.screenshot(path=os.environ['ANIIMO_CAPTURE'])
    page.evaluate("""()=>{const c=data.creatures.find(x=>x.name==='Frostwingel');c.caught=true;c.appearance={variant:'VI'};render()}""")
    tile=shelf.locator('[data-form=Frostwingel]')
    tile.evaluate('e=>{e.querySelector("img").loading="eager";e.scrollIntoView({block:"nearest",inline:"center"})}')
    expect(tile.locator('img')).to_have_attribute('src','portrait-packs/season2-v1/frostwingel-prismana-sparkling-06.webp')
    expect(tile.locator('.first-look-art')).to_have_attribute('data-shelf-fit','measured')
    box=tile.evaluate("""e=>{const a=aniimoAppearanceBounds('Frostwingel','VI'),i=e.querySelector('img');const w=i.naturalWidth,h=i.naturalHeight;return [w,h,a[0]*w,a[1]*h,a[2]*w,a[3]*h]}""")
    assert min(tile.evaluate(fits,box)[:4])>=4
    page.evaluate("""()=>{const c=data.creatures.find(x=>x.name==='Buffby-valley');c.caught=true;c.appearance={variant:'VI'};render()}""")
    expect(shelf.locator('[data-form="Buffby-valley"]')).to_contain_text('Type VI art pending')
    expect(shelf.locator('[data-form="Buffby-valley"] img')).to_have_count(0)
    print(engine,'full-tail Coraliz and both Eklue wings fit; exact Sparkling frame also fits; unverified variant stays pending',flush=True)
    b.close()
