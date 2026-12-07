from pathlib import Path
p=Path('index.html');s=p.read_text()
if 'RC54.128' in s:
    s=s.replace('RC54.128','RC54.129')
    start=s.index('<button class="btn" type="button" data-open-pathfinder="journal"');end=s.index('</button>',start)+9
    s=s[:start]+s[end:]
    old="b.setAttribute('aria-label','Explore collection guide');b.onclick=()=>openCollectionGuide();"
    assert old in s
    s=s.replace(old,"b.setAttribute('aria-label','Open Pathfinder');b.title='Pathfinder · Atlas and Journal';b.onclick=()=>window.openPathfinder?window.openPathfinder('journal'):openCollectionGuide();",1)
    p.write_text(s)
assert 'RC54.129' in s and "Open Pathfinder" in s
p=Path('sw.js');s=p.read_text()
if 'aniimo-codex-128' in s:
    s=s.replace('aniimo-codex-128','aniimo-codex-129');p.write_text(s)
assert 'aniimo-codex-129' in s
