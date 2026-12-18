/* Release gate: retain stable keys, verify local assets and keep previews out of live collection. */
const fs=require('fs'),vm=require('vm'),cp=require('child_process'),assert=require('assert');
const files=fs.readdirSync('data').filter(f=>f.endsWith('.js')&&!['season2-cards.js','season2-nova.js','season2-variants.js','season2-returning.js'].includes(f)).concat('season2-cards.js','season2-nova.js','season2-variants.js','season2-returning.js');
function read(base){const ctx=vm.createContext({});for(const f of files){let raw;try{raw=base?cp.execFileSync('git',['show',base+':data/'+f],{encoding:'utf8',maxBuffer:20e6,stdio:['ignore','pipe','ignore']}):fs.readFileSync('data/'+f,'utf8')}catch(e){if(base)continue;throw e}vm.runInContext(raw,ctx,{filename:f})}return ctx}
const current=read(),c=current.ANIIMO_CATALOG,old=read(process.argv[2]||'9924e7194dac80de8ea79c5bf8c3308763a7a7a8').ANIIMO_CATALOG;
for(const field of ['companionForms','aniilogCatalog','artManifest','initialItems','acquisitionReference','personalityRecommendations']){
 for(const id of Object.keys(old[field]))assert(Object.hasOwn(c[field],id),'Removed stable catalog key: '+field+'/'+id);
}
for(const v of old.base)assert(c.base.some(n=>n[0]===v[0]),'Removed creature: '+v[0]);
const missing=[];function walk(v){if(typeof v==='string'&&/^(assets|portrait-packs)\//.test(v)&&!fs.existsSync(v))missing.push(v);else if(v&&typeof v==='object')Object.values(v).forEach(walk)}
walk(c);assert(!missing.length,'Missing artwork: '+missing.join(', '));
for(const [id,f] of Object.entries(c.companionForms)){assert(f.species&&f.label&&(Array.isArray(f.elements||c.collectionElements[id])&&(f.elements||c.collectionElements[id]).every(e=>Object.hasOwn(c.elementChart,e))), 'Invalid form metadata '+id)}
const s2Icons=current.ANIIMO_S2_SKILL_ICONS;
const season2Skills=Object.entries(c.companionForms).filter(([,f])=>f.catalogAddedIn===2&&!f.skillArtworkPending).flatMap(([id])=>c.aniimoSkillDatabase.forms[id].skills);
assert(Object.keys(s2Icons).length===season2Skills.length&&season2Skills.every(s=>/^UI_(Feature|Skillicon)_[a-zA-Z0-9_]+\.webp$/.test(s2Icons[s.id])),'Incomplete or invalid move artwork');
const season=current.ANIIMO_SEASONS.seasons.find(s=>s.id==='season-2');assert(season.announcedCount===69);const ids=new Set();for(const e of season.entries){assert(!ids.has(e.id),'Duplicate preview ID');ids.add(e.id);assert(e.status==='announced'||e.status==='verified');assert(!e.start&&!e.end||e.start&&e.end&&e.start<=e.end,'Invalid event window');if(e.status==='announced')assert(!c.companionForms[e.id]&&!c.base.some(x=>x[0]===e.name),'Unverified preview leaked into collectible catalog: '+e.id);if(e.collectionId){const id=e.collectionId;assert(e.status==='verified'&&c.companionForms[id]?.stage==='Nova'&&c.base.filter(x=>x[0]===id).length===(c.companionForms[id].prismana?1:0)&&c.aniimoSkillDatabase.forms[id]?.skills.length&&c.artManifest[id]?.Basic&&c.acquisitionReference[id]?.[0].seasonEntryId===e.id,'Incomplete verified card '+id)}}
const conchkid=c.artManifest['Conchkid-basic'];assert(Object.keys(conchkid).length===13&&!conchkid.Umbral&&new Set(Object.values(conchkid)).size===13,'Conchkid needs twelve distinct Sparkling looks');
function size(p){const st=fs.statSync(p);return st.isDirectory()?fs.readdirSync(p).reduce((n,x)=>n+size(p+'/'+x),0):st.size}
const bytes=['index.html','sw.js','assets','data','styles','scripts'].reduce((n,p)=>n+size(p),0);const optional=fs.existsSync('portrait-packs')?size('portrait-packs'):0;assert(bytes+optional<25e6,'25 MB budget exceeded including optional portrait pack');
console.log(JSON.stringify({forms:Object.keys(c.companionForms).length,verifiedAssetReferences:true,previewEntries:season.entries.length,regions:season.regions.length,bytes,totalBytes:bytes+optional,headroom:25e6-bytes-optional,optionalPortraitBytes:optional}));
