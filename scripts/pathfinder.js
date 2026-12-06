/* Read-only adventure planning: derive objectives from canonical collection records. */
(()=>{
 const normalize=v=>String(v??'').toLowerCase().trim();
 const node=(tag,cls,txt)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(txt!==undefined)n.textContent=txt;return n};
 const button=(txt,fn,cls='btn')=>{const b=node('button',cls,txt);b.type='button';b.onclick=fn;return b};
 const worldOf=(region,detail='')=>/whisperwake|crescent bay|rosy mirelands|wildwater gorge|cloudreach falls/i.test(region+' '+detail)?'isles':/breezy plains/i.test(region)?'plains':'other';
 const eligible=c=>!isAlpha(c)&&!hiddenStarter(c)&&!hiddenNova(c);
 const wish=c=>!!(c.favorite||plannerWish.has(c.name));
 const bloomKey=p=>p.world+':'+p.name;
 function progress(){try{return new Set(validateExtras34({'bloom-progress-v1':JSON.parse(localStorage.getItem(SAVE_KEY+'::bloom-progress-v1')||'[]')})['bloom-progress-v1'])}catch{return new Set()}}
 function inventoryNeeds(){
  const groups=new Map();
  for(const c of data.creatures){if(!eligible(c)||!c.caught||!c.ideal||isIrisForm(c.name)||hasBinding(c,c.ideal))continue;
   const entry=groups.get(c.ideal)||{item:c.ideal,creatures:[],available:Math.max(0,available(c.ideal))};entry.creatures.push(c);groups.set(c.ideal,entry)}
  return [...groups.values()].map(r=>({...r,short:Math.max(0,r.creatures.length-r.available)})).sort((a,b)=>b.short-a.short||a.item.localeCompare(b.item));
 }
 function snapshot(){
  const done=progress(),blooms=Object.values(window.bloomAtlasEntries||{}).flat(),creatures=data.creatures.filter(eligible),prism=creatures.filter(c=>formFor(c.name)?.prismana),needs=inventoryNeeds(),profiles=creatures.filter(c=>c.caught).map(c=>({c,pending:profileChecklist(c).filter(t=>!t.done)})).filter(r=>r.pending.length);
  return {done,blooms,creatures,prism,needs,profiles};
 }
 function atlasRows(s){
  const rows=[];
  for(const p of s.blooms)rows.push({id:'b:'+bloomKey(p),kind:'bloom',title:p.name,region:p.region,world:p.world,detail:p.entrance?'Entrance only · '+p.note:p.world==='isles'?'Recorded map position':'Community game coordinates',done:s.done.has(bloomKey(p)),favorite:false,weather:false,source:p.source,action:()=>window.openBloomAtlas(p.world,p.name)});
  for(const c of data.creatures.filter(c=>!isAlpha(c)&&!hiddenStarter(c))){
   for(const [i,r] of acquisitionFor(c.name).entries()){
    if(r.personal||!r.location||!['habitat','permanent-bloom','event-bloom'].includes(r.kind))continue;
    const kind=r.kind==='habitat'?'wild':'hunt',status=acquisitionLiveStatus(r),world=worldOf((r.event||'')+' '+(catalogFor(c)[1]||''),r.location);
    rows.push({id:'c:'+c.name+':'+i,kind,title:displayName(c),region:r.location,world,detail:r.detail,done:!!c.caught,favorite:wish(c),weather:/\brain\b|rainfall|storm|snow|night/i.test(r.detail),status,source:r.source,action:()=>openAcquisition(c.name)});
   }
  }
  for(const b of rows.filter(r=>r.kind==='bloom'))b.favorite=rows.some(r=>r.kind==='hunt'&&!r.done&&r.favorite&&r.world===b.world&&normalize(r.region).replace(/^the /,'')===normalize(b.region).replace(/^the /,''));
  const bosses=new Map();
  for(const [item,r] of Object.entries(alphaFarmingSources)){
   if(!r?.boss)continue;const e=bosses.get(r.boss)||{boss:r.boss,region:r.region||alphaMapPhotos[r.boss]?.region||'Location not recorded',items:[]};e.items.push(item);bosses.set(r.boss,e);
  }
  for(const r of bosses.values()){
   const missing=s.needs.filter(n=>n.short>0&&r.items.includes(n.item));rows.push({id:'a:'+r.boss,kind:'alpha',title:'Alpha '+r.boss,region:r.region,world:worldOf(alphaMapPhotos[r.boss]?.region||r.region),detail:r.items.join(' · '),done:missing.length===0,favorite:missing.some(n=>n.creatures.some(wish)),weather:false,missing:missing.reduce((n,x)=>n+x.short,0),action:()=>alphaMapPhotos[r.boss]?.image?openAlphaMapPhoto(r.boss):openEquipmentDetail(encodeURIComponent(r.items[0]))});
  }
  for(const item of Object.keys(data.items)){
   const r=s.needs.find(n=>n.item===item)||{item,creatures:[],available:Math.max(0,available(item)),short:0};
   const src=alphaFarmingSources[r.item];rows.push({id:'e:'+r.item,kind:'gear',title:r.item,region:src?.region||'Source not recorded',world:worldOf(alphaMapPhotos[src?.boss]?.region||src?.region),detail:r.short?r.short+' more needed'+(src?.boss?' · Alpha '+src.boss:''):r.creatures.length+' suggested bindings · '+r.available+' available',done:r.short===0,favorite:r.creatures.some(wish),weather:false,missing:r.short,action:()=>openEquipmentDetail(encodeURIComponent(r.item))});
  }
  return rows;
 }
 const kindLabel={bloom:'Bloom waypoint',wild:'Wild encounter',hunt:'Prismana hunt',alpha:'Alpha boss',gear:'Equipment'};
 const kindIcon={bloom:'✦',wild:'⌖',hunt:'◇',alpha:'⚔',gear:'◆',profile:'✓'};
 const statusText=r=>r.kind==='bloom'?(r.done?'Activated':'Undiscovered'):r.kind==='alpha'||r.kind==='gear'?(r.missing?r.missing+' needed':'No shortage'):(r.done?'Caught':r.status==='ended'?'Event ended':r.status==='upcoming'?'Upcoming':r.status==='unknown'?'Availability unverified':'Not caught');
 let d,body;
 const closeThen=fn=>{d.close();fn()};
 function row(r,desc=r.detail){
  const b=button('',()=>closeThen(r.action),'btn pf-row');const mark=node('span','pf-mark pf-'+r.kind,kindIcon[r.kind]||'✦');mark.setAttribute('aria-hidden','true');
  const text=node('span','pf-row-copy');text.append(node('strong','',r.title),node('small','',r.region||desc||''));if(desc&&r.region&&desc!==r.region)text.append(node('small','pf-detail',desc));
  const tail=node('span','pf-row-tail');tail.append(node('small',r.done?'pf-completed':'',r.kind==='profile'?'Incomplete':statusText(r)),node('span','pf-arrow','›'));b.append(mark,text,tail);return b;
 }
 function metric(value,label){const n=node('div','pf-metric');n.append(node('strong','',value),node('span','',label));return n}
 function journal(){
  const s=snapshot(),all=atlasRows(s);body.replaceChildren();
  const metrics=node('div','pf-metrics');metrics.append(metric(s.prism.filter(c=>c.caught).length+'/'+s.prism.length,'Prismana caught'),metric(s.blooms.filter(p=>s.done.has(bloomKey(p))).length+'/'+s.blooms.length,'Waypoints tracked'),metric(s.needs.reduce((n,r)=>n+r.short,0),'Gear copies needed'));body.append(metrics);
  const intro=node('p','pf-muted','Your next steps are based on your recorded collection, not predicted game progress.');body.append(intro);
  const heading=node('h3','','Recommended objectives');body.append(heading);
  const candidates=[];
  const activeHunts=all.filter(r=>r.kind==='hunt'&&!r.done&&['permanent','active'].includes(r.status)).sort((a,b)=>Number(b.favorite)-Number(a.favorite)||a.title.localeCompare(b.title));
  const bloom=all.filter(r=>r.kind==='bloom'&&!r.done).sort((a,b)=>Number(b.favorite)-Number(a.favorite)||a.title.localeCompare(b.title))[0];
  if(bloom)candidates.push({...bloom,title:'Discover '+bloom.title});
  if(activeHunts[0])candidates.push({...activeHunts[0],title:'Hunt '+activeHunts[0].title});
  const gear=all.filter(r=>r.kind==='gear'&&r.missing>0).sort((a,b)=>b.missing-a.missing)[0];if(gear)candidates.push({...gear,title:'Obtain '+gear.title});
  const bind=s.needs.find(r=>r.short===0);if(bind){const gearRow=all.find(r=>r.id==='e:'+bind.item);if(gearRow)candidates.push({...gearRow,title:'Review '+gearRow.title+' bindings'})}
  const p=s.profiles.sort((a,b)=>Number(wish(b.c))-Number(wish(a.c))||a.pending.length-b.pending.length)[0];if(p)candidates.push({kind:'profile',title:'Complete '+displayName(p.c)+' profile',region:p.pending[0].label,detail:p.pending.length+' steps remaining',action:()=>openBuild(p.c.name)});
  if(!candidates.length)body.append(node('p','pf-empty','No outstanding objectives in your recorded collection.'));
  else candidates.forEach(r=>body.append(row(r)));
  body.append(button('Explore all locations and sources ›',()=>show('atlas'),'btn pf-primary'));
  const offline=node('div','pf-season');offline.append(node('strong','','Offline portraits'),node('small','','Keep the active artwork of your caught Aniimo available on this device. Maps and screenshot OCR still require a connection.'));
  const offlineStatus=node('small');offlineStatus.setAttribute('aria-live','polite');
  const prepare=button('Cache caught portraits',async()=>{
   const controller=navigator.serviceWorker?.controller;
   if(!controller||!window.caches){offlineStatus.textContent='Offline cache not ready. Reload while online and try again.';return}
   const paths=[...new Set(s.creatures.filter(c=>c.caught).map(c=>artFor(c,chosenAppearance(c))).filter(v=>typeof v==='string'&&/^assets\/(artwork|portraits-hd|items)\/[a-zA-Z0-9._-]+$/.test(v)))];
   if(!paths.length){offlineStatus.textContent='No caught portraits to cache yet.';return}
   prepare.disabled=true;let saved=0;
   for(const path of paths){if(!offline.isConnected)break;try{const response=await fetch(path);if(response.ok&&await caches.match(new URL(path,location.href).href))saved++}catch{}offlineStatus.textContent=saved+' / '+paths.length+' portraits cached';}
   prepare.disabled=false;
  });offline.append(prepare,offlineStatus);body.append(offline);
  const summary=node('div','pf-season pf-season-callout');summary.append(node('strong','','Season 2 · Echoes of the Singing Sea'),node('small','','December 10 · 69 new Aniimo announced. Prepare your collection.'));summary.append(button('Season 2 field guide ›',()=>show('season')));body.insertBefore(summary,body.firstChild);
 }
 function atlas(){
  const s=snapshot(),all=atlasRows(s);body.replaceChildren();
  const controls=node('div','pf-filter');const search=node('input');search.type='search';search.placeholder='Search Aniimo, Bloom, region or item';search.setAttribute('aria-label','Search exploration atlas');
  const select=(label,choices)=>{const e=node('select');e.setAttribute('aria-label',label);for(const [v,t] of choices)e.append(new Option(t,v));return e};
  const world=select('World',[['all','All worlds'],['plains','Breezy Plains'],['isles','Whisperwake Isles'],['other','Other / unspecified']]);
  const kind=select('Location type',[['all','All sources'],...Object.entries(kindLabel)]);
  const status=select('Objective filter',[['all','All records'],['todo','Not completed / shortage'],['favorite','Favorites & wishlist'],['weather','Weather / time encounters'],['missing','Missing equipment']]);
  const filterGrid=node('div','pf-filter-grid');filterGrid.append(world,kind,status);controls.append(search,filterGrid);body.append(controls);
  const links=node('div','pf-map-links');links.append(button('Open terrain atlas ›',()=>closeThen(()=>openBloomAtlas('plains')),'btn pf-primary'));body.prepend(links);
  const note=node('p','pf-muted','Search all recorded sources. Regional habitats are not exact spawn pins. The terrain atlas offers documented waypoint references.');body.append(note);
  const count=node('p','pf-count');count.setAttribute('aria-live','polite');const list=node('div','pf-list');body.append(count,list);
  let limit=40;
  function draw(reset=true){
   if(reset)limit=40;const q=normalize(search.value);const rows=all.filter(r=>(world.value==='all'||world.value===r.world)&&(kind.value==='all'||kind.value===r.kind)&&(!q||normalize([r.title,r.region,r.detail,kindLabel[r.kind]].join(' ')).includes(q))&&(status.value==='all'||status.value==='todo'&&!r.done||status.value==='favorite'&&r.favorite||status.value==='weather'&&r.weather||status.value==='missing'&&r.missing>0));
   count.textContent=rows.length+' matching records';list.replaceChildren();
   if(!rows.length)list.append(node('p','pf-empty','No matching locations. Try clearing your filters.'));
   rows.slice(0,limit).forEach(r=>list.append(row(r,kindLabel[r.kind]+' · '+r.detail)));
   if(rows.length>limit)list.append(button('Show '+Math.min(40,rows.length-limit)+' more',()=>{limit+=40;draw(false)}));
  }
  search.addEventListener('input',()=>draw());for(const e of [world,kind,status])e.onchange=()=>draw();draw();
 }
 function seasonGuide(){
  const season=globalThis.ANIIMO_SEASONS?.seasons?.find(x=>x.id==='season-2');body.replaceChildren();if(!season)return;
  const hero=node('section','pf-season-hero');hero.append(node('small','','SEASON 2 · ANNOUNCED'),node('h3','',season.name),node('p','','December 10 · '+season.announcedCount+' new Aniimo announced'));body.append(hero);
  const notice=node('p','pf-muted','Preview only. Dates are subject to change; check your game server. Announced forms will not affect collection totals until catalog data is verified.');body.append(notice);
  body.append(node('h3','','Announced rewards'));
  const fmt=v=>v?new Date(v+'T12:00:00Z').toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric',timeZone:'UTC'}):'';
  for(const e of season.entries){const n=node('article','pf-season-entry');n.append(node('strong','',e.name),node('small','',e.label),node('small','',e.start?fmt(e.start)+' – '+fmt(e.end):'Availability dates not announced'));if(e.regions?.length)n.append(node('small','',e.regions.join(' · ')));body.append(n)}
  body.append(node('h3','','New areas'));
  const regions=node('div','pf-season-regions');for(const r of season.regions||[]){const n=node('div','pf-season-entry');n.append(node('strong','',r.name),node('small','',r.aliases?.length?'Also announced as '+r.aliases.join(', ')+' · map pending verification':'Map and encounters pending verification'));regions.append(n)}body.append(regions);
  const links=node('div','pf-season');for(const [key,label] of [['announcement','Official season announcement ↗'],['preview','Official update preview ↗'],['guide','Community release dates ↗']]){if(!season.sources?.[key])continue;const a=node('a','btn',label);a.href=season.sources[key];a.target='_blank';a.rel='noopener noreferrer';links.append(a)}body.append(links);
  body.append(button('Export collection backup',()=>exportBackup(),'btn pf-primary'));
 }
 function show(tab){for(const b of d.querySelectorAll('[data-pf-tab]'))b.setAttribute('aria-pressed',String(b.dataset.pfTab===tab));tab==='atlas'?atlas():tab==='season'?seasonGuide():journal()}
 window.openPathfinder=function(tab='journal'){
  if(document.getElementById('pathfinderDialog'))return;
  d=node('dialog','pf-dialog');d.id='pathfinderDialog';d.setAttribute('aria-labelledby','pfTitle');
  const h=node('header','pf-header'),copy=node('div');copy.append(node('small','','ANIIMO COMPANION · FIELD GUIDE'),node('h2','','Pathfinder’s Journal'));copy.lastChild.id='pfTitle';const close=button('×',()=>d.close());close.setAttribute('aria-label','Close Pathfinder');close.autofocus=true;h.append(copy,close);
  const tabs=node('div','pf-tabs');for(const [id,label] of [['journal','Journal'],['atlas','Atlas'],['season','Season 2']]){const b=button(label,()=>show(id));b.dataset.pfTab=id;tabs.append(b)}
  body=node('div','pf-body');d.append(h,tabs,body);const opened=d;d.addEventListener('close',()=>opened.remove(),{once:true});document.body.append(d);show(tab);d.showModal();
 };
 window.pathfinderSnapshot=snapshot;window.pathfinderAtlasRows=()=>atlasRows(snapshot());
 document.addEventListener('click',e=>{const b=e.target.closest('[data-open-pathfinder]');if(!b)return;e.preventDefault();openPathfinder(b.dataset.openPathfinder||'journal')});
})();
