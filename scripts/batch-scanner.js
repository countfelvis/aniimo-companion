/* Local-only batch scanning. Uses the existing calibrated scanner; never writes a draft. */
(()=>{
 const MAX=20, MB=20*1024*1024;
 const readBytes=file=>new Promise((resolve,reject)=>{const r=new FileReader();r.onload=()=>resolve(r.result);r.onerror=()=>reject(r.error||Error('Could not read screenshot'));r.readAsArrayBuffer(file)});
 const norm=v=>String(v||'').normalize('NFKD').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
 const matches=(text,word)=>word&&(' '+text+' ').includes(' '+word+' ');
 const eligible=()=>data.creatures.filter(c=>speciesRules(c).buildEligible!==false&&!isIrisForm(c.name));
 function identify(text,list=eligible()){
  const t=norm(String(text||'').replace(/\b(?:sparkling\s*(?:type\s*)?[:·-]?\s*|(?:active|current|equipped)\s+(?:appearance|look)\s*[:·-]?\s*(?:sparkling\s*)?(?:type\s*)?[:·-]?\s*)(?:VIII|VII|III|VI|IV|IX|II|X|V|I|10|[1-9]|Dazzling|Shadow|Umbral|Default|Basic)\b/gi,''));if(!t)return {target:'',candidates:[]};
  let found=list.filter(c=>matches(t,norm(formFor(c.name)?.species||c.name)));
  // A nickname must never override conflicting canonical species evidence.
  const nick=list.filter(c=>c.customName&&matches(t,norm(c.customName)));
  if(nick.length===1&&(!found.length||found.some(c=>c.name===nick[0].name))){
   if(!found.length)return {target:nick[0].name,candidates:nick.map(c=>c.name)};
  }
  if(!found.length)return {target:'',candidates:nick.map(c=>c.name)};
  const names=new Set(found.map(c=>norm(formFor(c.name)?.species||c.name)));
  if(names.size!==1)return {target:'',candidates:found.map(c=>c.name)};
  const explicit=found.filter(c=>{const label=norm(formFor(c.name)?.label);return label&&matches(t,label)});
  if(explicit.length===1)return {target:explicit[0].name,candidates:found.map(c=>c.name)};
  // Never guess a form when the name is shared.
  return {target:found.length===1?found[0].name:'',candidates:found.map(c=>c.name)};
 }
 function appearanceMatch(text,c){
  if(!c)return '';
  const raw=String(text||'').normalize('NFKC'), options=appearanceOptionsFor(c);
  const found=new Set();
  for(const m of raw.matchAll(/\b(?:sparkling\s*(?:type\s*)?[:·-]?\s*|(?:active|current|equipped)\s+(?:appearance|look)\s*[:·-]?\s*(?:sparkling\s*)?(?:type\s*)?[:·-]?\s*)(VIII|VII|III|VI|IV|IX|II|X|V|I|10|[1-9]|Dazzling|Shadow|Umbral|Default|Basic)\b/gi)){
   const roman=['','I','II','III','IV','V','VI','VII','VIII','IX','X'];
   const token=m[1],v=/^\d+$/.test(token)?roman[Number(token)]:/^(default|basic)$/i.test(token)?'Basic':/^(dazzling|shadow|umbral)$/i.test(token)?token[0].toUpperCase()+token.slice(1).toLowerCase():token.toUpperCase();
   if(options.includes(v))found.add(v);
  }
  // Irisalis names must include the exact set and colour, not a partial colour match.
  const t=norm(raw);
  if(/\b(?:active|current|equipped)\s+(?:appearance|look)\b/i.test(raw)){
   for(const v of options.filter(v=>v.includes(' · ')))if(matches(t,norm(v)))found.add(v);
  }
  return found.size===1?[...found][0]:'';
 }
 function personalityMatch(text,c){
  if(!c||isStarter(c))return '';
  const values=new Set([...String(text||'').matchAll(/\b(?:personality(?:\s+type)?|nature)\s*[:·-]?\s*([IE][NS][TF][JP])\b/gi)].map(m=>m[1].toUpperCase()).filter(v=>personalityTypes.includes(v)));
  return values.size===1?[...values][0]:'';
 }
 function suggestions(row){
  const c=eligible().find(c=>c.name===row.target);
  return {appearance:appearanceMatch(row.profileText||row.identity,c),personality:personalityMatch(row.profileText||row.identity,c)};
 }
 const profileOnly=r=>r.kind==='profile';
 function fields(r){return [...(!profileOnly(r)?['capabilities']:[]),...(r.appearance?['appearance']:[]),...(r.personality?['personality']:[])]}
 function conflict(rows){
  const seen=new Set();
  for(const r of rows.filter(r=>r.confirmed||r.saved))for(const f of fields(r)){const key=r.target+'::'+f;if(seen.has(key))return true;seen.add(key)}
  return false;
 }
 function draftFrom(d){
  const vals=Array.from({length:6},(_,i)=>d.values?.[i]??null);
  const gold=Array.from({length:6},(_,i)=>d.spent===0?0:d.arcs?.[i]?.value!=null&&(d.arcs[i].verifiedTotal||d.arcs[i].confidence>=.90)?d.arcs[i].value:null);
  return {vals,gold,bonus:Array.from({length:6},(_,i)=>d.bonus?.[i]??null),level:d.level??null,stars:d.stars??null,spent:d.spent??null,cp:d.cp??null,preferred:d.preferred??null};
 }
 const int=(n,min,max)=>Number.isSafeInteger(n)&&n>=min&&n<=max;
 function validate(row){
  if(!row.target)return 'Choose the exact Aniimo and form.';
  const c=eligible().find(c=>c.name===row.target);
  if(!c)return 'This form cannot receive capability stats.';
  if(isStarter(c)&&(!c.caught||!hasBinding(c,starterFang)))return 'Set up your starter and its bound Fang in the normal editor first.';
  if(row.appearance&&!appearanceOptionsFor(c).includes(row.appearance))return 'Choose a valid appearance for this form.';
  if(row.personality&&(isStarter(c)||!personalityTypes.includes(row.personality)))return 'Choose a valid personality.';
  if(profileOnly(row))return row.appearance||row.personality?'':'Select an appearance or personality to record.';
  const d=row.draft;if(!d)return 'Scan or enter the values first.';
  if(!int(d.level,1,70)||!int(d.stars,1,7)||!int(d.spent,0,82))return 'Confirm level, rank and spent Awakening Points.';
  if(d.cp!==null&&!int(d.cp,1,99999999))return 'Combat power must be a positive whole number.';
  if(!d.vals.every(v=>int(v,0,20))||!d.gold.every(v=>int(v,0,20))||!d.bonus.every(v=>int(v,0,30)))return 'Confirm all six circle, acquired and cyan bonus values.';
  const innate=d.vals.map((v,i)=>v-d.gold[i]);
  if(!innate.every(v=>int(v,0,10)))return 'Circle total minus gold points must be 0–10.';
  const cap=d.level>=60?20:d.level>=55?19:d.level>=50?15:d.level>=40?12:10;
  if(d.vals.some(v=>v>cap))return 'A circle exceeds the level capability cap.';
  if(d.gold.reduce((a,b)=>a+b,0)!==d.spent)return 'Gold points must add up to the spent total.';
  const budget=data.builds?.[c.name]?.budget??autoBudget({level:d.level,stars:d.stars});
  if(budget!==null&&d.spent>budget)return 'Spent points exceed the budget.';
  return '';
 }
 function commit(rows){
  const selected=rows.filter(r=>r.confirmed&&!r.saved);
  if(!selected.length)throw Error('Confirm at least one screenshot.');
  if(conflict(rows))throw Error('Two confirmed screenshots update the same form and field. Confirm only one.');
  for(const r of selected){const e=validate(r);if(e)throw Error(e);}
  const before=JSON.stringify(data),snap=JSON.parse(before);
  try{
   for(const r of selected){
    const c=data.creatures.find(c=>c.name===r.target),d=r.draft;
    if(!profileOnly(r)){const b=buildFor(c.name);
    Object.assign(b,{stars:d.stars,level:d.level,inputMode:'after',innate:d.vals.map((v,i)=>v-d.gold[i]),spent:[...d.gold],bonuses:[...d.bonus],observedSpent:d.spent,userConfirmedBuild:true,buildConfirmedAt:new Date().toISOString()});
    if(d.cp!==null)b.cp=d.cp;
    if(Array.isArray(d.preferred)&&d.preferred.length===6)b.recommended=d.preferred.flatMap((v,i)=>v?[i]:[]);
    delete b.verifiedNote;}
    if(r.appearance){const owned=unlockedLooks(c);c.appearance||={};c.appearance.unlocked=[...new Set([...owned,r.appearance])];c.appearance.variant=r.appearance;c.appearanceReviewed=true;c.appearanceConfirmed=true;}
    if(r.personality)c.personality=r.personality;
    c.caught=true;if(!isStarter(c)&&formFor(c.name)&&!formFor(c.name)?.prismana){data.collectionView ||= {};data.collectionView.formVisibility ||= {};data.collectionView.formVisibility[c.name]=true;}
   }
   save();if(!rc392Persisted())throw Error('The collection could not be saved. All batch changes were rolled back.');
  }catch(e){rc392RestoreObject(data,snap);throw e;}
  selected.forEach(r=>{r.saved=true;r.confirmed=false});
  return selected.length;
 }
 const api={identify,draftFrom,validate,commit,appearanceMatch,personalityMatch,conflict};window.aniimoBatchScanner=api;
 function open(){
  if(document.getElementById('batchScannerDialog'))return;
  const intake=!!document.querySelector('#dialog [data-quick-start="1"]');const intakeSelected=intake?[...document.querySelectorAll("#bulklist input:checked")].map(i=>i.dataset.name):[];
  const rows=[];let undo=null;const session={worker:null};let running=false,closed=false,cancel=false;
  const dialog=document.createElement('dialog');dialog.id='batchScannerDialog';dialog.setAttribute('aria-labelledby','batchScannerTitle');
  dialog.innerHTML='<header><div><small>COLLECTION · GUIDED IMPORT</small><h2 id="batchScannerTitle">Import screenshots</h2></div><button type="button" class="btn" data-batch-close aria-label="Close">✕</button></header><p class="batch-hint">Add up to 20 screenshots from your game. Capability Awakening, clearly labelled appearances and personalities are supported. Review the matches, then update your collection. Screenshots stay on this device.</p><label class="btn batch-upload"><span class="batch-upload-icon" aria-hidden="true">▣</span><strong>Add screenshots</strong><small>Choose one or many images</small><input type="file" accept="image/*" multiple hidden data-batch-files></label><div class="batch-actions"><button class="btn primary" data-batch-start disabled>Scan screenshots</button><button class="btn" data-batch-cancel hidden>Stop after current</button></div><div class="batch-progress" aria-live="polite" data-batch-summary></div><p data-batch-status role="status" aria-live="polite">No screenshots selected.</p><div data-batch-rows></div><footer><button class="btn primary" data-batch-apply disabled>Apply confirmed profiles</button><button class="btn batch-undo" data-batch-undo hidden>Undo last import</button><small>Only confirmed fields change. Other information stays as it is.</small></footer>';
  const q=s=>dialog.querySelector(s),list=q('[data-batch-rows]'),status=q('[data-batch-status]'),start=q('[data-batch-start]'),apply=q('[data-batch-apply]');
  function refresh(){
   q('[data-batch-files]').disabled=running;start.disabled=running||!rows.some(r=>r.state==='queued');q('[data-batch-cancel]').hidden=!running;
   const confirmed=rows.filter(r=>r.confirmed&&!r.saved&&!validate(r));
   const count=confirmed.length, duplicate=conflict(rows);
   const profiles=new Set(rows.filter(r=>r.target&&r.state!=='duplicate').map(r=>r.target)).size,waiting=rows.filter(r=>r.state==='review'&&!r.saved&&validate(r)).length;
   q('[data-batch-summary]').textContent=rows.length+' images · '+profiles+' matched profile'+(profiles===1?'':'s')+' · '+rows.filter(r=>r.saved).length+' applied · '+count+' confirmed'+(waiting?' · '+waiting+' need review':'')+(duplicate?' · Same field twice — uncheck one':'');
   apply.disabled=running||!count||duplicate;apply.textContent='Apply '+(count?new Set(confirmed.map(r=>r.target)).size:'')+' confirmed profile'+(new Set(confirmed.map(r=>r.target)).size===1?'':'s');q('[data-batch-undo]').hidden=!undo;
  }
  function num(label,value,min,max,set){
   const l=document.createElement('label');l.textContent=label;const inp=document.createElement('input');inp.type='number';inp.inputMode='numeric';inp.min=min;inp.max=max;inp.step=1;inp.value=value??'';inp.oninput=()=>set(inp.value===''?null:Number(inp.value));l.append(inp);return l;
  }
  function draw(r){
   const card=r.card;card.replaceChildren();const h=document.createElement('div');h.className='batch-row-head';const img=document.createElement('img');img.src=r.url;img.alt='Selected Awakening screenshot';img.loading='lazy';img.onclick=()=>{img.dataset.zoom=img.dataset.zoom==='yes'?'no':'yes'};const title=document.createElement('div');const n=document.createElement('strong');n.textContent=r.file.name;const st=document.createElement('small');st.textContent=r.saved?'✓ Applied':r.state==='queued'?'Waiting to scan':r.state==='reading'?'Scanning…':r.state==='error'?'Manual review needed':r.state==='duplicate'?'Duplicate screenshot · skipped':profileOnly(r)?'Appearance / personality':'Capability Awakening';title.append(n,st);h.append(img,title);
   if(!r.saved&&r.state!=='reading'){const remove=document.createElement('button');remove.type='button';remove.className='btn batch-remove';remove.textContent='Remove';remove.disabled=running;remove.setAttribute('aria-label','Remove '+r.file.name);remove.onclick=()=>{if(running)return;rows.splice(rows.indexOf(r),1);URL.revokeObjectURL(r.url);card.remove();refresh()};h.append(remove)}
   card.append(h);
   if(r.saved||r.state==='queued'||r.state==='reading'||r.state==='duplicate')return;
   const sel=document.createElement('select');sel.setAttribute('aria-label','Exact Aniimo form');sel.append(new Option('Choose exact Aniimo / form',''));
   const sorted=eligible().sort((a,b)=>Number(r.candidates?.includes(b.name))-Number(r.candidates?.includes(a.name))||displayName(a).localeCompare(displayName(b)));
   for(const c of sorted)sel.append(new Option(displayName(c)+(c.customName?' · '+c.customName:'')+(c.caught?' · caught':''),c.name));sel.value=r.target||'';
   const targetLabel=document.createElement('label');targetLabel.textContent=r.target?'Suggested target — verify form':'Choose exact target';targetLabel.append(sel);card.append(targetLabel);
   if(r.identity){const line=document.createElement('small');line.textContent='Detected label: '+r.identity.slice(0,100);card.append(line)}
   if(r.error){const line=document.createElement('small');line.textContent=r.error;card.append(line)}
   const mismatch=document.createElement('p');mismatch.className='batch-warning';card.append(mismatch);
   const details=document.createElement('details');details.open=!r.confirmed&&!!validate(r);const sum=document.createElement('summary');sum.textContent='Review capability values';details.append(sum);
   const d=r.draft||(r.draft=draftFrom({})),meta=document.createElement('div');meta.className='batch-meta';
   const check=document.createElement('input');check.type='checkbox';const confirmed=document.createElement('label');confirmed.className='batch-confirm';confirmed.append(check,document.createTextNode(' Confirm these changes'));
   function change(){r.confirmed=false;check.checked=false;const error=validate(r);mismatch.textContent=error||(profileOnly(r)?'Only selected profile details will change.':data.builds?.[r.target]?.userConfirmedBuild?'Existing capability readings will be replaced when confirmed.':'Ready to confirm');mismatch.dataset.ready=String(!error);check.disabled=!!error;sum.textContent=error?'Review capability values':('Lv. '+d.level+' · Rank '+d.stars+(d.cp?' · '+d.cp.toLocaleString()+' CP':'')+' · Review capability values');refresh()}
   const extraPanel=document.createElement('details');extraPanel.className='batch-extra-panel';const extraTitle=document.createElement('summary');extraTitle.textContent='Appearance & personality';extraPanel.append(extraTitle);const extra=document.createElement('div');extra.className='batch-extras';extraPanel.append(extra);card.append(extraPanel);
   function extras(){
    extra.replaceChildren();const c=eligible().find(c=>c.name===r.target);extraPanel.hidden=!c;if(!c)return;extraPanel.open=profileOnly(r)||!!r.appearance||!!r.personality;
    const look=document.createElement('label');look.textContent='Appearance';const ls=document.createElement('select');ls.setAttribute('aria-label','Appearance');ls.append(new Option('Keep existing appearance',''));for(const v of appearanceOptionsFor(c))ls.append(new Option(appearanceLabel(v),v));ls.value=r.appearance||'';look.append(ls);extra.append(look);
    const preview=document.createElement('div');preview.className='batch-look-preview';extra.append(preview);
    function updatePreview(){preview.replaceChildren();if(!r.appearance)return;const src=artFor(c,r.appearance),im=document.createElement('img');if(src){im.src=src;im.alt=appearanceLabel(r.appearance);preview.append(im)}const label=document.createElement('span');label.textContent=appearanceLabel(r.appearance)+' · will unlock and activate';preview.append(label)}
    ls.onchange=()=>{r.appearance=ls.value;updatePreview();change()};updatePreview();
    if(!isStarter(c)){const pl=document.createElement('label');pl.textContent='Personality';const ps=document.createElement('select');ps.setAttribute('aria-label','Personality');ps.append(new Option('Keep existing personality',''));for(const v of personalityTypes)ps.append(new Option(v,v));ps.value=r.personality||'';pl.append(ps);ps.onchange=()=>{r.personality=ps.value;change()};extra.append(pl)}
   }
   extras();
   sel.onchange=()=>{r.target=sel.value;Object.assign(r,suggestions(r));extras();change()};
   for(const [key,label,min,max] of [['level','Level',1,70],['stars','Rank',1,7],['spent','Spent',0,82],['cp','CP (optional)',1,99999999]])meta.append(num(label,d[key],min,max,v=>{d[key]=v;change()}));
   details.append(meta);const grid=document.createElement('div');grid.className='batch-stat-grid';
   for(const name of ['Capability','Circle','Gold','Cyan']){const e=document.createElement('small');e.textContent=name;grid.append(e)}
   for(const i of capabilityDisplayOrder){const e=document.createElement('strong');e.textContent=attrs[i];grid.append(e);for(const [key,max] of [['vals',20],['gold',20],['bonus',30]]){const input=num(attrs[i]+' '+key,d[key][i],0,max,v=>{d[key][i]=v;change()});input.firstChild.remove();input.querySelector('input').setAttribute('aria-label',attrs[i]+' '+key);grid.append(input)}}details.append(grid);if(!profileOnly(r))card.append(details);card.append(confirmed);
   check.onchange=()=>{r.confirmed=check.checked&&!validate(r);if(r.confirmed)details.open=false;refresh()};change();
  }
  q('[data-batch-files]').onchange=e=>{
   const files=[...e.target.files];let skipped=0;if(running){e.target.value='';return;}
   for(const file of files){if(rows.length>=MAX||!file.type.startsWith('image/')||file.size>MB){skipped++;continue}const card=document.createElement('article');card.className='batch-row';const r={file,url:URL.createObjectURL(file),card,state:'queued'};rows.push(r);list.append(card);draw(r)}
   e.target.value='';status.textContent=rows.length+' queued/loaded'+(skipped?' · '+skipped+' skipped (limit or unsupported file)':'');refresh();
  };
  start.onclick=async()=>{if(running)return;running=true;cancel=false;refresh();
   try{for(const [i,r] of rows.entries()){if(cancel||closed)break;if(r.state!=='queued')continue;r.state='reading';draw(r);status.textContent='Scanning '+(i+1)+' of '+rows.length+'…';
    try{const previous=rows.filter(x=>x!==r&&x.file.size===r.file.size&&(['review','saved'].includes(x.state)||x.saved));
     if(previous.length){const bytes=new Uint8Array(await readBytes(r.file));let duplicate=false;for(const x of previous){const prior=new Uint8Array(await readBytes(x.file));if(bytes.length===prior.length&&bytes.every((v,i)=>v===prior[i])){duplicate=true;break}}if(duplicate){r.state='duplicate';r.error='Repeated screenshot · skipped';draw(r);continue}}
     const img=new Image();img.src=r.url;await img.decode();const d=await scanAniimoScreenshot(img,msg=>{if(!closed)status.textContent=(i+1)+' / '+rows.length+' · '+msg},{identify:true,session});if(closed)break;r.identity=d.identity||'';r.profileText=d.profileText||r.identity;let m=identify(r.identity);if(!m.candidates.length&&r.profileText!==r.identity)m=identify(r.profileText);r.target=m.target;r.candidates=m.candidates;r.kind=d.kind==='profile'?'profile':'capabilities';r.draft=draftFrom(d);Object.assign(r,suggestions(r));r.state='review'}catch(e){if(closed)break;r.error=e.message||'Scan unavailable';r.state='error';r.draft=draftFrom({})}draw(r)
   }}finally{if(session.worker){try{await session.worker.terminate()}catch{}session.worker=null}running=false;for(const r of rows){const button=r.card.querySelector('.batch-remove');if(button)button.disabled=false}if(!closed){status.textContent=cancel?'Stopped. Review scanned rows or resume queued images.':'Scan complete. Review and confirm each result.';refresh()}}
  };
  q('[data-batch-cancel]').onclick=()=>{cancel=true;status.textContent='Stopping after this screenshot…'};
  apply.onclick=()=>{try{const before=JSON.stringify(data),selected=rows.filter(r=>r.confirmed&&!r.saved),n=commit(rows);undo={before,after:JSON.stringify(data),selected};rows.filter(r=>r.saved).forEach(draw);status.textContent='✓ '+n+(selected.every(r=>!profileOnly(r))?' builds applied.':' screenshots applied.')+' Other fields remain unchanged.';refresh()}catch(e){status.textContent=e.message}};
  q('[data-batch-undo]').onclick=()=>{if(!undo)return;if(JSON.stringify(data)!==undo.after||!rc392Persisted()){status.textContent='Collection changed since import. Use Backup & recovery instead.';return}const current=JSON.parse(undo.after);try{rc392RestoreObject(data,JSON.parse(undo.before));save();if(!rc392Persisted())throw Error('Undo could not be saved.');for(const r of undo.selected){r.saved=false;r.confirmed=false;draw(r)}undo=null;status.textContent='Last import undone.';refresh()}catch(e){rc392RestoreObject(data,current);status.textContent=e.message}};
  function close(){if(running){status.textContent='Stop after current before closing.';return}if(rows.some(r=>!r.saved&&r.state!=='duplicate')&&!confirm('Discard unsaved batch screenshots?'))return;closed=true;dialog.close()}
  q('[data-batch-close]').onclick=close;dialog.addEventListener('cancel',e=>{e.preventDefault();close()});
  dialog.addEventListener('close',()=>{closed=true;rows.forEach(r=>URL.revokeObjectURL(r.url));dialog.remove();if(rows.some(r=>r.saved))setTimeout(()=>{try{render();if(intake){rc485Write("collection",{caught:[...new Set([...intakeSelected,...rows.filter(r=>r.saved).map(r=>r.target)])]});openCaughtChecklist(true)}}catch(e){console.error('Batch saved; refresh failed',e)}},200)},{once:true});document.body.append(dialog);dialog.showModal();
 }
 window.openAniimoBatchScanner=open;
 document.addEventListener('click',e=>{if(e.target.closest('[data-open-batch-scan]')){e.preventDefault();open()}});
})();
