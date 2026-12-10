"""Release safety checks; optional BETA_REFERENCE points to a checkout of current beta."""
import os, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BETA = os.environ.get("BETA_REFERENCE")
CANDIDATE = os.environ.get("BETA_CANDIDATE")
if CANDIDATE and not BETA:
    raise ValueError("BETA_CANDIDATE requires BETA_REFERENCE")

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

def serve(path):
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(path)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}/"

def local_page(browser, url, mobile):
    page = browser.new_page(viewport={"width": 390 if mobile else 1440, "height": 844 if mobile else 900},
                            device_scale_factor=2 if mobile else 1,
                            has_touch=mobile, is_mobile=mobile, service_workers="block")
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("**/*", lambda route: route.continue_()
               if route.request.url.startswith((url, "data:", "blob:")) else route.abort())
    return page, errors

dev_server, dev = serve(Path(CANDIDATE) if CANDIDATE else ROOT)
beta_server, beta = serve(BETA) if BETA else (None, None)
try:
    with sync_playwright() as p:
        engine = os.environ.get("ANIIMO_TEST_ENGINE", "chromium")
        args = {"executable_path": os.environ["ANIIMO_CHROMIUM_PATH"]} if engine == "chromium" and os.environ.get("ANIIMO_CHROMIUM_PATH") else {}
        browser = getattr(p, engine).launch(**args)
        mobile = engine == "webkit"
        if beta:
            print(f"{engine}: booting beta reference", flush=True)
            old, errors = local_page(browser, beta, mobile)
            old.goto(beta, wait_until="commit", timeout=90000)
            old.wait_for_function("typeof portableSnapshot36==='function' && typeof data==='object'", timeout=60000)
            fixture = old.evaluate("""() => {
                const profile=data.creatures.find(c=>c.name==='Scorchhowl');
                profile.caught=true; profile.favorite=true; profile.bound='Explosive Gauntlet';
                profile.boundItems=['Explosive Gauntlet']; profile.boundDisplay='Explosive Gauntlet';
                data.items['Explosive Gauntlet']=1;
                data.builds.Scorchhowl={level:60,stars:2,cp:2229,innate:[8,7,6,5,4,3],spent:[0,0,0,0,0,0],
                   bonuses:[0,0,0,0,0,0],recommended:[0,1],capafruit:false,inputMode:'before'};
                return portableSnapshot36();
            }""")
            old.close()
        print(f"{engine}: booting dev candidate", flush=True)
        page, errors = local_page(browser, dev, mobile)
        page.set_default_timeout(20000)
        if CANDIDATE:
            import json
            raw = {k:v for k,v in fixture.items() if k not in ("optionalFeatures", "optionalFeaturesSchema")}
            page.add_init_script("if(!localStorage.getItem('aniimo-companion-v1'))localStorage.setItem('aniimo-companion-v1',"
                                 +json.dumps(json.dumps(raw)) + ")")
        page.goto(dev, wait_until="commit", timeout=90000)
        page.wait_for_function("typeof openPrismanaMarkPlanner==='function' && !!document.querySelector('#creatures .creature')", timeout=90000)
        print(f"{engine}: dev rendered", flush=True)
        if not CANDIDATE:
            assert page.evaluate("""()=>{
                const original=window.render;
                let calls=0;
                window.render=(...args)=>{calls++;return original(...args)};
                try {
                    window.exploreWithoutSetup();
                    return calls===0 && document.getElementById("modal").classList.contains("hide")
                      && !document.getElementById("catchOnboarding").hidden;
                } finally { window.render=original }
            }"""), "Skipping setup rerendered the collection or did not show the reminder"
        else:
            page.evaluate("closeDialog()")
        if beta:
            if CANDIDATE:
                assert page.evaluate("SAVE_KEY==='aniimo-companion-v1' && returningBetaUser && !startupBlocked37")
                page.locator("#betaCloudLater").wait_for(state="visible")
                page.locator("#betaCloudLater").click()
                assert page.locator("#discordLogin").count()==1
            else:
                page.evaluate("v=>previewBackup(v,'Beta fixture import')", fixture)
                print(f"{engine}: applying fixture", flush=True)
                page.locator("#applyBackup").click()
            page.wait_for_function("typeof data==='object' && data.creatures.find(c=>c.name==='Scorchhowl')?.caught")
            page.reload(wait_until="commit", timeout=90000)
            page.wait_for_function("typeof openPrismanaMarkPlanner==='function'")
            assert page.evaluate("""() => {
                const c=data.creatures.find(c=>c.name==='Scorchhowl'), b=data.builds.Scorchhowl;
                return c.caught&&c.favorite&&c.bound==='Explosive Gauntlet'&&
                   data.items['Explosive Gauntlet']===1&&b.innate.join(',')==='8,7,6,5,4,3'&&b.cp===2229;
            }"""), "Beta export lost collection, inventory, binding or stats"
        else:
            page.evaluate("""()=>{
                const c=data.creatures.find(c=>c.name==='Scorchhowl');c.caught=true;
                data.builds.Scorchhowl={innate:[8,7,6,5,4,3],recommended:[0,1],capafruit:false,inputMode:'before'}
            }""")
        page.evaluate("""()=>{
            closeDialog();window.releaseCheckBefore=[JSON.stringify(data),localStorage.getItem(SAVE_KEY)];
            openPrismanaMarkPlanner('Scorchhowl');
        }""")
        print(f"{engine}: planner opened", flush=True)
        dialog=page.get_by_role("dialog",name="Prismana Mark planner")
        assert dialog.get_by_label("Load saved companion stats").input_value()=="Scorchhowl"
        assert dialog.get_by_label("ATK innate potential").input_value()=="8"
        assert dialog.get_by_label("REGEN innate potential").input_value()=="7"
        dialog.get_by_label("HP innate potential").fill("2")
        assert "8 marks" in dialog.locator(".s2-mark-result").inner_text()
        dialog.get_by_role("button",name="Close").click()
        assert page.evaluate("""()=>JSON.stringify(data)===releaseCheckBefore[0]
             && localStorage.getItem(SAVE_KEY)===releaseCheckBefore[1]"""),"Preview wrote to save"
        scanner=page.evaluate("""()=>{
          const scanner=aniimoBatchScanner, sample={values:[8,7,6,5,4,3],bonus:[1,0,2,0,0,0],arcs:[{value:2},{value:1}]};
          const d=scanner.draftFrom(sample);d.gold[0]=3;return {innate:d.vals,bonus:d.bonus,sourceArc:sample.arcs[0].value};
        }""")
        assert scanner=={"innate":[8,7,6,5,4,3],"bonus":[1,0,2,0,0,0],"sourceArc":2},scanner
        assert not errors,errors
        saved = "same-key beta save and guest fallback, " if CANDIDATE else "beta fixture import and reload, " if beta else ""
        print(f"PASS {engine}: boot, {saved}read-only planner and scanner correction")
        browser.close()
finally:
    if beta_server: beta_server.shutdown()
    dev_server.shutdown()
