"""Season 2 discovery restores normal ordering without editing the collection."""
import os,threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
root=Path(os.getenv('ANIIMO_TEST_ROOT',Path(__file__).resolve().parents[1]))
s=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
threading.Thread(target=s.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{s.server_port}/'
expect.set_options(timeout=18000)
with sync_playwright() as p:
    engine=os.getenv('ANIIMO_TEST_ENGINE','chromium')
    binary=os.getenv('ANIIMO_CHROMIUM_BINARY')
    b=getattr(p,engine).launch(**({'executable_path':binary} if engine=='chromium' and binary else {}))
    page=b.new_page(viewport={'width':390 if engine=='webkit' else 1366,'height':844},is_mobile=engine=='webkit',has_touch=True,service_workers='block')
    page.set_default_timeout(30000)
    page.route('**/*',lambda r:r.continue_() if r.request.url.startswith((url,'data:','blob:')) else r.abort())
    if 'id="beta-discord-sync"' in (root/'index.html').read_text():
        page.add_init_script("""localStorage.setItem('aniimo-companion-v1::discord-prompt-dismissed-v044','yes');
          localStorage.setItem('aniimo-beta-v02::username-prompt-seen','1')""")
    page.goto(url,wait_until='commit',timeout=90000)
    page.wait_for_function("typeof data==='object' && document.querySelector('#creatures article')")
    page.evaluate("""()=>{exploreWithoutSetup();closeDialog();data.collectionView.catalogSort='name';data.collectionView.formVisibility['Wavwal-basic']=false;setCollectionLayout('compact')}""")
    shelf=page.locator('#season2FirstLook')
    expect(shelf.locator('h2')).to_have_text('New in Season 2')
    expect(shelf).to_be_visible()
    assert page.evaluate("document.querySelector('#season2FirstLook').compareDocumentPosition(document.querySelector('#creatures'))&4")!=0
    assert shelf.locator('[data-form]').count()>=30
    assert shelf.evaluate('e=>e.getBoundingClientRect().height < 220'), 'the shelf must not lay out as a full column'
    assert shelf.locator('[data-form="Iris"]').count()==0
    tile=shelf.locator('[data-form=Malevsera]')
    expect(tile).to_be_visible()
    assert page.locator('#creatures article[data-species=Malevsera]').count()==0
    snapshot="""()=>JSON.stringify([data.creatures,data.items,data.builds,data.collectionView.formVisibility])"""
    old=page.evaluate(snapshot)
    page.locator('#search').fill('Malevsera')
    page.locator('#search').dispatch_event('input')
    expect(shelf).not_to_be_visible()
    expect(page.locator('#creatures article[data-species=Malevsera]')).to_be_visible()
    page.locator('#search').fill('')
    page.locator('#search').dispatch_event('input')
    tile.click()
    expect(page.locator('#dialog')).to_contain_text('Malevsera')
    page.evaluate('closeDialog()')
    expect(tile).to_have_count(0)
    expect(shelf.locator('[data-form=Frostwingel]')).to_have_count(1)
    expect(page.locator('#creatures article[data-species=Malevsera]')).to_have_count(1)
    assert page.evaluate(snapshot)==old
    page.reload(wait_until='commit',timeout=90000)
    expect(shelf.locator('[data-form=Frostwingel]')).to_have_count(1,timeout=45000)
    expect(tile).to_have_count(0)
    expect(page.locator('#creatures article[data-species=Malevsera]')).to_have_count(1)
    page.evaluate("exploreWithoutSetup();closeDialog()")
    shelf.get_by_role('button',name='Mark all seen').click()
    expect(shelf).not_to_be_visible()
    expect(page.locator('#otherFullCardGrid article[data-species=Wavwal-basic]')).to_have_count(1)
    assert not page.evaluate("data.creatures.find(x=>x.name==='Wavwal-basic').caught")
    page.reload(wait_until='commit',timeout=90000)
    page.wait_for_function("typeof data==='object' && document.querySelector('#creatures article')")
    expect(shelf).not_to_be_visible()
    page.evaluate("""()=>{exploreWithoutSetup();closeDialog();
       for(const c of data.creatures)c.favorite=c.name==='Inferlupa';
       data.creatures.find(c=>c.name==='Inferlupa').appearance={variant:'VI'};
       data.collectionView.favoritesOnly=true;document.querySelector('#search').value='';render();
    }""")
    photo=page.locator('#creatures article[data-species=Inferlupa] img.creature-art')
    if engine=='webkit':
        expect(photo).to_have_attribute('loading','eager')
        expect(photo).to_have_attribute('fetchpriority','high')
    photo.scroll_into_view_if_needed()
    photo.evaluate("e=>e.decode()")
    assert photo.evaluate("e=>e.naturalWidth>0&&e.getAttribute('src').startsWith('assets/artwork/')&&e.parentElement.classList.contains('has-live-portrait')")
    expect(photo.locator('..')).not_to_have_class('portrait-pending')
    assert page.evaluate("typeof artworkFrameCache!=='undefined' && artworkFrameCache.size===0")
    print(engine,'first-look exact forms, filters, no collection changes, persistent return to catalog and eager portrait without reframing',flush=True)
    b.close()
