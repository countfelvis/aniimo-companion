/* Released Season 2 variants of returning Nova lines. Names, stats, and routes are form-specific. */
(()=>{
 const c=globalThis.ANIIMO_CATALOG;
 const moves=[["Arc Strike","Sweeps ahead and stuns targets carrying a Weakness Mark.",null],
  ["Bee-Powered Tackle","Charges into the target.",null],
  ["Blazing Fist Barrage","Spends Fruit Mark on a two-hit combo that powers up the next basic attack.",null],
  ["Blazing Rush","Raises a cascade of flame for heavy damage.",null],
  ["Boulder Toss","An Earth explosion locks down targets longer when they are low on HP.","Rock"],
  ["Bubble Barrage","Fires a five-second stream of Gacha bubbles that count as basic attack damage.",null],
  ["Chilling Gale Toss","An Ice explosion freezes targets longer when they are low on HP.","Ice"],
  ["Coin Boost","Marks a target; breaking or defeating it transfers the mark and grants Energy.",null],
  ["Coral Prison","Damages and briefly stuns enemies in front, then restores Energy.",null],
  ["Coral Spike Growth","Marks a target. Earth hits during the mark add damage and restore Energy when it ends.",null],
  ["Coral Thicket","Plants a damaging coral patch that stacks Earth debuffs for five seconds.",null],
  ["Current Jet","Hits in a line, spending Water debuff stacks for extra damage.",null],
  ["Darktide Dewdrop","Pulls enemies into a Dark field that damages and reduces their outgoing damage.","Dark"],
  ["Detect Weakness","Aim its sonar at a weak point to apply a mark and lower critical resistance.",null],
  ["Enhanced Bubble","Orange splashes, blue restores Energy, and purple boosts damage. Gold and rainbow combine them.",null],
  ["Enthusiastic Feeding","Rapidly throws Sweet Blobs. Recast to end early.",null],
  ["Fruit Shot","A flaming fruit bursts into three fragments and applies Fruit Mark.",null],
  ["Gale Force","Slams into an enemy and deals extra damage to shields.",null],
  ["Gold-Siphon Nali","Pulls enemies in for area damage and slows them.",null],
  ["Golden Patronage","Summons a helper that marks the team’s last target and returns Energy.",null],
  ["Heavy Tail Strike","Spends Fruit Mark for a more powerful hit, launch, and brief stun.",null],
  ["Ice Arc Strike","An Ice sweep that freezes targets carrying a Weakness Mark.","Ice"],
  ["Icebreaker Shatter Punch","A heavy lunge that applies six Ice debuff stacks and builds Strike Points.",null],
  ["Iceburst Droplet","Pulls enemies into an Ice field that damages and slows for six seconds.","Ice"],
  ["Majestic Stance","Damages nearby enemies and grants a short shield.",null],
  ["Mighty Boulder Toss","Slams a huge boulder into the target.","Rock"],
  ["Quicksand Trap","Creates a damaging quicksand trap and stuns enemies for three seconds.",null],
  ["Raging Tide Ram","A charging hit that clears negative effects.","Water"],
  ["Rigged Draw","Spends the rarest bubble color to strengthen the next shot and force the most common color.",null],
  ["Rockbreaker Spring Fist","Three chargeable punches; the first hit stuns for three seconds.","Rock"],
  ["Salt Vortex","Creates a sea-salt zone that heals allies inside over 2.5 seconds.",null],
  ["Shadow Fruit Shot","A Dark fruit marks targets and halves their healing received for 20 seconds.","Dark"],
  ["Shadow Trap","Places a five-second Dark field that damages and drains Energy every second.","Dark"],
  ["Showhand","Throws an exploding Coinwisp that hits harder against low-HP targets.",null],
  ["Sludge Vortex","A mud burst lowers the magic damage dealt by affected enemies.","Rock"],
  ["Spring Combo","A moving flurry that hits harder against Ice-debuffed enemies. Charging adds hits.",null],
  ["Spring Fist","Three punches that build Strike Points; charging adds reach, damage and knockback.",null],
  ["Springloaded Hammer Strike","A slowing slam that can spend five Ice debuff stacks to freeze targets.",null],
  ["Sugar-Rush Tackle","Charges, stacks Ice debuffs, and drops two Energy-restoring Sweet Blobs.",null],
  ["Sugary Downpour","Deals area damage, slows enemies, and drops four Sweet Blobs.",null],
  ["Sugary Gravity","Creates a slowing zone that prevents jumps, then pulls enemies into area damage.",null],
  ["Super Jackpot","Launches a large rainbow bubble and boosts basic attack damage for 15 seconds.",null],
  ["Super Mega Spin-Bee","Spins with two Puffby to deal repeated damage and drop Honeydew.",null],
  ["Super Water Overload","Damages a wide area ahead and applies multiple Water debuff stacks.",null],
  ["Tactical Kick","Dashes in, kicks and retreats, slowing its target.",null],
  ["Target Weakness","Marks visible enemies and lowers their Wind resistance.",null],
  ["Tide Resonance","Boosts the team’s Water damage and applies Water debuffs to nearby enemies.",null],
  ["Warning Bubble","A Water shot that sharply reduces healing received for ten seconds.",null],
  ["Water Arc Strike","A Water sweep that steals 10 Energy from marked targets.","Water"],
  ["Whirlpool Dewdrop","Pulls targets into a whirlpool that repeatedly damages and stacks Water debuffs.",null],
  ["Windfruit Toss","A Wind fruit marks targets and reduces shielding they receive for 20 seconds.","Wind"]];
 const traits={"Coraliz":["Coral Cluster Reef","Regains Energy on entry for each Earth Aniimo in its party."],"Jabster":["Knuckle Burst","Attack hits build Strike Points faster when charged. Six points unlock a short window for enhanced skills without charging."],"Eklue":["Judgment Storm","Landing a debuff grants the party a Wind damage boost for 20 seconds."],"Squashel":["Raging Fire","After a skill, the next basic attack skips to the stronger finishing hit."],"Sugarslime":["Sugary Sharing","Party Ice debuffs drop a Sweet Blob that restores Energy when collected."],"Buffby":["Honeydew Hauling","Skill hits drop Honeydew. Four pickups boost BREAK damage but make skills cost more Energy."],"Gachapus":["Bubble Gachapon","Basic attacks roll a bubble color; corresponding colors can trigger Jackpot effects."],"Pouchwisp":["The More, the Merrier","Dark allies increase the whole party’s Energy recovery rate."],"Dewple":["Dewtide Surge","Water attacks against heavily debuffed targets gain Water damage from their Water debuff stacks."]};
 const rows=[
  ["Coraliz","Grotto",1038301,["Rock","Dark"],"REGEN","Rock",2,"Whisperwake Isles",[97,105,82,101,90,50],[["Sunset Shoals","Check the Sunset Shoals cavern."],["Tidehaze Isle","Check the Tidehaze Isle cavern at night."]],"Evolve Grotto Reefish at level 62 in Sunset Shoals.",[[9,10,null,false],[10,67,20,false],[26,28,20,false],[32,67,20,false],[8,70,null,true]]],
  ["Jabster","Reefspire",1040301,["Ice","Rock"],"BREAK","Ice",26,"Whisperwake Isles",[99,88,92,86,70,107],[["Frostbound Reaches",""]],"Evolve Reefspire Prawnch at level 64 in Frostbound Reaches.",[[36,62,20,false],[35,66,20,false],[37,40,20,false],[29,30,10,false],[22,160,null,true]]],
  ["Eklue","Snowfield",1044301,["Wind","Ice"],"SUPPORT","Wind",32,"Breezy Plains",[100,120,83,91,67,49],[["Sunset Shoals","Look in snowy terrain or weather."],["Icewind Coast","Look in snowy terrain or weather."]],"Evolve Snowfield Eko at level 25 in snowy weather.",[[0,20,10,false],[13,null,null,false],[44,45,20,false],[21,20,10,false],[45,null,null,true]]],
  ["Eklue","Coastal",1044302,["Wind","Water"],"SUPPORT","Wind",32,"Breezy Plains",[100,120,83,91,67,49],[],"Evolve Coastal Eko at level 25 on Tidehaze Isle. The form guide also lists Sanctum: Soaring Glide.",[[0,20,10,false],[13,null,null,false],[44,45,20,false],[48,20,10,false],[45,null,null,true]]],
  ["Squashel","Valley",1051201,["Fire","Dark"],"BREAK","Fire",48,"Breezy Plains",[110,82,80,88,80,108],[],"Evolve Valley Squarrel at level 47 in the Squarrel arena in Sunset Shoals.",[[16,38,15,false],[31,45,15,false],[20,40,20,false],[2,85,30,false],[3,209,null,true]]],
  ["Squashel","Coastal",1051202,["Fire","Wind"],"BREAK","Fire",48,"Breezy Plains",[110,82,80,88,80,108],[["Tidehaze Isle",""]],"Evolve Coastal Squarrel at level 47 in the Squarrel arena on Tidehaze Isle.",[[16,38,15,false],[50,45,15,false],[20,40,20,false],[2,85,30,false],[3,209,null,true]]],
  ["Sugarslime","Mountain",1059301,["Ice","Rock"],"REGEN","Ice",14,"Whisperwake Isles",[90,109,70,115,81,56],[["Tidehaze Isle",""]],"Evolve Mountain Sugarfish at level 62 on Tidehaze Isle.",[[40,52,20,false],[34,52,20,false],[38,30,null,false],[15,48,null,false],[39,100,null,true]]],
  ["Sugarslime","Springwater",1059302,["Ice"],"REGEN","Ice",14,"Whisperwake Isles",[90,109,70,115,81,56],[["Frostbound Reaches",""]],"Evolve Springwater Sugarfish at level 62 in Frostbound Reaches.",[[40,52,20,false],[38,30,null,false],[15,48,null,false],[30,null,20,false],[39,100,null,true]]],
  ["Buffby","Valley",1061301,["Wind"],"BREAK","Wind",21,"Whisperwake Isles",[126,88,75,73,77,103],[],"Evolve Valley Puffby at level 62 at Cloudrift Crater in Sunset Shoals.",[[25,95,30,false],[1,25,10,false],[17,20,10,false],[24,20,20,false],[42,150,null,true]]],
  ["Buffby","Springwater",1061302,["Wind","Water"],"BREAK","Wind",21,"Whisperwake Isles",[126,88,75,73,77,103],[["Frostbound Reaches",""]],"Evolve Springwater Puffby at level 62 at the Puffby nest in Steamfall Cliffs.",[[25,95,30,false],[1,25,10,false],[27,15,10,false],[24,20,20,false],[42,150,null,true]]],
  ["Gachapus","Coastal",1062301,["Water"],"DPS","Water",12,"Whisperwake Isles",[96,124,68,95,72,51],[["Tidehaze Isle","At low tide after dark, once the fog has cleared."]],"Raise Coastal Popapus to level 62 and defeat an Aniimo from the Sparki family on Tidehaze Isle.",[[28,null,5,false],[5,140,40,false],[14,43,20,false],[47,15,10,false],[41,165,null,true]]],
  ["Pouchwisp","Coraldune",1063301,["Dark","Rock"],"REGEN","Dark",8,"Whisperwake Isles",[101,110,80,109,70,50],[["Sunset Shoals","Use Area Rewind at a Vein Coral to visit the earlier Sunset Shoals."]],"Evolve Coraldune Coinwisp at level 57 with 1 Night Stone.",[[7,null,null,false],[33,24,10,false],[4,20,10,false],[18,33,20,false],[19,100,null,true]]],
  ["Pouchwisp","Snowfield",1063302,["Dark","Ice"],"REGEN","Dark",8,"Whisperwake Isles",[101,110,80,109,70,50],[["Icewind Coast",""]],"Evolve Snowfield Coinwisp at level 57 on the Icewind Coast.",[[7,null,null,false],[33,24,10,false],[6,20,10,false],[18,33,20,false],[19,100,null,true]]],
  ["Dewple","Snowfield",1065302,["Water","Ice"],"SUPPORT","Water",6,"Whisperwake Isles",[105,115,80,90,75,50],[["Frostbound Reaches",""]],"Evolve Snowfield Dewlop at level 57 in Frostbound Reaches.",[[46,null,null,false],[49,20,10,false],[11,25,10,false],[23,20,10,false],[43,100,null,true]]],
  ["Dewple","Coastal",1065303,["Water","Dark"],"SUPPORT","Water",6,"Whisperwake Isles",[105,115,80,90,75,50],[["Tidehaze Isle","At low tide after dark, once the fog has cleared."]],"Evolve Coastal Dewlop at level 57 on Tidehaze Isle.",[[46,null,null,false],[49,20,10,false],[11,25,10,false],[12,20,10,false],[43,100,null,true]]],
 ];
 for(const [species,label,gameFormId,elements,combatRole,base,number,book,stats,areas,evolution,kit] of rows){
  const id=species+'-'+label.toLowerCase(), slug=id.toLowerCase();
  if(Object.hasOwn(c.companionForms,id))throw Error('Duplicate Season 2 form '+id);
  const reference='https://aniimoguide.com/aniidex/'+slug;
  const [HP,ATK,pdef,REGEN,mdef,BREAK]=stats,[traitName,traitDescription]=traits[species];
  c.companionForms[id]={species,label,gameFormId,elements,combatRole,prismana:false,stage:'Nova',alphaEligible:false,catalogAddedIn:2,catalog:[number,book],baseStats:{HP,ATK,'P.DEF':pdef,REGEN,'M.DEF':mdef,BREAK}};
  c.artManifest[id]={Basic:'assets/portraits-hd/'+slug+'-season2.webp'};
  c.acquisitionReference[id]=[
   ...areas.map(([location,detail])=>({kind:'habitat',location,detail,source:reference,verification:'community'})),
   {kind:'evolution',detail:evolution,source:reference,verification:'community'}
  ];
  c.aniimoSkillDatabase.forms[id]={formId:id,source:reference,status:'published-form-reference',skills:[
   {id:slug+'-trait',name:traitName,category:'Passive trait',element:base,description:traitDescription},
   {id:slug+'-attack',name:'ATK',category:'Basic attack',element:base,might:6,description:'Basic elemental attack.'},
   ...kit.map(([key,might,ep,ultimate])=>{
    const [name,description,element]=moves[key];
    return {id:slug+'-'+name.toLowerCase().replace(/[^a-z0-9]+/g,'-'),name,category:ultimate?'Ultimate':'Combat skill',element:element||base,might,ep,description};
   })
  ]};
 }
})();
