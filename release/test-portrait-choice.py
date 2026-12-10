"""The three portrait choices work both during setup and on a returning visit."""
import os, threading
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from playwright.sync_api import sync_playwright,expect
root=Path(os.getenv('ANIIMO_TEST_ROOT',Path(__file__).resolve().parents[1]))
beta='id="beta-discord-sync"' in (root/'index.html').read_text()
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
s=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
threading.Thread(target=s.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{s.server_port}/'
def settings(page):
    return page.locator('#settings [data-portrait-choice]')
expect.set_options(timeout=15000)
with sync_playwright() as p:
    engine=os.getenv('ANIIMO_TEST_ENGINE','chromium')
    binary=os.getenv('ANIIMO_CHROMIUM_BINARY')
    mobile=engine=='webkit'
    b=getattr(p,engine).launch(**({'executable_path':binary} if engine=='chromium' and binary else {}))
    def start(legacy=False):
        page=b.new_page(viewport={'width':390 if mobile else 1366,'height':844},is_mobile=mobile,has_touch=mobile,service_workers='block')
        page.set_default_timeout(30000)
        page.route('**/*',lambda r:r.continue_() if r.request.url.startswith((url,'blob:','data:')) else r.abort())
        if beta:
            page.add_init_script("localStorage.setItem('aniimo-companion-v1::discord-prompt-dismissed-v044','yes')")
        if legacy:
            key='aniimo-companion-v1' if beta else 'aniimo-dev-v710rc426::aniimo-companion-dev-v155-data'
            page.add_init_script(f"if(!localStorage.getItem('portrait-fixture')){{localStorage.setItem('portrait-fixture','yes');localStorage.setItem('{key}::portrait-backgrounds','off');localStorage.setItem('{key}::portrait-focus','on');}}")
        page.goto(url,wait_until='commit',timeout=90000)
        page.wait_for_function("document.querySelector('#collectionPortraitChoices [data-portrait-preview]')&&typeof openFirstCollectionSetup==='function'")
        return page
    def selected(page,bg,focus):
        expect(page.locator('html')).to_have_attribute('data-portrait-backgrounds',bg)
        expect(page.locator('html')).to_have_attribute('data-portrait-focus',focus)
    fresh=start()
    fresh.evaluate("exploreWithoutSetup();closeDialog();openFirstCollectionSetup()")
    choices=fresh.locator('#dialog [data-portrait-preview]')
    expect(choices).to_have_count(3)
    expect(fresh.locator('#modal')).not_to_have_class('hide')
    expect(fresh.locator('#dialog [data-quick-upload]')).to_have_count(1)
    choices.filter(has_text='Plain backdrop').evaluate('button=>button.click()')
    selected(fresh,'off','off')
    expect(fresh.locator('#dialog [data-portrait-preview=basic]')).to_have_attribute('aria-pressed','true')
    fresh.evaluate('closeDialog()')
    expect(fresh.locator('#collectionPortraitChoices')).to_be_hidden()
    fresh.reload(wait_until='commit',timeout=90000)
    fresh.wait_for_function("typeof render==='function'&&document.querySelector('#creatures article')")
    selected(fresh,'off','off')
    expect(fresh.locator('#collectionPortraitChoices')).to_be_hidden()
    fresh.close()
    returning=start(True)
    returning.evaluate('exploreWithoutSetup();closeDialog()')
    inline=returning.locator('#collectionPortraitChoices')
    expect(inline).to_be_visible()
    expect(inline.locator('[data-portrait-preview=basic]')).to_have_attribute('aria-pressed','true')
    selected(returning,'off','on')
    assert inline.locator('img').count()==3
    inline.locator('[data-portrait-preview=thematic]').click()
    selected(returning,'on','off')
    expect(inline).to_be_hidden()
    returning.evaluate("document.querySelector('#settings [data-portrait-choice=focus]').click()")
    selected(returning,'on','on')
    returning.reload(wait_until='commit',timeout=90000)
    returning.wait_for_function("typeof render==='function'&&document.querySelector('#creatures article')")
    selected(returning,'on','on')
    expect(inline).to_be_hidden()
    returning.close()
    keep=start(True);keep.evaluate('exploreWithoutSetup();closeDialog()')
    keep.locator('#collectionPortraitChoices [data-portrait-later]').click()
    selected(keep,'off','on')
    expect(keep.locator('#collectionPortraitChoices')).to_be_hidden()
    print(engine,'Quick Start, existing style preselected, all three styles and Keep current persist',flush=True)
    b.close()
