"""Match exact app forms to TH.GL's public embedded map catalog; never infer pins.
Usage: python release/build-atlas-wild-types.py CATALOG_HTML EMBED_HTML APP_FORMS_JSON
Only labeled provider types in its Aniimo database are accepted.
"""
import json,re,sys
from pathlib import Path
catalog,embed,app=(Path(f).read_text() for f in sys.argv[1:4])
labels=dict(re.findall(r'\\"(aniimo_[a-z0-9_]+|@[a-z0-9]+)\\":\\"([^\\"]+)\\"',embed))
ids=set(re.findall(r'\\"id\\":\\"(aniimo_[a-z0-9_]+)\\",\\"dbSection\\":\\"aniimo\\"',catalog))
forms=json.loads(app)
def norm(s):return re.sub(r'[^a-z0-9]+',' ',s.lower()).strip()
provider={}
for id in sorted(ids):
    label=labels.get(id,'')
    if label.startswith('@'):label=labels.get(label,'')
    if not label:continue
    if label.endswith(' Form'):label=label[:-5]
    if id.endswith('_sea_of_flowers_form') and label.endswith(' - Flowerfield'):
        label=label.removesuffix(' - Flowerfield')+' - Sea of Flowers'
    provider.setdefault(norm(label),[]).append(id)
mapping={}
for id,f in sorted(forms.items()):
    if f.get('prismana') or not f.get('species'):continue
    label=norm(f['species']+(' '+f['label'] if f['label']!='Basic' else ''))
    hits=provider.get(label,[])
    if len(hits)==1:mapping[id]=hits[0]
print(json.dumps(mapping,separators=(',',':')))
