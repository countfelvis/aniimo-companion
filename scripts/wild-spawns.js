/* Community atlas links are species/region filters, not proof of exact form coordinates. */
(()=>{
 const slug=s=>String(s||'').toLowerCase().trim().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
 const source='https://dailyaniimo.com/guides/whisperwake-isles';
 const exact={
  'Jabster-rainfall':{point:[971,-1839],condition:'Rain · waterfall'},
  'Dewlop-waterfall':{point:[919,-2230],condition:'Any time · northwestern waters'},
  'Dewple-waterfall':{point:[1065,-2299],condition:'Use Pound on the pond rock'},
  'Jeburst-tempest':{point:[1232,-2378],condition:'Storm · near the listed coordinates'},
  'Reefish-rainfall':{condition:'Rain · southern shores · one at a time'},
  'Coraliz-rainfall':{condition:'Rain · boulder south of the bubble lake'},
  'Glameep-tempest':{condition:'Storm · giant bubble on lake island · one per storm'},
  'Scrubbit-rainfall':{condition:'Rain · tree northwest of the Rosy Mirelands Bloom'},
  'Jeglid-tempest':{condition:'Storm · one at a time'}
 };
 window.aniimoWildSpawnMarkup=(c,rows)=>{
  const habitats=rows.filter(r=>r.kind==='habitat'&&!r.personal);if(!habitats.length)return '';
  const form=formFor(c.name),species=form?.species||c.name,record=exact[c.name];
  const links=habitats.map(r=>{
   const region=r.event||catalogFor(c)[1],isles=/whisperwake/i.test(region||'');
   const base='https://www.aniimoverse.com/map'+(isles?'/whisperwake-isles':'');
   const params=new URLSearchParams({aniimo:slug(species),markers:'none'});
   if(r.location&&!/unknown|unverified|multiple|varies|not recorded/i.test(r.location)&&!/[;,/]/.test(r.location))params.set('region',slug(r.location));
   return '<a class="btn codex-map-link" target="_blank" rel="noopener noreferrer" href="'+esc(base+'?'+params)+'">Open interactive map · '+esc(r.location||region||species)+' ↗</a>';
  }).join('');
  return '<section class="codex-wild" aria-label="Wild spawn map"><div class="codex-wild-heading"><span>⌖</span><strong>Wild spawn map</strong></div>'+(record?'<p class="codex-condition">'+esc(record.condition)+'</p>':'')+(record?.point?'<div class="codex-coordinates"><small>Community-reported game coordinates</small><strong>'+record.point.join(', ')+'</strong></div>':'')+links+'<p class="hint">The atlas opens filtered to the species and habitat. Select the exact form and check time or weather conditions on its pins. A habitat alone does not establish an exact spawn.</p>'+(record?'<a href="'+source+'" target="_blank" rel="noopener noreferrer">Spawn condition source ↗</a>':'')+'</section>';
 };
})();
