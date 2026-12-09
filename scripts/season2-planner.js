/* Season 2 planning, deliberately independent of saved collection schema. */
(()=>{
 const season=globalThis.ANIIMO_SEASONS?.seasons?.find(s=>s.id==='season-2');
 if(!season)return;
 const el=(tag,cls,txt)=>{const x=document.createElement(tag);if(cls)x.className=cls;if(txt!=null)x.textContent=txt;return x};
 const date=(v)=>new Date(v+'T12:00:00Z').toLocaleDateString(undefined,{month:'short',day:'numeric',timeZone:'UTC'});
 const today=()=>{const p=new Intl.DateTimeFormat('en-US',{timeZone:'Etc/GMT+4',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());const v=k=>p.find(x=>x.type===k).value;return v('year')+'-'+v('month')+'-'+v('day')};
 const windows=e=>e.windows||((e.start&&e.end)?[{start:e.start,end:e.end,regions:e.regions}]:[]);
 function status(e,t=today()){const w=windows(e);return w.some(x=>t>=x.start&&t<=x.end)?'Available window':w.some(x=>t<x.start)?'Upcoming':w.length?'Ended':'Announced'}
 function simulate(values,rec){
  if(values.length!==6||values.some(v=>!Number.isInteger(v)||v<0||v>9)||rec.length!==2||new Set(rec).size!==2||rec.some(i=>!Number.isInteger(i)||i<0||i>5))throw Error('Enter six innate values from 0 to 9 and select two recommended attributes.');
  const v=values.slice(),steps=[];
  while(rec.some(i=>v[i]<9)){
   const next=v.slice(),capped=rec.filter(i=>v[i]===9);
   for(const i of rec)if(v[i]<9)next[i]++;
   if(capped.length){const low=Math.min(...v),choices=v.map((n,i)=>n===low&&next[i]<9?i:-1).filter(i=>i>=0);if(!choices.length)return {values:v,steps,cost:steps.length*4,tie:v.map((n,i)=>n===low?i:-1).filter(i=>i>=0),nextCost:4};if(choices.length!==1)return {values:v,steps,cost:steps.length*4,tie:choices,nextCost:4};next[choices[0]]++}
   steps.push(next.slice());v.splice(0,6,...next);
  }return {values:v,steps,cost:steps.length*4};
 }
 globalThis.aniimoPrismanaMarkPreview=simulate;
 const names=['ATK','REGEN','BREAK','P.DEF','M.DEF','HP'];
 function planner(initialName=''){
  if(document.querySelector('.s2-mark-dialog'))return;
  const d=el('dialog','s2-mark-dialog');d.setAttribute('aria-label','Prismana Mark planner');
  const close=el('button','btn','Close');close.type='button';close.onclick=()=>d.close();
  const h=el('h2','','Prismana Mark planner'),note=el('p','muted','Use starting innate potential only, excluding Capafruit and allocated points. This preview does not change your collection.');
  const select=el('select');select.setAttribute('aria-label','Load saved companion stats');select.append(new Option('Enter values manually',''));
  for(const c of data.creatures.filter(c=>c.caught&&formFor(c.name)?.prismana&&speciesRules(c).buildEligible!==false))select.append(new Option(displayName(c),c.name));
  const grid=el('div','s2-mark-grid'),inputs=[],checks=[];
  names.forEach(n=>{const row=el('label','s2-mark-row');const label=el('span','',n),input=el('input'),check=el('input');input.type='number';input.min=0;input.max=9;input.step=1;input.setAttribute('aria-label',n+' innate potential');check.type='checkbox';check.setAttribute('aria-label',n+' recommended attribute');row.append(label,input,check);grid.append(row);inputs.push(input);checks.push(check)});
  const result=el('div','s2-mark-result');result.setAttribute('aria-live','polite');
  function update(){try{if(inputs.some(i=>i.value===''))throw Error('Enter all six starting innate values.');const v=inputs.map(i=>Number(i.value)),rec=checks.flatMap((c,i)=>c.checked?[i]:[]),r=simulate(v,rec);result.textContent=r.tie?('Confirmed preview: '+r.cost+' marks for '+r.steps.length+' upgrades. Next upgrade costs 4 marks; lowest-stat tie: '+r.tie.map(i=>names[i]).join(', ')+'. In-game tie behavior is unverified.'):r.cost?('Total: '+r.cost+' marks · '+r.steps.length+' upgrades. Projected innate: '+names.map((n,i)=>n+' '+r.values[i]).join(' · ')):'Both recommended attributes are already capped.'}catch(e){result.textContent=e.message}}
  select.onchange=()=>{const b=data.builds?.[select.value];inputs.forEach((x,i)=>x.value=b&&(!b.capafruit||b.inputMode==='before')?(b.innate?.[i]??''):'');const rec=b?recommendedIndices(b):[];checks.forEach((x,i)=>x.checked=rec.includes(i));update()};grid.addEventListener('input',update);
  d.append(h,note,select,el('small','muted','Attribute · innate value · recommended'),grid,result,close);document.body.append(d);d.addEventListener('close',()=>d.remove(),{once:true});d.showModal();if(initialName&&[...select.options].some(o=>o.value===initialName)){select.value=initialName;select.onchange()}else update();
 }
 function mount(){const root=document.getElementById('season2Preview');if(!root||root.dataset.seasonPlanner)return;root.dataset.seasonPlanner='1';const content=root.querySelector('.season2-content');if(!content)return;
  const badge=root.querySelector('.season2-badge');if(badge)badge.textContent=today()<season.releaseDate?'Upcoming':'Season guide';
  content.replaceChildren();const intro=el('p','muted','Seasonal acquisition windows · Americas calendar dates; exact server hours may differ. Announced forms remain separate from verified collection cards.');content.append(intro);
  const filter=el('select');filter.setAttribute('aria-label','Filter seasonal acquisition');[['all','All acquisition methods'],['seasonal','Seasonal Prismana'],['regional','Regional Prismana'],['handbook','Companion Handbook'],['achievement','Season Achievement'],['legendary-journey','Legendary Journey']].forEach(([v,t])=>filter.append(new Option(t,v)));content.append(filter);
  const grid=el('div','season2-grid');content.append(grid);
  function draw(){grid.replaceChildren();for(const e of season.entries.filter(e=>filter.value==='all'||e.acquisitionKind===filter.value)){const card=el('article','s2-season-entry'),title=el('strong','',e.name),label=el('small','',e.label),state=el('small','s2-season-status',status(e));card.append(title,label,state);for(const w of windows(e)){card.append(el('small','',date(w.start)+' – '+date(w.end)+(w.regions?.length?' · '+w.regions.join(' / '):'')))}if(e.detail)card.append(el('small','',e.detail));grid.append(card)}}
  filter.onchange=draw;draw();
  const regions=el('details','s2-region-directory');regions.append(el('summary','','New Whisperwake Isles areas'));for(const r of season.regions)regions.append(el('p','',r.name+' · map coordinates pending'));content.append(regions);
  const mark=el('button','btn','Open Prismana Mark planner');mark.type='button';mark.onclick=()=>planner();content.append(mark);
  const source=el('a','','Official Season 2 patch notes ↗');source.href=season.sources.patchNotes;source.target='_blank';source.rel='noopener noreferrer';content.append(source);
 }
 globalThis.openPrismanaMarkPlanner=planner;
 const match=e=>data.creatures.find(c=>c.name===e.name&&formFor(c.name)?.prismana);
 function updateProgress(){const root=document.getElementById('season2Preview');if(!root)return;const entries=season.entries.filter(e=>e.label.startsWith('Prismana'));let p=root.querySelector('.s2-season-progress');if(!p){p=el('div','s2-season-progress');p.setAttribute('aria-live','polite');root.querySelector('.season2-content')?.prepend(p)}const verified=entries.filter(e=>match(e)),caught=verified.filter(e=>match(e).caught);p.textContent=caught.length+' / '+verified.length+' catalogued seasonal Prismana caught · '+(entries.length-verified.length)+' announced entries awaiting verified cards';}
 function attachStudio(){const root=document.getElementById('dialog');if(!root)return;const setup=root.querySelector('#companionSetup');if(!setup||root.querySelector('.s2-studio-mark'))return;const key=setup.dataset.companionName;const c=data.creatures.find(x=>x.name===key);if(!c?.caught||!formFor(c.name)?.prismana||speciesRules(c).buildEligible===false)return;const b=el('button','btn s2-studio-mark','Plan Prismana Mark upgrades ›');b.type='button';b.onclick=()=>planner(c.name);setup.after(b);}
 mount();updateProgress();
 let queued=false;new MutationObserver(()=>{if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;mount();attachStudio();const root=document.getElementById('season2Preview'),p=root?.querySelector('.s2-season-progress');const entries=season.entries.filter(e=>e.label.startsWith('Prismana')),verified=entries.filter(e=>match(e)),caught=verified.filter(e=>match(e).caught);const next=caught.length+' / '+verified.length+' catalogued seasonal Prismana caught · '+(entries.length-verified.length)+' announced entries awaiting verified cards';if(!p||p.textContent!==next)updateProgress()})}).observe(document.body,{childList:true,subtree:true});
})();
