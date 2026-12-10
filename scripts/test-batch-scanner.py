"""Twenty-photo queue fixture. UI runs normally, recognition output is controlled."""
import os, struct, threading, zlib
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
root=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
def photo(i):
    def chunk(kind,data):
        return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data))
    header=struct.pack('>IIBBBBB',64,48,8,2,0,0,0)
    pixels=zlib.compress((b'\0'+bytes([i,75,100])*64)*48)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',pixels)+chunk(b'IEND',b'')
photos=[dict(name=f'photo-{i:02}.png',mimeType='image/png',buffer=photo(1 if i==4 else i)) for i in range(20)]

try:
 with sync_playwright() as p:
    engine=os.environ.get('ANIIMO_TEST_ENGINE','chromium')
    path=os.environ.get('ANIIMO_CHROMIUM_PATH')
    mobile=engine=='webkit'
    args={'executable_path':path} if path and not mobile else {}
    browser=getattr(p,engine).launch(**args)
    page=browser.new_page(viewport={'width':390 if mobile else 1440,'height':844},service_workers='block',
                          has_touch=mobile,is_mobile=mobile)
    page.set_default_timeout(25000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.route('**/*',lambda r:r.continue_() if r.request.url.startswith((url,'blob:','data:')) else r.abort())
    page.goto(url,wait_until='commit',timeout=90000)
    page.wait_for_function("typeof openAniimoBatchScanner==='function' && !!document.querySelector('#creatures article')",timeout=90000)
    page.evaluate("""()=>{
      window.exploreWithoutSetup();closeDialog();
      const c=data.creatures.find(x=>x.name==='Frostwingel');
      c.caught=true;const b=buildFor(c.name);
      Object.assign(b,{cp:700,userConfirmedBuild:true});
      save();
      window.aniimoSparklingMatch=async (_,ids)=>ids.includes('Wavwal-tempest')?{id:'Wavwal-tempest',appearance:'III'}:null;
      window.scans=0;window.workers=0;window.stops=0;
      scanAniimoScreenshot=async (img,progress,{session})=>{
        if(!session.worker){window.workers++;session.worker={terminate:async()=>{window.stops++}}}
        const n=window.scans++;
        if(n===0)await new Promise(done=>window.releaseScan=done);
        progress('Reading values');
        const identity=['Frostwingel Prismana','Malevsera Prismana','Wavwal','Jargoyle Snowfield'][n]||'No match';
        return {kind:'capabilities',identity,values:[5,5,5,5,5,5],bonus:[n===3?null:0,0,0,0,0,0],level:60,stars:2,spent:0,cp:1234,arcs:[]};
      };
    }""")
    assert page.evaluate("aniimoBatchScanner.identify('Wavwal basic attack').target")== ''
    assert page.evaluate("aniimoBatchScanner.identify('Wavwal Basic Form').target")== 'Wavwal-basic'
    page.evaluate('openAniimoBatchScanner()')
    d=page.get_by_role('dialog',name='Import screenshots')
    d.locator('[data-batch-files]').set_input_files(photos)
    page.wait_for_function('typeof releaseScan==="function"')
    d.get_by_role('button',name='Stop after this photo').click()
    page.evaluate('releaseScan()')
    expect(d.locator('[data-batch-status]')).to_contain_text('Paused.')
    assert 1<=page.evaluate('scans')<19
    d.get_by_role('button',name='Resume scanning').click()
    expect(d.locator('[data-batch-status]')).to_contain_text('Scan complete.',timeout=35000)
    assert page.evaluate('scans===19 && workers===2 && stops===2')
    summary=d.locator('[data-batch-summary]')
    expect(summary).to_have_text('20 photos · 2 ready · 17 to review · 1 duplicate · 0 saved')
    assert page.evaluate("!data.creatures.find(x=>x.name==='Malevsera').caught")
    replace=d.get_by_role('checkbox',name='Allow the listed replacements')
    expect(replace).not_to_be_checked()
    expect(d.locator('[data-batch-replace]')).to_contain_text('Frostwingel')
    expect(d.locator('[data-batch-apply]')).to_have_text('Save 1 ready result')
    d.locator('[data-batch-apply]').click()
    assert page.evaluate('data.builds.Malevsera.cp===1234 && data.builds.Frostwingel.cp===700 && rc392Persisted()')
    d.get_by_role('button',name='Undo last save').click()
    assert page.evaluate("!data.creatures.find(x=>x.name==='Malevsera').caught && data.builds.Frostwingel.cp===700")
    d.get_by_role('button',name='Needs review',exact=True).click()
    wav=d.locator('.batch-row').filter(has_text='photo-02.png')
    wav.get_by_role('button',name='Review',exact=True).click()
    expect(wav.locator('.batch-candidates img')).to_have_count(4)
    wav.locator('.batch-editor').get_by_role('button',name='Done',exact=True).click()
    wav.get_by_role('button',name='Use Wavwal · Tempest · Type III').click()
    assert page.evaluate("!data.creatures.find(c=>c.name==='Wavwal-tempest').appearanceConfirmed")
    jar=d.locator('.batch-row').filter(has_text='Jargoyle · Snowfield')
    jar.get_by_role('button',name='Review',exact=True).click()
    expect(jar.locator('.batch-fields input')).to_have_count(1)
    field=jar.get_by_label('Attack · Cyan')
    expect(field).to_have_value('')
    field.focus()
    expect(jar.locator('canvas')).to_be_visible()
    field.fill('0')
    jar.get_by_role('button',name='Done',exact=True).last.click()
    expect(d.locator('[data-batch-apply]')).to_have_text('Save 3 ready results')
    replace.check()
    expect(d.locator('[data-batch-apply]')).to_have_text('Save 4 ready results')
    d.locator('[data-batch-apply]').click()
    assert page.evaluate("""()=>{
      return ['Frostwingel','Malevsera','Jargoyle-snowfield','Wavwal-tempest'].every(n=>
        data.creatures.find(c=>c.name===n).caught&&data.builds[n].cp===1234)&&rc392Persisted()
    }""")
    assert page.evaluate("chosenAppearance(data.creatures.find(c=>c.name==='Wavwal-tempest'))==='III'")
    assert d.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    assert not errors,errors
    print(engine+': 20-photo import, pause/resume, duplicate, exact form, cyan exception, overwrite opt-in, save, undo passed')
finally:
 server.shutdown()
