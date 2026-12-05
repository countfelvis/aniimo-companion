"""Restore exact pre-minification stylesheet sources without reverting runtime code."""
from pathlib import Path
import re,json,subprocess,sys
p=Path('index.html');s=p.read_text()
assert 'RC54.126' in s
reference=Path(sys.argv[1]).read_text() if len(sys.argv)>1 else subprocess.check_output(['git','show','73deb68a662ae7fda50ece06045ec955b753a4e4:index.html']).decode()
pattern=re.compile(r'(<style(?:\s[^>]*)?>)(.*?)(</style>)',re.S)
old=list(pattern.finditer(reference));current=list(pattern.finditer(s))
assert len(old)==len(current)==599
assert [m[1] for m in old]==[m[1] for m in current]
aliases=json.loads(Path('data/portrait-quality.js').read_text().split(' = ',1)[1].strip().rstrip(';'))
restored=0
def preserve(m):
 global restored
 source=old[restored][2];restored+=1
 for before,after in aliases.items():source=source.replace(before,after)
 return m[1]+source+m[3]
s=pattern.sub(preserve,s)
assert restored==599
# Targeted amendments in the existing named styling blocks, retaining original layer order.
def edit_block(id,fn):
 global s
 pat=re.compile(r'(<style id="'+re.escape(id)+r'">)(.*?)(</style>)',re.S)
 assert len(pat.findall(s))==1,id
 s=pat.sub(lambda m:m[1]+fn(m[2])+m[3],s)
def frames(css):
 css=css.replace('66%,var(--scene-border-tone,var(--card-rim-primary))','58%,var(--line)').replace('66%,var(--scene-border-tone,var(--card-rim-secondary))','58%,var(--line)')
 css=css.replace('border:3px solid transparent!important;','border:2px solid transparent!important;')
 return css
edit_block('elemental-portrait-scenes',frames)
def toolbar(css):
 # Preserve the second badge row on both cards, instead of collapsing the header when personality is absent.
 assert 'flex-wrap:nowrap!important;min-height:0!important;align-items:center!important;' in css
 return css.replace('flex-wrap:nowrap!important;min-height:0!important;align-items:center!important;','flex-wrap:wrap!important;min-height:52px!important;align-items:flex-start!important;align-content:flex-start!important;')+'''
@layer collection-card-art{
 @media(max-width:749px){
  #collection .creature.premium-card.premium-cards .rc5420-bottom{min-height:52px!important;align-items:flex-start!important}
  #collection .creature.premium-card.premium-cards .rc5420-attributes{min-height:52px!important;align-content:flex-start!important}
  #collection .creature.premium-card.premium-cards .rc5420-attributes :is(.collection-form-badge,.showcase-source-badge){
   font-size:9px!important;padding:3px 4px!important;gap:3px!important;min-height:21px!important;
  }
 }
}
'''
edit_block('collection-toolbar-finish',toolbar)
def portrait(css):
 # The full silhouette remains inside the frame, including feet and tall ears.
 return css+'''
@layer collection-card-art {
 @media(max-width:1023px){
  #collection article.creature.premium-card:is(.premium-compact,.premium-cards) .premium-art .art-window>img.creature-art{
   box-sizing:border-box!important;object-fit:contain!important;object-position:center!important;
   width:100%!important;height:100%!important;max-width:100%!important;max-height:100%!important;
   transform:none!important;scale:1!important;translate:none!important;clip-path:none!important;
   padding:6% 4% 5%!important;
  }
  #collection article.creature.premium-card:is(.premium-compact,.premium-cards):is([data-species="Glameep"],[data-species="Glacy"],[data-species="Stellarys"]) .premium-art .art-window>img.creature-art{
   padding:8% 5% 7%!important;
  }
  #collection article.creature.premium-card:is(.premium-compact,.premium-cards):is([data-species="Cornet"],[data-species="Pouchwisp"]) .premium-art .art-window>img.creature-art{
   padding:3% 2% 3%!important;
  }
 }
}
'''
edit_block('companion-portrait-framing',portrait)
def refinement(css):
 css=css.replace('.showcase-source-badge{display:none}', '.showcase-source-badge{display:inline-flex!important;align-items:center}')
 return css+'''
@layer showcase-state-layout {
 #collection :is(#creatures,#otherFullCardGrid)[data-layout="large"] .rc5424-showcase .showcase-source-badge{
  display:inline-flex!important;align-items:center!important;
 }
 @media(max-width:749px){
  #collection :is(#creatures,#otherFullCardGrid)[data-layout="large"] .rc5424-showcase .rc5430-side .rc401-rank-level{
   display:flex!important;flex-direction:row!important;align-items:center!important;justify-content:space-between!important;gap:3px!important;
  }
  #collection :is(#creatures,#otherFullCardGrid)[data-layout="large"] .rc5424-showcase .rc5430-side .rc401-rank-level>:is(.battle631-rank,.battle631-level){
   flex:0 1 auto!important;min-width:0!important;width:auto!important;margin:0!important;
  }
 }
}
'''
edit_block('showcase-state-refinement',refinement)
# Leave the existing scanner and Pathfinder actions in the same location. Give them a coherent toolbar.
s=s.replace('RC54.126','RC54.127')
p.write_text(s)
p=Path('sw.js');v=p.read_text();assert 'aniimo-codex-126' in v;p.write_text(v.replace('aniimo-codex-126','aniimo-codex-127'))
print('Restored all 599 original stylesheet blocks; preserved current JS, catalog and HD references.')
