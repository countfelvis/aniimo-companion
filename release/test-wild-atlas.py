"""The pictured Acquisition sheets hand off to the same native Atlas and keep exact form pins."""
import os,re,threading
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
root=Path(os.getenv('ANIIMO_TEST_ROOT',Path(__file__).resolve().parents[1]))
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
s=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
threading.Thread(target=s.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{s.server_port}/'
expect.set_options(timeout=16000)
with sync_playwright() as p:
    e=os.getenv('ANIIMO_TEST_ENGINE','chromium')
    binary=os.getenv('ANIIMO_CHROMIUM_BINARY')
    mobile=e=='webkit'
    b=getattr(p,e).launch(**({'executable_path':binary} if e=='chromium' and binary else {}))
    page=b.new_page(viewport={'width':390 if mobile else 1366,'height':844},is_mobile=mobile,has_touch=mobile,service_workers='block')
    page.set_default_timeout(35000)
    page.add_init_script("""for(const k of ['aniimo-companion-v1','aniimo-dev-v710rc426::aniimo-companion-dev-v155-data']) localStorage.setItem(k+'::portrait-style-choice-v1','yes');
      localStorage.setItem('aniimo-companion-v1::discord-prompt-dismissed-v044','yes');localStorage.setItem('aniimo-beta-v02::username-prompt-seen','1');""")
    def requests(r):
        if r.request.url.startswith('https://aniimo.th.gl/embed/maps/Idyll?'): r.fulfill(body='<p>Terrain fixture</p>',content_type='text/html')
        elif r.request.url.startswith((url,'data:','blob:')): r.continue_()
        else: r.abort()
    page.route('**/*',requests)
    page.goto(url,wait_until='commit',timeout=90000)
    page.wait_for_function("document.querySelector('#creatures article')&&typeof openBloomAtlas==='function'",timeout=90000)
    page.evaluate("exploreWithoutSetup();closeDialog();openAcquisition('Tempelody-coraldune')")
    d=page.locator('#dialog')
    expect(d.get_by_text('Sunset Shoals',exact=True)).to_have_count(1)
    expect(d.get_by_text('Restore all three Vein Corals',exact=True)).to_have_count(1)
    assert d.get_by_text('Wild spawn map',exact=True).count()==0
    assert not d.locator('details[data-acq-kind=evolution]').evaluate('el=>el.open')
    map_button=d.get_by_role('button',name='Show in World Atlas')
    map_button.click()
    atlas=page.get_by_role('dialog',name='World atlas')
    markers=atlas.get_by_label('Map marker layer')
    area=atlas.get_by_label('Jump to map area')
    frame=atlas.locator('iframe:not([hidden])')
    encounter=atlas.get_by_role('region',name='Selected encounter')
    expect(markers).to_have_value('wild')
    expect(area).to_have_value('Sunset Shoals')
    expect(frame).to_have_attribute('src',re.compile('center=-2036.15%2C2625.38.*types=aniimo_tempelody_coraldune_form'))
    expect(encounter).to_contain_text('4 mapped points')
    expect(encounter).to_contain_text('Area Rewind')
    atlas.get_by_role('button',name='Back to Acquisition').click()
    expect(map_button).to_be_focused()
    assert len(page.context.pages)==1
    page.evaluate("closeDialog();openAcquisition('Sugarslime-springwater')")
    d.get_by_role('button',name='Show in World Atlas').click()
    expect(area).to_have_value('Frostbound Reaches')
    expect(frame).to_have_attribute('src',re.compile('center=-3662.12%2C1815.12.*types=aniimo_sugarslime_springwater_form'))
    expect(encounter).to_contain_text('3 mapped points')
    atlas.get_by_role('button',name='Find wild Aniimo').click()
    field=atlas.get_by_role('searchbox',name='Search wild encounters')
    expect(field).to_be_focused()
    field.fill('coraldune tempelody')
    atlas.get_by_role('button',name=re.compile('Tempelody.*Coraldune')).click()
    expect(frame).to_have_attribute('src',re.compile('types=aniimo_tempelody_coraldune_form'))
    if mobile:
        page.set_viewport_size({'width':320,'height':720})
        assert atlas.locator('.live-atlas-routes').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
        assert atlas.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    atlas.get_by_role('button',name='Back to Acquisition').click()
    page.evaluate("closeDialog();openAcquisition('Ignitis-highland')")
    d.get_by_role('button',name='Show in World Atlas').click()
    expect(encounter).to_contain_text('No verified area jump')
    expect(frame).to_have_attribute('src',re.compile('types=aniimo_ignitis_highland_form'))
    atlas.get_by_role('button',name='Find wild Aniimo').click()
    atlas.get_by_role('searchbox',name='Search wild encounters').fill('sugarslime springwater')
    atlas.get_by_role('button',name=re.compile('Sugarslime.*Springwater')).click()
    expect(area).to_have_value('Frostbound Reaches')
    expect(frame).to_have_attribute('src',re.compile('types=aniimo_sugarslime_springwater_form'))
    coverage=page.evaluate("""()=>{const rows=['plains','isles'].flatMap(w=>aniimoWildRoutes(w));return {routes:rows.length,forms:new Set(rows.map(r=>r.creature)).size,layers:new Set(rows.filter(r=>r.layerType).map(r=>r.creature)).size};}""")
    assert coverage['forms']>90 and coverage['layers']>70,coverage
    print('coverage',coverage,flush=True)
    print(e,'both pictured exact forms, compact acquisition, native wild search, back focus and honest area fallback',flush=True)
    b.close()
