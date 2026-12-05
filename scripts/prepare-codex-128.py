from pathlib import Path
p=Path('index.html');s=p.read_text()
assert 'RC54.127' in s
s=s.replace('RC54.127','RC54.128')
start=s.index('<div class="batch-collection-action">');end=s.index('</div>',start)+6
actions=s[start:end]
s=s[:start]+s[end:]
actions=actions.replace('>✦ Pathfinder</button>',' aria-label="Pathfinder journal" title="Pathfinder journal"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l2.5 7.5L22 12l-7.5 2.5L12 22l-2.5-7.5L2 12l7.5-2.5z"/></svg></button>').replace('>▣ Scan screenshots</button>',' aria-label="Scan screenshots" title="Scan screenshots"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5M7 12h10M8 8h8M8 16h8"/></svg></button>')
anchor='</select></div><div class="collection-explore-heading">'
assert anchor in s
s=s.replace(anchor,'</select>'+actions+'</div><div class="collection-explore-heading">',1)
needle="const location=mode==='large'?'':premiumLocation(c,true,mode==='cards'),equipment="
assert needle in s
s=s.replace(needle,"const acquisitionHint=mode==='cards'&&!c.caught?window.aniimoAcquisitionHint?.(c)||'':'';\n const location=mode==='large'?'':premiumLocation(c,true,mode==='cards')+acquisitionHint,equipment=",1)
# Remove redundant map action on uncaught large cards; location opens the acquisition dialog with Bloom map.
s=s.replace('${premiumLocation(c,true)}${window.aniimoBloomCardAction(c)}','${premiumLocation(c,true)}')
p.write_text(s)
p=Path('sw.js');s=p.read_text();assert 'aniimo-codex-127' in s;p.write_text(s.replace('aniimo-codex-127','aniimo-codex-128'))
