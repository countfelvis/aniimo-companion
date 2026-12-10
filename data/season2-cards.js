/* Verified Nova Prismana only. Stable Collection keys are separate from the game form IDs. */
(()=>{
 const c=globalThis.ANIIMO_CATALOG;
 const season=globalThis.ANIIMO_SEASONS.seasons.find(s=>s.id==='season-2');
 const rows=[
  {name:'Frostwingel',entryId:'frostwingel',formId:1042401,role:'DPS',number:null,region:'Seasonal Keepsakes',
   stats:{ATK:129,REGEN:100,BREAK:50,'P.DEF':60,'M.DEF':89,HP:93},
   skills:[
    ['ward','Glacial Ward','Passive trait','Ice',null,null,null,null,'Basic attacks stack Frostmark; detonating marks with skills grants a shield.'],
    ['attack','Attack','Basic attack','Ice',6,0,0.3,null,'A ranged Ice strike.'],
    ['iceburst','Iceburst','Combat skill','Ice',67,20,1,null,'Creates an ice crystal that hits nearby enemies and can detonate Frostscar for extra damage.'],
    ['barrage','Icicle Barrage','Combat skill','Ice',60,20,12,null,'Boosts Ice damage and sends out repeated volleys that apply Frostscar.'],
    ['whiteout','Whiteout','Combat skill','Ice',110,20,15,null,'A blizzard slows enemies. Detonating Frostmark adds damage and can freeze targets.'],
    ['chilling-light','Chilling Light','Combat skill','Light',10,10,25,null,'Fires three radiant spikes that apply Lockdown.'],
    ['squall','Biting Squall','Ultimate','Ice',170,null,10,100,'A damaging squall slows nearby enemies and stacks Frostmark.']
   ]},
  {name:'Malevsera',entryId:'malevsera-prismana',formId:1042302,role:'BREAK',number:113,region:'Whisperwake Isles',
   stats:{ATK:84,REGEN:89,BREAK:106,'P.DEF':70,'M.DEF':98,HP:99},
   skills:[
    ['streak','Vicious Streak','Passive trait','Ice',null,null,null,null,'Break Efficiency rises as HP falls, peaking at half health.'],
    ['attack','Attack','Basic attack','Ice',6,0,null,null,'A close-range Ice strike.'],
    ['claws','Claws Out','Combat skill','Ice',30,10,0.1,null,'Attacks with a series of claw strikes.'],
    ['unmasked','Unmasked','Combat skill','Ice',55,20,10,null,'Enter Umbral to boost Ice damage. Cast again to exit, strike nearby enemies and gain a shield. Skills can consume HP or shield while Umbral is active.'],
    ['fiendish','Fiendish Hustle','Combat skill','Ice',25,10,1,null,'Lunges at the target and strikes.'],
    ['halo','Halo Hustle','Combat skill','Light',15,10,1,null,'Dashes into a Light attack that cuts healing received by enemies hit.'],
    ['verdict',"Fiend's Verdict",'Ultimate','Ice',155,null,8,100,'A flurry of claw strikes. The last hit finishes targets under 10% HP, excluding Alpha and Omega enemies.']
   ]}
 ];
 for(const {name,entryId,formId,role,number,region,stats,skills} of rows){
   const e=season.entries.find(entry=>entry.id===entryId&&entry.status==='verified'&&entry.collectionId===name);
   if(!e)continue; // Preview-only records must not become catchable by accident.
   const slug=name.toLowerCase();
   const source='https://aniidex.com/aniimo/'+slug+'/?form='+formId+'&tab=abilities';
   c.base.push([name,null,0]);
   c.companionForms[name]={species:name,label:'Prismana',prismana:true,stage:'Nova',alphaEligible:false,catalogAddedIn:2,elements:[...e.elements],gameFormId:formId};
   c.aniilogCatalog[name]=[number,region];
   c.novaBaseStats[name]=stats;
   c.personalityRoleOverrides[name]=role;
   c.acquisitionReference[name]=[{kind:e.acquisitionKind,event:'Season 2 Part 1',
      detail:e.detail+' Requires '+e.requirement+'. '+e.start+' to '+e.end+' (Americas server dates).',
      source:e.source,verification:'official',seasonEntryId:entryId}];
   // Source slots Sparkling I–X, Dazzling, and Shadow on the exact Prismana gallery above.
   const looks=['I','II','III','IV','V','VI','VII','VIII','IX','X','Dazzling','Shadow'];
   c.artManifest[name]={Basic:'assets/portraits-hd/'+slug+'-prismana.webp',
     ...Object.fromEntries(looks.map((look,i)=>[look,'assets/portraits-hd/'+slug+'-prismana-sparkling-'+String(i+1).padStart(2,'0')+'.webp']))};
   c.aniimoSkillDatabase.forms[name]={formId:name,source,status:'published-form-reference',
    skills:skills.map(([id,skill,category,element,might,ep,cooldown,ultimateCost,description])=>({
      id:slug+'-prismana-'+id,name:skill,category,element,might,ep,cooldown,ultimateCost,description
    }))};
 }
})();
