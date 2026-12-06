from pathlib import Path
p=Path('index.html');s=p.read_text()
assert 'RC54.128' in s
s=s.replace('RC54.128','RC54.129')
start=s.index('<button class="btn" type="button" data-open-pathfinder="journal"');end=s.index('</button>',start)+9
s=s[:start]+s[end:]
# The existing compass is the one entry point for Journal, Atlas and Season 2.
old="b.setAttribute('aria-label','Explore collection guide');b.onclick=()=>openCollectionGuide();"
assert old in s
s=s.replace(old,"b.setAttribute('aria-label','Open Pathfinder');b.title='Pathfinder · Atlas and Journal';b.onclick=()=>window.openPathfinder?window.openPathfinder('journal'):openCollectionGuide();",1)
p.write_text(s)
p=Path('sw.js');s=p.read_text();assert 'aniimo-codex-128' in s;p.write_text(s.replace('aniimo-codex-128','aniimo-codex-129'))
