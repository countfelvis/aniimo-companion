"""Build compact exact centers from public TH.GL Idyll points and region polygons.
Usage: build-atlas-focused-points.py EMBED_HTML DECODED_NODE_JSON EN_DICT_JSON WILD_SPAWNS_JS.
The official embed fetches the public CBOR snapshot; decode with cbor-x.
"""
import json,re,sys,math
from pathlib import Path
from collections import defaultdict
embed, nodes, labels, wild=map(lambda x:Path(x).read_text(),sys.argv[1:])
embed=embed.replace(r'\"','"')
nodes=json.loads(nodes)
labels=json.loads(labels)
form_types=set(json.loads(re.search(r'const formLayers=(\{[^\n]*\});',wild)[1]).values())
regions={}
for m in re.finditer(r'\{"id":"region_\d+","center":\[',embed):
 try:r=json.JSONDecoder().raw_decode(embed[m.start():])[0]
 except ValueError:continue
 if r.get('mapName')!='idyll' or not r.get('border'):continue
 label=labels.get(r['id'])
 if label and label.startswith('@'):label=labels.get(label)
 if label:regions[r['id']]={**r,'label':label}
def in_poly(p,b):
 x,y=p[:2]
 return sum((y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1 for (x1,y1),(x2,y2) in zip(b,b[1:]+b[:1]))%2
def point(p):return [round(float(n),2) for n in p[:2]]
def key(a):return a.strip().lower().removeprefix('the ')
def matched(p):
 return [r for r in regions.values() if in_poly(p,r['border'])]
def db_label(s):
 v=labels.get(s,s)
 return labels.get(v,v) if v.startswith('@') else v
out={'areas':{},'blooms':{},'wild':{},'flow':{}}
for rid,r in regions.items():out['areas'][key(r['label'])]=point(r['center'])
for group in nodes:
 t=group['type']
 if t not in form_types|{'prismana_flow','bloom','bloom_nurture'}:continue
 pairs=defaultdict(list)
 for p in group['spawns']:
  rr=matched(p['p'])
  if len(rr)!=1:continue
  pairs[key(rr[0]['label'])].append(p)
 for region,ps in pairs.items():
  ref=out['areas'][region]
  ps.sort(key=lambda p:sum((a-b)**2 for a,b in zip(p['p'],ref)))
  if t in form_types:
   positions={tuple(point(p['p'])) for p in ps}
   out['wild'].setdefault(t,{})[region]=[*point(ps[0]['p']),len(positions)]
  elif t in ('bloom','bloom_nurture'):
   positions={tuple(point(p['p'])) for p in ps}
   # Only pin a region's Bloom if the public point is unambiguous.
   if len(positions)==1:
    if t=='bloom_nurture':out['blooms'][region]=point(ps[0]['p'])
    else:out['blooms'].setdefault(region,point(ps[0]['p']))
   print(region,t,[(p['id'],point(p['p'])) for p in ps],file=sys.stderr)
  elif t=='prismana_flow':
   for p in reversed(ps):
    if p.get('dbEntryId'):out['flow'].setdefault(region,{})[p['dbEntryId']]=point(p['p'])
assert out['wild']['aniimo_coraliz_grotto_form']['tidehaze isle']==[-2434.18,3054.29,1]
assert out['flow']['icewind coast']['aniimo_wavwal']==[-3288.38,2292.73]
print('/* TH.GL Idyll source: nodes snapshot 6e0baa496c4d5b879d6da3f21bd1f744; see release/world-atlas-wild.md. */')
print('window.ANIIMO_ATLAS_POINTS='+json.dumps(out,separators=(',',':'),sort_keys=True)+';')
print('Coverage:',len(out['areas']),len(out['blooms']),len(out['wild']),sum(map(len,out['wild'].values())),file=sys.stderr)
