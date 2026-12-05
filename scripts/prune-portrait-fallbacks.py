"""Use already-selected HD renditions without shipping redundant original assets.
Originals remain in Git history; legacy source aliases stay intact.
"""
from pathlib import Path
import json
root=Path.cwd()
aliases=json.loads(Path('data/portrait-quality.js').read_text().split(' = ',1)[1].strip().rstrip(';'))
assert len(aliases)>=100
active=[Path('index.html'),*Path('data').glob('*.js'),*Path('scripts').glob('*.js'),*Path('styles').glob('*.css')]
active.remove(Path('data/portrait-quality.js'))
for original,hd in aliases.items():
 assert original.startswith('assets/artwork/') and hd.startswith('assets/portraits-hd/')
 assert Path(original).is_file() and Path(hd).is_file()
 # Retain independent HD files and stable name-based alias keys.
 assert Path(original).name==Path(hd).name
for p in active:
 before=p.read_text();after=before
 for original,hd in aliases.items():after=after.replace(original,hd)
 if after!=before:p.write_text(after)
for p in active:
 content=p.read_text();assert not any(original in content for original in aliases),p
n=sum(Path(original).stat().st_size for original in aliases)
for original in aliases:Path(original).unlink()
p=Path('data/README.md');p.write_text(p.read_text().replace('original images remain available for fallback.','original files are preserved in Git history; stable original-path aliases resolve to the retained display renditions.'))
print('Redundant portrait fallback bytes removed:',n)
