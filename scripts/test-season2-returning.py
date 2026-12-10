"""Smoke test returning forms and the caught-card layout through the app's controls."""
import os
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

ROOT=Path(__file__).resolve().parents[1]
support=ROOT/'scripts'/'test-season2-release.py'
ns={'__file__':str(support)}
exec(support.read_text().split('dev_server, dev =')[0],ns)
server,url=ns['serve'](Path(os.environ.get('ANIIMO_UI_ROOT',ROOT)))
forms={
 'Coraliz-grotto':'Shadow Trap','Jabster-reefspire':'Rockbreaker Spring Fist',
 'Eklue-snowfield':'Ice Arc Strike','Eklue-coastal':'Water Arc Strike',
 'Squashel-valley':'Shadow Fruit Shot','Squashel-coastal':'Windfruit Toss',
 'Sugarslime-mountain':'Sludge Vortex','Sugarslime-springwater':'Salt Vortex',
 'Buffby-valley':'Gale Force','Buffby-springwater':'Raging Tide Ram',
 'Gachapus-coastal':'Warning Bubble','Pouchwisp-coraldune':'Boulder Toss',
 'Pouchwisp-snowfield':'Chilling Gale Toss','Dewple-snowfield':'Iceburst Droplet','Dewple-coastal':'Darktide Dewdrop',
}

def check_caught(page,url,width):
    page.set_viewport_size({'width':width,'height':844})
    page.goto(url,wait_until='commit',timeout=90000)
    page.wait_for_function("typeof openPrismanaMarkPlanner==='function' && !!document.querySelector('#creatures article')",timeout=90000)
    page.evaluate("window.exploreWithoutSetup();closeDialog();setCollectionLayout('large');setCollectionRegion('all')")
    page.evaluate("""()=>{const search=document.getElementById('search');search.value='Wavwal';search.dispatchEvent(new Event('input',{bubbles:true}));}""")
    c=page.locator('#creatures article[data-species="Wavwal"]')
    expect(c).to_have_attribute('data-state','none')
    c.get_by_role('button',name='○ Not caught',exact=True).tap()
    expect(c).to_have_attribute('data-state','progress')
    box=c.locator('.rc5432-side-equipment')
    expect(box).to_be_visible()
    check="""c=>{
        const rect=e=>e.getBoundingClientRect(), a=rect(c), b=rect(c.querySelector('.rc5432-side-equipment')),
            m=rect(c.querySelector('.rc5430-main')), n=rect(document.getElementById('season2Preview'));
        return [a.bottom,b.top,b.bottom,m.bottom,n.top,b.height];
    }"""
    def bounds():
        a,t,b,m,n,h=c.evaluate(check)
        assert h>0 and b<=m+1 and m<=a+1 and a<=n+1,(width,a,t,b,m,n,h)
    bounds()
    skills=c.get_by_role('button',name='Skills for Wavwal · Prismana',exact=True)
    skills.tap()
    expect(skills).to_have_attribute('aria-expanded','true')
    bounds()
    skills.tap()
    expect(skills).to_have_attribute('aria-expanded','false')
    bounds()
    print(f'Caught-card layout: {width}px, Skills open and closed',flush=True)

try:
 with sync_playwright() as p:
    engine=os.environ.get('ANIIMO_TEST_ENGINE','webkit')
    args={'executable_path':os.environ['ANIIMO_CHROMIUM_PATH']} if engine=='chromium' and os.environ.get('ANIIMO_CHROMIUM_PATH') else {}
    b=getattr(p,engine).launch(**args)
    if engine=='webkit':
        for width in (390,360):
            page,errors=ns['local_page'](b,url,True)
            check_caught(page,url,width)
            assert not errors,errors
            page.close()
    page,errors=ns['local_page'](b,url,engine=='webkit')
    page.goto(url,wait_until='commit',timeout=90000)
    page.wait_for_function("typeof openPrismanaMarkPlanner==='function' && !!document.querySelector('#creatures article')",timeout=90000)
    page.evaluate("window.exploreWithoutSetup();closeDialog()")
    # All new portraits decode, and each variant has its own complete four-move list.
    assert page.evaluate("""async forms=>{
      const checks=await Promise.all(Object.entries(forms).map(async ([id,name])=>{
        const f=formFor(id), c=data.creatures.find(e=>e.name===id);
        const s=getFormGuideSkills6325(id).filter(e=>e.category==='Combat skill');
        const img=new Image();img.src=artManifest[id].Basic;await img.decode();
        return !!c&&!shownInCollection(c)&&f.stage==='Nova'&&!f.prismana&&
          img.naturalWidth>0&&s.length===4&&s.some(m=>m.name===name)&&acquisitionFor(id).length>0;
      }));return checks.every(Boolean);
    }""",forms)
    other=page.locator('#hiddenStarters')
    other.locator('summary').first.click()
    other.get_by_role('searchbox').fill('Reefspire')
    expect(other.locator('[data-species="Jabster-reefspire"] article, article[data-species="Jabster-reefspire"]').first).to_be_visible()
    page.evaluate("document.getElementById('season2Preview').open=true")
    season=page.locator('#season2Preview')
    expect(season.locator('[data-season-entry="frostwingel"] .s2-season-row')).to_be_visible()
    season.locator('[data-season-entry="frostwingel"] .s2-season-row').click()
    expect(season.locator('[data-season-entry="frostwingel"] .s2-season-details')).to_contain_text('Requires Student I')
    season.get_by_label('Filter seasonal acquisition').select_option('legendary-journey')
    expect(season.locator('.s2-season-entry')).to_have_count(1)
    season.locator('[data-season-entry="tempestra"] .s2-season-row').click()
    expect(season.locator('[data-season-entry="tempestra"] .s2-season-details')).to_contain_text('Echoes of the Sea')
    assert not errors,errors
    print(f'{engine}: 15 portraits, exact moves, Other Aniimo search, and season guide passed',flush=True)
    b.close()
finally:
 server.shutdown()
