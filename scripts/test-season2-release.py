"""Release safety checks; optional BETA_REFERENCE points to a checkout of current beta."""
import os, re, threading
from datetime import datetime
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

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

def check_season2_gallery(browser, url, mobile, engine):
    page,errors=local_page(browser,url,mobile)
    page.set_default_timeout(20000)
    page.goto(url,wait_until="commit",timeout=90000)
    page.wait_for_function("typeof openPrismanaMarkPlanner==='function' && !!document.querySelector('#creatures article')",timeout=90000)
    page.evaluate("window.exploreWithoutSetup();closeDialog();document.querySelector('[data-portrait-choice=basic]').click()")
    expect(page.locator("html")).to_have_attribute("data-portrait-backgrounds","off")
    page.evaluate("setCollectionLayout('large')")
    mark=page.get_by_role('button',name='Mark all seen')
    if mark.is_visible(): mark.click()
    scene=page.locator('#creatures article[data-species="Malevsera"] .art-window')
    if scene.count():
        expect(scene).to_have_css("background-image","none")
    page.evaluate("openCollectionForms('Malevsera')")
    expect(page.locator("#dialog .collection-form-thumb").first).to_have_css("background-image","none")
    page.evaluate("previewCollectionForm('Malevsera')")
    expect(page.locator(".collection-preview-scope .art-window")).to_have_css("background-image","none")
    page.evaluate("closeDialog()")
    gallery=page.locator("#appearanceGallery")
    expected_looks=["Basic","I","II","III","IV","V","VI","VII","VIII","IX","X","Dazzling","Shadow"]
    for name, variant, number in (("Frostwingel","I","01"),("Malevsera","Shadow","12")):
        page.evaluate("""(name)=>{
            data.creatures.find(c=>c.name===name).caught=true;
            window.rc16Guide=null;openAppearance(name);
        }""",name)
        expect(gallery.locator(".appearance-select-photo img")).to_have_count(13)
        assert gallery.locator(".appearance-select-photo").evaluate_all(
            "(items) => items.map(e=>e.dataset.previewLook)"
        )==expected_looks
        assert gallery.locator(".appearance-select-photo img").evaluate_all("""async nodes => {
            nodes.forEach(img=>img.loading='eager');
            const decoded=await Promise.all(nodes.map(img=>img.decode().then(()=>img.naturalWidth===544)));
            return decoded.every(Boolean) && new Set(nodes.map(img=>img.getAttribute('src'))).size===13;
        }""")
        assert gallery.locator(".appearance-select-photo").evaluate_all("""items => {
            const color=getComputedStyle(items[0]).backgroundColor;
            return items.every(e=>getComputedStyle(e).backgroundImage==='none'
                && getComputedStyle(e).backgroundColor===color);
        }"""), "Basic must use the same plain backdrop on every type"
        pick=gallery.locator(f'[data-preview-look="{variant}"]')
        if mobile: pick.tap()
        else: pick.click()
        preview=page.get_by_role("dialog",name="Appearance preview")
        path=f"portrait-packs/season2-v1/{name.lower()}-prismana-sparkling-{number}.webp"
        expect(preview.locator("img")).to_have_attribute("src",path)
        assert preview.locator(".rc342-preview-panel").evaluate("(e)=>getComputedStyle(e).backgroundImage")== "none"
        apply_look=preview.get_by_role("button",name="Mark owned & set active")
        if mobile: apply_look.tap()
        else: apply_look.click()
        expect(page.locator("#rc18Active")).to_contain_text("2 of 13 unlocked")
        page.evaluate("closeDialog()")
        expect(page.locator(f'#creatures article[data-species="{name}"] img.creature-art')).to_have_attribute("src",path)
    page.reload(wait_until="commit",timeout=90000)
    page.wait_for_function("typeof openPrismanaMarkPlanner==='function' && !!document.querySelector('#creatures article')",timeout=90000)
    expect(page.locator("html")).to_have_attribute("data-portrait-backgrounds","off")
    expect(page.locator('[data-portrait-choice="basic"]')).to_have_attribute("aria-pressed","true")
    assert page.evaluate("""()=>{
        const c=data.creatures.find(x=>x.name==='Malevsera');
        return c.caught&&chosenAppearance(c)==='Shadow'&&unlockedLooks(c).includes('Shadow');
    }""")
    page.evaluate("""()=>{
        closeDialog();document.querySelector('[data-portrait-choice=focus]').click();
        window.rc16Guide=null;openAppearance('Malevsera');
    }""")
    expect(page.locator("html")).to_have_attribute("data-portrait-backgrounds","on")
    if mobile:
        page.wait_for_function("""()=>getComputedStyle(document.querySelector(
            '#appearanceGallery .appearance-select-photo')).backgroundImage.includes('url(')""",timeout=6000)
    page.evaluate("closeDialog();window.scrollTo(0,0)")
    assert not errors,errors
    print(f"{engine}: all 26 portraits, Basic/themed backgrounds and appearance save passed",flush=True)
    page.close()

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
        if not CANDIDATE:
            mark=page.get_by_role('button',name='Mark all seen')
            if mark.is_visible(): mark.click()
            added = ("Scrubbit","Squashel","Eklue","Wavwal","Streap","Jartillary","Stashix","Stromp")
            basic = ("Frostwingel","Malevsera","Wavwal","Jartillary","Streap","Stromp","Stashix","Jargoyle","Tempelody")
            variants = {
                "Malevsera-seacliff":"Volt Hustle","Wavwal-tempest":"Sand Surge",
                "Jargoyle-snowfield":"Freezing Grapple","Tempelody-coraldune":"Breaking Wave",
                "Stashix-coraldune":"Rock the Reef","Stashix-nighttime":"You've Been Warned",
            }
            forms = ("Frostwingel", "Malevsera", *added, *(name+"-basic" for name in basic), *variants)
            page.evaluate("""(forms)=>{
                closeDialog();
                const before=JSON.parse(JSON.stringify(data));
                before.creatures=before.creatures.filter(c=>!forms.includes(c.name));
                const c=before.creatures.find(c=>c.name==='Scorchhowl');
                c.caught=true;c.favorite=true;c.bound='Explosive Gauntlet';
                before.items['Explosive Gauntlet']=2;
                localStorage.setItem(SAVE_KEY,JSON.stringify(before));
            }""", list(forms))
            page.reload(wait_until="commit", timeout=90000)
            page.wait_for_function("typeof openPrismanaMarkPlanner==='function' && !!document.querySelector('#creatures .creature')", timeout=90000)
            assert page.evaluate("""(forms)=>{
                const old=data.creatures.find(c=>c.name==='Scorchhowl');
                return !startupBlocked37&&valid(data)&&old.caught&&old.favorite&&old.bound==='Explosive Gauntlet'
                 &&data.items['Explosive Gauntlet']===2&&data.builds.Scorchhowl.innate[0]===8
                 &&!data.creatures.some(c=>/^Malangel(?:-|$)/.test(c.name))
                 &&forms.every(name=>data.creatures.filter(c=>c.name===name&&!c.caught&&c.bound===null).length===1);
            }""", list(forms)), "Season 2 catalog migration changed the existing save"
            page.evaluate("closeDialog(); setCollectionRegion('all')")
            page.clock.set_fixed_time(datetime.fromisoformat("2026-12-10T10:00:00+00:00"))
            screenshot_dir=os.environ.get("ANIIMO_CARD_QA_DIR")
            for name, role, acquisition, move, skill_id, ep, cooldown in (
                ("Frostwingel", "DPS", "Companion Handbook", "Whiteout", "frostwingel-prismana-whiteout", "20", "15s"),
                ("Malevsera", "BREAK", "Season Achievement", "Halo Hustle", "malevsera-prismana-halo", "10", "1s"),
            ):
                for layout in (("compact", "large", "cards") if mobile else ("compact",)):
                    page.evaluate("(mode)=>setCollectionLayout(mode)",layout)
                    expect(page.locator("#creatures")).to_have_attribute("data-layout",layout)
                    card=page.locator(f'#creatures article[data-species="{name}"]')
                    expect(card).to_have_count(1)
                    card.scroll_into_view_if_needed()
                    portrait=card.locator("img.creature-art")
                    expect(portrait).to_have_attribute("src",f"assets/portraits-hd/{name.lower()}-prismana.webp")
                    expect(portrait).to_be_visible()
                    assert portrait.evaluate("(img) => img.complete && img.naturalWidth>0 || img.decode().then(()=>img.naturalWidth>0)")
                    assert card.locator('[data-element="Light"]').count() and card.locator('[data-element="Ice"]').count(),(name,layout)
                assert page.evaluate("(n)=>personalityRole(n)",name)==role
                menu=card.locator("details.premium-menu")
                if screenshot_dir:
                    card.screenshot(path=str(Path(screenshot_dir)/f"{engine}-{name}.png"))
                menu.locator("summary").click()
                menu.get_by_role("button",name="Acquisition details",exact=True).click()
                acq=page.locator("#dialog")
                expect(acq).to_contain_text(acquisition)
                expect(acq).to_contain_text("Available")
                page.evaluate("closeDialog()")
                menu=card.locator("details.premium-menu")
                menu.locator("summary").click()
                menu.get_by_role("button",name="Skills",exact=True).click()
                skill=page.get_by_role("dialog",name=f"{name} · Prismana skill guide")
                move_row=skill.locator(f'details.sg-skill[data-skill-id="{skill_id}"]')
                expect(move_row.locator("summary")).to_contain_text(move)
                move_row.locator("summary").click()
                expect(move_row.locator(".sg-metrics")).to_contain_text(ep)
                expect(move_row.locator(".sg-metrics")).to_contain_text(cooldown)
                expect(move_row).not_to_contain_text("0 stacks")
                skill.get_by_role("button",name="Close").click()
            if mobile:
                page.evaluate("""()=>{
                    const c=data.creatures.find(x=>x.name==='Malevsera');
                    c.caught=true;c.appearanceConfirmed=true;c.personality='ESTJ';
                    data.builds.Malevsera={level:60,stars:2,cp:2100,innate:[8,7,6,5,4,3],
                        spent:[0,0,0,0,0,0],bonuses:[0,0,0,0,0,0],observedSpent:0,userConfirmedBuild:true};
                    const loadouts={Malevsera:{active:['malevsera-prismana-claws','malevsera-prismana-halo'],ultimate:'malevsera-prismana-verdict'}};
                    validateExtras34({'skill-loadouts-v1':loadouts});
                    localStorage.setItem(SAVE_KEY+'::skill-loadouts-v1',JSON.stringify(loadouts));
                    setCollectionLayout('large');
                }""")
                card=page.locator('#creatures article[data-species="Malevsera"]')
                expect(card).to_have_attribute("data-state","progress")
                expect(card.locator(".rc3417-track")).to_have_attribute("aria-label","5 of 6 stages complete")
                toggle=card.get_by_role("button",name="Skills for Malevsera · Prismana",exact=True)
                panel=card.locator(".showcase-move-panel")
                expect(toggle).to_have_attribute("aria-expanded","false")
                expect(panel).to_be_hidden()
                assert toggle.evaluate("e => e.getBoundingClientRect().height>=44")
                toggle.tap()
                expect(toggle).to_have_attribute("aria-expanded","true")
                expect(panel).to_be_visible()
                expect(panel).to_contain_text("Vicious Streak")
                expect(panel).to_contain_text("Halo Hustle")
                panel.get_by_role("button",name="Open full skill guide for Malevsera · Prismana").tap()
                skill=page.get_by_role("dialog",name="Malevsera · Prismana skill guide")
                expect(skill).to_be_visible()
                skill.get_by_role("button",name="Close").tap()
                toggle.tap()
                expect(panel).to_be_hidden()
                page.evaluate("""()=>{
                    data.creatures.find(x=>x.name==='Malevsera').bound='Ferocious Fang';
                    render();
                }""")
                expect(card).to_have_attribute("data-state","complete")
                toggle.tap()
                expect(panel).to_be_visible()
                expect(panel).to_contain_text("Vicious Streak")
                print("webkit: Skills taps passed on the 5/6 and 6/6 mobile cards",flush=True)
            page.evaluate("setCollectionLayout('compact'); window.scrollTo(0,0)")
            print(f"{engine}: first Season 2 cards rendered and old save migrated",flush=True)
            for new_name in added:
                card=page.locator(f'#creatures article[data-species="{new_name}"]')
                expect(card).to_have_count(1)
                img=card.locator('img.creature-art')
                expect(img).to_have_attribute("src",f"assets/portraits-hd/{new_name.lower()}-prismana.webp")
                assert img.evaluate("(e)=>{e.loading='eager';return e.decode().then(()=>e.naturalWidth>0)}")
            assert page.evaluate("""names=>names.every(name=>{
                const f=formFor(name);
                const c=data.creatures.find(c=>c.name===name);
                return f?.prismana&&f.stage==='Nova'&&!supportsAlpha(c)
                    &&getFormGuideSkills6325(name).filter(x=>x.category==='Combat skill').length===4;
            })""",list(added))
            assert page.evaluate("""()=>['Tressix','Stroop','Jarley','Tempecho','Cheekie','Malangel','Tempestra']
                .every(name=>!data.creatures.some(c=>c.name===name))""")
            assert page.evaluate("""()=>combatRoleDisplay(data.creatures.find(c=>c.name==='Eklue'))==='SUPPORT'
                && acquisitionLiveStatus(acquisitionFor('Streap')[0])==='permanent' """)
            scrubbit=page.locator('#creatures article[data-species="Scrubbit"]')
            menu=scrubbit.locator("details.premium-menu")
            menu.locator("summary").click()
            menu.get_by_role("button",name="Skills",exact=True).click()
            scrubbit_skills=page.get_by_role("dialog",name="Scrubbit · Prismana skill guide")
            expect(scrubbit_skills.get_by_text("Lumin Leaf Strike",exact=True)).to_be_visible()
            scrubbit_skills.get_by_role("button",name="Close").click()
            assert page.evaluate("""names=>names.every(name=>{
                const id=name+'-basic', c=data.creatures.find(x=>x.name===id), f=formFor(id);
                return f?.stage==='Nova'&&f.label==='Basic'&&!f.prismana&&!shownInCollection(c)
                    &&getFormGuideSkills6325(id).filter(x=>x.category==='Combat skill').length===3
                    &&!!acquisitionFor(id)[0];
            })""",list(basic))
            other=page.locator("#hiddenStarters")
            other.locator("summary").first.click()
            search=other.get_by_role("searchbox",name="Filter Other Aniimo cards by name or form")
            search.fill("Jargoyle")
            jargoyle=other.locator('article[data-species="Jargoyle-basic"]')
            expect(jargoyle).to_be_visible()
            expect(jargoyle.locator("img.creature-art")).to_have_attribute("src","assets/portraits-hd/jargoyle-season2-basic.webp")
            menu=jargoyle.locator("details.premium-menu")
            menu.locator("summary").click()
            menu.get_by_role("button",name="Skills",exact=True).click()
            jargoyle_skills=page.get_by_role("dialog",name="Jargoyle · Basic skill guide")
            expect(jargoyle_skills.get_by_text("Grapple and Go",exact=True)).to_be_visible()
            jargoyle_skills.get_by_role("button",name="Close").click()
            assert page.evaluate("""()=>getFormGuideSkills6325('Wavwal-basic').every(s=>s.name!=='Silence Falls')
               &&getFormGuideSkills6325('Wavwal').some(s=>s.name==='Silence Falls')""")
            for form, exclusive_move in variants.items():
                search.fill(form.split("-")[0])
                card=other.locator(f'article[data-species="{form}"]')
                expect(card).to_be_visible()
                art=card.locator('img.creature-art')
                expect(art).to_have_attribute("src",f"assets/portraits-hd/{form.lower()}-season2.webp")
                assert art.evaluate("(img)=>{img.loading='eager';return img.decode().then(()=>img.naturalWidth>0)}")
                assert page.evaluate("""([id,move])=>{
                    const c=data.creatures.find(c=>c.name===id), f=formFor(id);
                    const skills=getFormGuideSkills6325(id).filter(s=>s.category==='Combat skill');
                    return f.stage==='Nova'&&!f.prismana&&!shownInCollection(c)&&!supportsAlpha(c)
                       &&skills.length===4&&skills.some(s=>s.name===move)&&acquisitionFor(id).length===2;
                }""",[form,exclusive_move])
            search.fill("")
            other.locator("summary").first.click()
            print(f"{engine}: six alternate Nova cards, art, routes and exact moves passed",flush=True)
            check_season2_gallery(browser,dev,mobile,engine)
            guide = page.locator("#season2Preview")
            page.clock.set_fixed_time(datetime.fromisoformat("2026-12-10T10:00:00+00:00"))
            guide.locator("summary").first.click()
            season_filter = guide.get_by_label("Filter seasonal acquisition")
            availability = lambda key: guide.locator(f'[data-season-entry="{key}"] .s2-season-status').inner_text()
            expect(guide.locator(".season2-badge")).to_have_text("Part I live")
            assert availability("frostwingel") == "In season"
            assert availability("tempestra") == "Upcoming"
            season_filter.select_option("seasonal")
            for stamp, expected in [("2026-12-14T07:59:59+00:00","Upcoming"),
                                    ("2026-12-14T08:00:00+00:00","In season"),
                                    ("2026-12-21T07:59:59+00:00","In season"),
                                    ("2026-12-21T08:00:00+00:00","Upcoming")]:
                page.clock.set_fixed_time(datetime.fromisoformat(stamp))
                season_filter.select_option("all")
                season_filter.select_option("seasonal")
                assert availability("scrubbit-prismana") == expected, stamp
                assert page.evaluate("acquisitionLiveStatus(acquisitionFor('Scrubbit')[0])") == ("active" if expected=="In season" else "upcoming"), stamp
            for stamp, expected in [("2026-12-18T13:59:59+00:00","Upcoming"),
                                    ("2026-12-18T14:00:00+00:00","In season"),
                                    ("2027-03-04T12:00:00+00:00","Ended")]:
                page.clock.set_fixed_time(datetime.fromisoformat(stamp))
                season_filter.select_option("all")
                season_filter.select_option("legendary-journey")
                assert availability("tempestra") == expected, stamp
            guide.locator("summary").first.click()
            page.clock.set_fixed_time(datetime.fromisoformat("2026-12-10T10:00:00+00:00"))
            page.evaluate("openPathfinder('season')")
            pathfinder = page.locator("#pathfinderDialog")
            expect(pathfinder.locator(".pf-season-hero small")).to_have_text("SEASON 2 · PART I LIVE")
            tempestra = pathfinder.locator(".pf-season-entry").filter(has=page.get_by_text("Tempestra", exact=True))
            expect(tempestra).to_contain_text("Upcoming")
            expect(tempestra).to_contain_text("weekly limit")
            expect(pathfinder.locator("[data-region-route]")).to_have_count(4)
            for area, regional, timed in (("sunset-shoals", "Squashel", "Stashix"),
                                          ("tidehaze-isle", "Eklue", "Jartillary"),
                                          ("icewind-coast", "Wavwal", None),
                                          ("rimefrost-reach", "Streap", "Stromp")):
                region = pathfinder.locator(f'[data-region-route="{area}"]')
                if regional:
                    expect(region.get_by_role("link",name=f"Source for Prismana {regional}")).to_be_visible()
                    expect(region).to_contain_text("Prismana Flow")
                if timed:
                    expect(region.get_by_role("link",name=f"Source for Prismana {timed}")).to_be_visible()
                    expect(region).to_contain_text("Vein Abundance")
                if area!="rimefrost-reach":
                    expect(region).not_to_contain_text("Streap")
            expect(pathfinder.locator("article").filter(has=page.get_by_text("Streap",exact=True))).to_contain_text("Frostbound Reaches")
            assert page.evaluate("""() => !Object.values(window.bloomAtlasEntries||{}).flat().some(
                x => ['Sunset Shoals','Tidehaze Isle','Icewind Coast','Frostbound Reaches'].includes(x.region))"""), "Unverified terrain marker"
            pathfinder.get_by_role("button",name="Atlas",exact=True).click()
            pathfinder.get_by_label("World",exact=True).select_option("isles")
            pathfinder.get_by_label("Search exploration atlas").fill("Rimefrost Reach")
            region_button = pathfinder.get_by_role("button",name="Frostbound Reaches",exact=False)
            expect(region_button).to_have_count(1)
            region_button.click()
            expect(pathfinder.locator('[data-region-route="rimefrost-reach"]')).to_be_focused()
            route = pathfinder.locator('[data-region-route="rimefrost-reach"]')
            route.get_by_role("button", name="Prismana Stromp", exact=True).click()
            expect(pathfinder.locator('[data-pf-season-entry="stromp-prismana"]')).to_be_focused()
            pathfinder.get_by_role("button", name="Back to Atlas results", exact=False).click()
            expect(region_button).to_be_focused()
            expect(pathfinder.get_by_label("Search exploration atlas")).to_have_value("Rimefrost Reach")
            expect(pathfinder.get_by_label("World",exact=True)).to_have_value("isles")
            map_button = pathfinder.get_by_role("button", name="Open Whisperwake map", exact=False)
            map_button.click()
            atlas = page.get_by_role("dialog", name="World atlas")
            expect(atlas.get_by_role("button", name="Whisperwake Isles")).to_have_attribute("aria-pressed", "true")
            region_jump = atlas.get_by_label("Jump to map area")
            expect(atlas.locator("iframe")).to_have_attribute("src", re.compile(r"^https://aniimo\.th\.gl/embed/maps/Idyll\?center="))
            region_jump.select_option("Tidehaze Isle")
            expect(atlas.locator("iframe")).to_have_attribute("src", re.compile(r"center=-2563%2C3083\.5"))
            expect(atlas.get_by_text("Full map by TH.GL", exact=False)).to_have_attribute("href", re.compile("region=region_22200"))
            expect(atlas.locator(".atlas-layout")).not_to_be_visible()

            back = atlas.get_by_role("button", name="Back to Pathfinder")
            assert back.evaluate("(b) => b.scrollWidth <= b.clientWidth"), "Map back label is clipped"
            back.click()
            atlas.wait_for(state="detached")
            expect(map_button).to_be_focused()
            expect(region_button).to_have_count(1)
            pathfinder.get_by_role("button", name="Clear filters").click()
            expect(pathfinder.get_by_label("Search exploration atlas")).to_be_focused()
            expect(pathfinder.get_by_label("Search exploration atlas")).to_have_value("")
            expect(pathfinder.get_by_label("World",exact=True)).to_have_value("all")
            expect(pathfinder.get_by_role("button", name="Clear filters")).to_be_disabled()
            pathfinder.get_by_label("World",exact=True).select_option("plains")
            pathfinder.get_by_role("button", name="Open Breezy Plains map", exact=False).click()
            expect(atlas.get_by_role("button", name="Breezy Plains")).to_have_attribute("aria-pressed","true")
            page.keyboard.press("Escape")
            atlas.wait_for(state="detached")
            expect(pathfinder.get_by_role("button", name="Open Breezy Plains map", exact=False)).to_be_focused()
            pathfinder.get_by_role("button", name="Close Pathfinder").click()
            pathfinder.wait_for(state="detached")
            print(f"{engine}: official Season 2 calendar boundaries passed", flush=True)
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
        if not CANDIDATE:
            page.evaluate("closeDialog();window.rc16Guide=null;openBuild('Wavwal-tempest');document.querySelector('#scanPanel').open=true")
            page.locator("#startManualBuild").click()
            expect(page.locator("#shotReview")).to_have_class(re.compile("manual-entry-mode"))
            page.locator('[data-rank="2"]').click()
            page.locator("#shotLevel").fill("60")
            page.locator("#shotSpent").fill("0")
            page.evaluate("""()=>{
              for(let i=0;i<6;i++){
                const innate=document.querySelector('[data-shotinnate="'+i+'"]');
                innate.value=String(8-i); innate.dispatchEvent(new Event('input',{bubbles:true}));
              }
              const set=(i,value)=>{
                const field=document.querySelector('[data-shotbonus="'+i+'"]');
                field.value=value;field.dispatchEvent(new Event('input',{bubbles:true}));
              };
              set(1,'?');set(2,'3');set(3,'');
            }""")
            expect(page.locator('[data-shot-total="0"]')).to_have_text("8")
            expect(page.locator('[data-shot-total="1"]')).to_have_text("7")
            expect(page.locator('[data-shot-total="2"]')).to_have_text("9")
            page.locator(".rc29-footer .rc29-save").click()
            page.wait_for_function('data.builds["Wavwal-tempest"]?.userConfirmedBuild===true')
            assert page.evaluate("""data.builds["Wavwal-tempest"].bonuses.join(',')==='0,0,3,0,0,0'""")
            page.reload(wait_until="commit",timeout=90000)
            page.wait_for_function("typeof openPrismanaMarkPlanner==='function'")
            assert page.evaluate("""()=>{
              const b=data.builds["Wavwal-tempest"];
              const field=document.createElement('input');field.value='?';
              const scan=document.createElement('div');
              const unknown=capabilityBonusInput(scan,field)===null;
              scan.className='manual-entry-mode';
              return b.bonuses.join(',')==='0,0,3,0,0,0'&&unknown&&capabilityBonusInput(scan,field)===0;
            }""")
            print(f"{engine}: manual blank and '?' bonuses save as zero; scan review stays strict",flush=True)
        assert not errors,errors
        saved = "same-key beta save and guest fallback, " if CANDIDATE else "beta fixture import and reload, " if beta else ""
        print(f"PASS {engine}: boot, {saved}read-only planner and scanner correction")
        browser.close()
finally:
    if beta_server: beta_server.shutdown()
    dev_server.shutdown()
