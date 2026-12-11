"""Emit default portrait alpha bounds for the first-look shelf; never alters artwork."""
import json,subprocess
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[1]
js="""
for(const f of ['aniimo','forms','skills','held-items','personalities','acquisition','artwork','portrait-quality','portrait-tones','seasons','season2-cards','season2-nova','season2-variants','season2-returning'])require('./data/'+f+'.js');
const c=globalThis.ANIIMO_CATALOG,q=globalThis.ANIIMO_PORTRAITS_HD;
console.log(JSON.stringify(Object.fromEntries(Object.entries(c.companionForms).filter(([id,f])=>f.catalogAddedIn===2&&f.stage==='Nova').map(([id])=>{const p=c.artManifest[id]?.Basic;return [id,q[p]||p]}))));
"""
paths=json.loads(subprocess.check_output(['node','-e',js],cwd=root,text=True))
records={}
for id,p in paths.items():
    if not p or p.startswith('http'): continue
    with Image.open(root/p) as im:
        alpha=im.convert('RGBA').getchannel('A')
        box=alpha.getbbox()
        if box and alpha.getextrema()[0]==0:
            records[id]=[im.width,im.height,*box]
print(json.dumps(records,sort_keys=True,separators=(',',':')))
