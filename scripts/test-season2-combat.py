"""Browser regression for the isolated Season 2 Battle / Workshop additions."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import os
from playwright.sync_api import sync_playwright

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

root = Path(__file__).resolve().parent.parent
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(root)))
Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/"
with sync_playwright() as p:
    engine = p.webkit if os.environ.get("ANIIMO_TEST_ENGINE") == "webkit" else p.chromium
    binary = os.environ.get("ANIIMO_CHROMIUM_BINARY") if engine.name == "chromium" else None
    browser = engine.launch(**({"executable_path": binary} if binary else {}))
    for width in (int(n) for n in os.environ.get("ANIIMO_TEST_WIDTHS", "390,1440").split(",")):
        page = browser.new_page(viewport={"width": width, "height": 900}, has_touch=width < 750, service_workers="block")
        page.set_default_timeout(120_000)
        page.route("**/*", lambda r: r.continue_() if r.request.url.startswith((url, "data:", "blob:")) else r.abort())
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.goto(url, wait_until="commit")
        page.wait_for_function("document.querySelector('#creatures .creature') && document.querySelector('script[src*=season2-combat]') && typeof window.exploreWithoutSetup === 'function'")
        page.evaluate("window.exploreWithoutSetup?.(); closeDialog()")
        page.locator("#tabs").get_by_role("button", name="Workshop", exact=True).click()
        cmp = page.locator("#items .workshop-compare")
        before_preview = page.evaluate("JSON.stringify(data)")
        cmp.locator("summary").click()
        cmp.get_by_label("Aniimo form").select_option("Frostwingel")
        assert "Waveguard Shield" in cmp.inner_text() and "Not owned" in cmp.inner_text()
        cmp.get_by_label("Aniimo form").select_option("Tempelody-basic")
        assert "Spirited Feather" in cmp.locator(".workshop-compare-card").nth(1).inner_text()
        assert "Ring of Tidal Surge" not in cmp.locator(".workshop-compare-card").nth(1).inner_text()
        assert page.evaluate("JSON.stringify(data)") == before_preview
        page.evaluate("""()=>{
            const f=data.creatures.find(c=>c.name==='Frostwingel');
            Object.assign(f,{caught:true,bound:'Ferocious Fang',boundItems:['Ferocious Fang']});
            data.items['Waveguard Shield']=1;
            data.items['Ferocious Fang']=1;
            data.items['Spirited Feather']=2;
        }""")
        seeded = page.evaluate("JSON.stringify(data)")
        cmp.get_by_label("Aniimo form").select_option("Frostwingel")
        cmp.get_by_label("Owned alternative").select_option("Spirited Feather")
        assert "Bound to this Aniimo" in cmp.inner_text() and "2 free" in cmp.inner_text()
        assert "1 free" in cmp.inner_text() and page.evaluate("JSON.stringify(data)") == seeded
        assert cmp.evaluate("e=>e.scrollWidth<=e.clientWidth+1")
        cmp.locator("summary").click()
        workshop = page.locator("#items .s2-egg-heist")
        workshop.locator("summary").click()
        before = page.evaluate("JSON.stringify(data)")
        season = workshop.get_by_label("Egg Heist gear season")
        core = workshop.get_by_label("Equipment core")
        chip = workshop.get_by_label("Chip category")
        gear = workshop.get_by_role("textbox", name="Gear", exact=True)
        core.select_option("BREAK")
        chip.select_option("Survival")
        gear.fill("S2 sample")
        workshop.get_by_role("button", name="Save notes").click()
        season.select_option("1")
        assert not core.is_visible()
        gear.fill("S1 sample")
        chip.select_option("Skill")
        workshop.get_by_role("button", name="Save notes").click()
        season.select_option("2")
        assert gear.input_value() == "S2 sample" and core.input_value() == "BREAK" and chip.input_value() == "Survival"
        assert page.evaluate("JSON.stringify(data)") == before
        page.evaluate("""()=>{
            const members=['Frostwingel','Malevsera','Frostwingel-basic','Malevsera-basic'];
            const builds={};
            for(const id of [...members,'Jargoyle-basic']){
                const c=data.creatures.find(x=>x.name===id);c.caught=true;
                const skills=getFormGuideSkills6325(id);
                const active=skills.filter(m=>m.category==='Combat skill'&&!/Unmasked|Whiteout/.test(m.name)).slice(0,2).map(m=>m.id);
                builds[id]={active,ultimate:skills.find(m=>m.category==='Ultimate')?.id||''};
            }
            localStorage.setItem(SAVE_KEY+'::battle-rosters-v1',JSON.stringify([{name:'Test Ice roster',members}]));
            localStorage.setItem(SAVE_KEY+'::skill-loadouts-v1', JSON.stringify(builds));
        }""")
        before_battle = page.evaluate("[JSON.stringify(data),localStorage.getItem(SAVE_KEY+'::battle-rosters-v1'),localStorage.getItem(SAVE_KEY+'::skill-loadouts-v1')]")
        page.locator("#tabs").get_by_role("button", name="Battle", exact=True).click()
        page.locator("#battle .codex-battle-tabs").get_by_role("button", name="Find counters", exact=True).click()
        holo = page.locator("#battle .s2-holo-battle")
        holo.locator("summary").click()
        for label, expected in (("Fire", ["Fire"]), ("Electric", ["Electric", "Lightning"]), ("Ice", ["Ice"])):
            holo.get_by_role("button", name=f"Check {label} matchups").click()
            assert page.locator("#battle select[data-enemy]").input_value() in expected
        assert "Jeburst" in holo.inner_text()
        page.locator("#battle [data-finder-mode=opponent]").click()
        finder = page.locator("#battle .rc52-counter select[data-kind]").first
        finder.select_option("typing")
        page.locator("#battle [data-types] select").first.select_option("Lightning")
        page.locator("#battle [data-find]").first.click()
        plan = page.get_by_role("region", name="Fight plan", exact=True)
        copy = plan.inner_text()
        assert "Test Ice roster" in copy and "Claws Out" in copy and "Biting Squall" in copy
        assert "Whiteout" not in copy and "Unmasked" not in copy
        page.locator("#battle [data-types] select").first.select_option("Fire")
        page.locator("#battle [data-find]").first.click()
        copy = plan.inner_text()
        assert "No clear Break move recorded" in copy and "Jargoyle" in copy
        assert "Gain:" in copy and "give up" in copy and plan.evaluate("e=>e.scrollWidth<=e.clientWidth+1")
        assert before_battle == page.evaluate("[JSON.stringify(data),localStorage.getItem(SAVE_KEY+'::battle-rosters-v1'),localStorage.getItem(SAVE_KEY+'::skill-loadouts-v1')]")
        page.reload(wait_until="commit")
        page.wait_for_function("document.querySelector('#creatures .creature') && document.querySelector('script[src*=season2-combat]') && typeof window.exploreWithoutSetup === 'function'")
        page.evaluate("closeDialog()")
        if not page.locator("#items").is_visible():
            page.locator("#tabs").get_by_role("button", name="Workshop", exact=True).click()
        workshop.locator("summary").click()
        assert gear.input_value() == "S2 sample"
        season.select_option("1")
        assert gear.input_value() == "S1 sample" and chip.input_value() == "Skill" and not core.is_visible()
        assert not errors, errors
        page.close()
        print(f"{engine.name} {width}px: Workshop notes, held-item isolation and Holo-Battle presets passed")
    browser.close()
server.shutdown()
