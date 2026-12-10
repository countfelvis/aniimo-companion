"""An app update preserves already downloaded, built-in portrait files."""
import os,re,threading
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
root=Path(os.getenv('ANIIMO_TEST_ROOT',Path(__file__).resolve().parents[1]))
worker=(root/'sw.js').read_text()
prefix=re.search(r"PREFIX='([^']+)'",worker)[1]
portrait=next(x.relative_to(root).as_posix() for x in (root/'assets/artwork').glob('*.webp') if x.stat().st_size>2000)
stats={'requests':0}
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/seed':
            self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(b'<p>Cache fixture</p>');return
        if path=='/'+portrait:
            stats['requests']+=1
            self.send_error(503,'Portrait available only from the previous app cache');return
        return super().do_GET()
s=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
threading.Thread(target=s.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{s.server_port}/'
with sync_playwright() as p:
    engine=os.getenv('ANIIMO_TEST_ENGINE','chromium')
    binary=os.getenv('ANIIMO_CHROMIUM_BINARY')
    b=getattr(p,engine).launch(**({'executable_path':binary} if engine=='chromium' and binary else {}))
    page=b.new_page(viewport={'width':390,'height':844},is_mobile=engine=='webkit',has_touch=True)
    page.route('**/*',lambda r:r.continue_() if r.request.url.startswith((url,'blob:','data:')) else r.abort())
    page.goto(url+'seed')
    raw=list((root/portrait).read_bytes())
    page.evaluate("""async ([key,path,bytes])=>{const c=await caches.open(key);await c.put('/'+path,new Response(new Uint8Array(bytes),{headers:{'content-type':'image/webp'}}));}""",[prefix+'previous',portrait,raw])
    page.evaluate("navigator.serviceWorker.register('/sw.js').then(()=>true)")
    page.wait_for_function("!!navigator.serviceWorker.controller",timeout=70000)
    got=page.evaluate("""async([cache,path])=>{const res=await(await caches.open(cache)).match('/'+path);
      if(!res)return null;const fetched=await fetch('/'+path);return Array.from(new Uint8Array(await fetched.arrayBuffer()));}""",[prefix+'portrait-webp-v1',portrait])
    assert got==raw and stats['requests']==0
    assert page.evaluate("async key=>!(await caches.keys()).includes(key)",prefix+'previous')
    print(engine,'previously downloaded portrait migrated and served without a network request',flush=True)
    b.close()
