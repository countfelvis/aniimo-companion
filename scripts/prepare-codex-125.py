from pathlib import Path
p=Path('index.html');s=p.read_text()
assert s.count('data-bloom-atlas="plains">✦ Bloom atlas')==1
assert 'RC54.124' in s and 'scripts/pathfinder.js' not in s
s=s.replace('data-bloom-atlas="plains">✦ Bloom atlas','data-open-pathfinder="journal">✦ Pathfinder').replace('RC54.124','RC54.125')
s+='\n<link rel="stylesheet" href="styles/pathfinder.css"><script src="scripts/pathfinder.js"></script>\n'
p.write_text(s)
p=Path('sw.js');s=p.read_text();assert "'styles/codex-bloom.css']" in s
p.write_text(s.replace('aniimo-codex-124','aniimo-codex-125').replace("'styles/codex-bloom.css']","'styles/codex-bloom.css','scripts/pathfinder.js','styles/pathfinder.css']"))
