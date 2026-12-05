/* Original coordinate diagram, not copied terrain art. Sources are community snapshots. */
(()=>{
 const plainsSource='https://aniimomap.org/locations/',islesSource='https://aniimowiki.dev/map/whisperwake/';
 const entranceSource='https://allthings.how/aniimo-how-to-unlock-the-lumenfly-valley-bloom-teleport-in-sea-of-flowers/';
 const plains=[
 ['Brightbough Plateau',-1652.24,590.64,'The Argent Strait'],['Argent Strait',-1260.93,664.69,'The Argent Strait'],['Beachside Sandbars',-1225.96,1870.27,'Echoback Landing'],['Beast Fang Ridge',-1285.95,1224.32,'Beast Fang Ridge'],['Berylline Causeway',-788.41,1398.36,'Berylline Vale'],['Blitzwood',-806.9,641.98,'Blitzwood'],['Bloomville',-623.17,853.05,'Sea of Flowers'],['Crystal Cave',-1177.13,819.53,'Nimbus Fields'],['Driftwise Meadow',-588.63,1187.67,'Driftwise Meadow'],['Echoback Landing',-1553.89,1586.45,'Echoback Landing'],['Forest of Falling Stars',-1598.05,1044.42,'Forest of Falling Stars'],['Forgotten Mine',-1250.6,1217.77,'Beast Fang Ridge','Underground; access through the mine.'],['Freshsprout Hill',-1523.93,805.43,'Nimbus Fields'],['Hot Spring Reef',693.02,1473.79,'Zephyrus Landbridge'],['Mistwoods',-953.44,1174.71,'The Mistwoods'],['Mudstone Pass',-1087.56,1713.61,'Berylline Vale'],['Nimbus Fields',-1168.82,809.54,'Nimbus Fields'],['Rainbow Woods',-681.99,1607.14,'Russet Highlands'],['Rosetower Woods',56.49,807.13,'Rosetower Woods'],['Sandcastle Hill',141.75,1792.22,'Zephyrus Landbridge'],['Sea of Flowers',-154.47,729.24,'Sea of Flowers'],['Sub-Idyllian Ruins',-1114.4,744.78,'Nimbus Fields'],['Tideblossom Coast',-160.88,313.13,'Tideblossom Coast'],['Twister Peaks',-161.56,1791.08,'Russet Highlands'],['Whiterose Tower',392.46,898.72,'Rosetower Woods'],['Zephyrus Landbridge',408.07,1429.76,'Zephyrus Landbridge'],['Lumenfly Valley',-366,936,'Sea of Flowers','Entrance only. Progress the story, light the incense and Twine with Flutternym to reach the elevated Bloom.',true]
 ].map(([name,x,z,region,note,entrance])=>({name,x,z,region,note,entrance,source:entrance?entranceSource:plainsSource,world:'plains'}));
 const isles=[['Glimmer Coast',68.81,35.57,'Crescent Bay'],['White Sandbank',64.52,18.53,'Crescent Bay'],['Rosy Mirelands',34.69,43.55,'Rosy Mirelands'],['Cloudreach Falls',19.66,69.94,'Cloudreach Falls'],['Coral Terrace',71.68,60.18,'Whisperwake Isles'],['Wildwater Gorge',15.32,56.73,'Wildwater Gorge'],['Mirrorsea Village',69.90,19.20,'Crescent Bay'],['Woodbay Shoals',42,46.73,'Rosy Mirelands'],['Hanging Falls Cliffsteps',25.24,74.85,'Cloudreach Falls']].map(([name,x,z,region])=>({name,x,z,region,source:islesSource,world:'isles'}));
 const normalize=s=>String(s||'').toLowerCase().replace(/^the /,'').trim();
 const entries={plains,isles};
 const atlasUrl=world=>world==='isles'?'https://aniimoguide.com/interactive-map/whisperwake':'https://aniimoguide.com/interactive-map';
 const pointLinks={'Beast Fang Ridge':'https://aniimomap.org/map/idyll/point/idyll-bloom-beast-fang-ridge-01fe46b4b551/','Brightbough Plateau':'https://aniimomap.org/map/idyll/point/idyll-bloom-brightbough-plateau-f742911ffa6c/'};
 function open(world='plains',region=''){
  if(document.getElementById('bloomAtlasDialog'))return;
  if(world!=='isles')world='plains';
  const d=document.createElement('dialog');d.id='bloomAtlasDialog';d.setAttribute('aria-labelledby','bloomAtlasTitle');
  d.innerHTML='<header><div><small>FIELD GUIDE · FAST TRAVEL</small><h2 id="bloomAtlasTitle">Bloom atlas</h2></div><button class="btn" type="button" aria-label="Close Bloom atlas" autofocus>×</button></header><div class="bloom-atlas-world" role="group" aria-label="Map region"><button class="btn" data-bloom-world="plains">Breezy Plains</button><button class="btn" data-bloom-world="isles">Whisperwake Isles</button></div><label>Search Bloom or region<input type="search" placeholder="e.g. Beast Fang Ridge"></label><div class="bloom-atlas-plot" aria-label="Bloom location diagram"></div><p class="bloom-atlas-caption">Location diagram, not terrain. Select a pin or a Bloom below for details and the external interactive terrain map.</p><div class="bloom-atlas-detail" aria-live="polite"></div><div class="bloom-atlas-list" aria-label="Bloom locations"></div>';
  const q=s=>d.querySelector(s),input=q('input'),plot=q('.bloom-atlas-plot'),detail=q('.bloom-atlas-detail'),list=q('.bloom-atlas-list');let selected=null;
  input.value=entries[world].some(p=>normalize(p.name+' '+p.region).includes(normalize(region)))?region:'';
  const coords=p=>p.world==='isles'?p.x.toFixed(2)+'% across · '+p.z.toFixed(2)+'% down':p.x+', '+p.z;
  function select(p){selected=p;detail.replaceChildren();const title=document.createElement('strong');title.textContent=p.name+' · '+p.region;const desc=document.createElement('p');desc.textContent=(p.entrance?'Entrance coordinates: ':p.world==='isles'?'Map image position: ':'Community game coordinates: ')+coords(p);detail.append(title,desc);if(p.note){const n=document.createElement('p');n.textContent=p.note;detail.append(n)}
   const links=document.createElement('div');links.className='bloom-atlas-links';const a=document.createElement('a');a.className='btn';a.href=pointLinks[p.name]||atlasUrl(world);a.target='_blank';a.rel='noopener noreferrer';a.textContent=pointLinks[p.name]?'Open exact marker ↗':'Open terrain map ↗';links.append(a);
   const source=document.createElement('a');source.href=p.source;source.target='_blank';source.rel='noopener noreferrer';source.textContent='Source ↗';links.append(source);
   if(p.world==='plains'){const b=document.createElement('button');b.className='btn';b.textContent='Copy '+(p.entrance?'entrance':'coordinates');b.onclick=async()=>{try{await navigator.clipboard.writeText(coords(p));b.textContent='Copied ✓'}catch{b.textContent=coords(p)}};links.append(b)}
   detail.append(links);for(const el of d.querySelectorAll('[data-bloom-name]'))el.setAttribute('aria-pressed',String(el.dataset.bloomName===p.name));
  }
  function render(){const terms=normalize(input.value),all=entries[world],visible=all.filter(p=>normalize(p.name+' '+p.region).includes(terms));plot.replaceChildren();list.replaceChildren();detail.replaceChildren();
   for(const b of d.querySelectorAll('[data-bloom-world]'))b.setAttribute('aria-pressed',String(b.dataset.bloomWorld===world));
   for(const p of visible){const x=world==='isles'?p.x:8+(p.x+1700)/2500*84,y=world==='isles'?p.z:8+(1950-p.z)/1750*84;
    const pin=document.createElement('button');pin.type='button';pin.className='bloom-atlas-pin';pin.dataset.bloomName=p.name;pin.style.left=x+'%';pin.style.top=y+'%';pin.textContent=p.entrance?'◇':'✦';pin.title=p.name;pin.setAttribute('aria-label',p.name+(p.entrance?' entrance':''));pin.onclick=()=>select(p);plot.append(pin);
    const row=document.createElement('button');row.type='button';row.className='btn bloom-atlas-row';row.dataset.bloomName=p.name;const name=document.createElement('strong');name.textContent=p.name+(p.entrance?' · entrance':'');const sub=document.createElement('small');sub.textContent=p.region+' · '+coords(p);row.append(name,sub);row.onclick=()=>select(p);list.append(row);
   }
   if(!visible.length){detail.textContent='No Blooms match. Clear search or choose another world.';return}
   select(visible.find(p=>normalize(p.name)===terms)||visible.find(p=>p===selected)||visible[0]);
  }
  for(const b of d.querySelectorAll('[data-bloom-world]'))b.onclick=()=>{world=b.dataset.bloomWorld;input.value='';selected=null;render()};
  input.addEventListener('input',render);q('header button').onclick=()=>d.close();d.addEventListener('close',()=>d.remove(),{once:true});document.body.append(d);render();d.showModal();
 }
 window.openBloomAtlas=open;
 window.bloomAtlasEntries=entries;
 function markup(c,rows){const sources=rows.filter(r=>!r.personal&&['permanent-bloom','event-bloom'].includes(r.kind)&&r.location);if(!sources.length)return '';
  return '<section class="codex-bloom-links"><strong>Bloom locations</strong>'+sources.map(r=>{const world=/whisperwake/i.test(r.event||catalogFor(c)[1]||'')?'isles':'plains';const region=r.location;return '<button class="btn" type="button" data-bloom-atlas="'+world+'" data-bloom-region="'+esc(region)+'">✦ View Blooms · '+esc(region)+' ›</button>'}).join('')+'<small>Bloom waypoints are separate from the Aniimo spawn.</small></section>';
 }
 window.aniimoBloomAtlasMarkup=markup;
 window.aniimoBloomCardAction=c=>{
  const rows=acquisitionFor(c.name).filter(r=>!r.personal&&['permanent-bloom','event-bloom'].includes(r.kind)&&r.location);
  if(c.caught||!rows.length)return '';
  const selected=dualBloomLocations[c.name]?selectedBloomRegion(c.name):null;
  const r=selected?(rows.find(row=>/whisperwake/i.test(row.event||'')===(selected==='whisperwake'))||rows[0]):rows[0];
  const world=/whisperwake/i.test(r.event||catalogFor(c)[1]||'')?'isles':'plains';
  return '<button class="btn codex-card-bloom" type="button" data-bloom-atlas="'+world+'" data-bloom-region="'+esc(r.location)+'">✦ Bloom map</button>';
 };
 document.addEventListener('click',e=>{const b=e.target.closest('[data-bloom-atlas]');if(!b)return;e.preventDefault();e.stopPropagation();open(b.dataset.bloomAtlas||'plains',b.dataset.bloomRegion||'')});
})();
