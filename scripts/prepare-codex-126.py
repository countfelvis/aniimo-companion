from pathlib import Path
p=Path('index.html');s=p.read_text()
assert 'RC54.125' in s
s=s.replace('RC54.125','RC54.126')
def change(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
change('if(ratio<1.7||ratio>2.5)throw Error("Use a full landscape Capability Awakening screenshot (not a cropped portrait)");','if(!identify&&(ratio<1.7||ratio>2.5))throw Error("Use a full landscape Capability Awakening screenshot (not a cropped portrait)");')
change('if(session)session.worker=worker;\n try{\n  await worker.setParameters({tessedit_char_whitelist:"0123456789",tessedit_pageseg_mode:"10"});','''if(session)session.worker=worker;
 try{
  let profileText='', earlyIdentity='';
  if(identify){
   progress("Identifying screenshot…");
   try{
    await worker.setParameters({tessedit_char_whitelist:"",tessedit_pageseg_mode:"11"});
    const canvas=document.createElement("canvas"),scale=Math.min(1,1600/img.naturalWidth,1600/img.naturalHeight);
    canvas.width=Math.max(1,Math.round(img.naturalWidth*scale));canvas.height=Math.max(1,Math.round(img.naturalHeight*scale));
    canvas.getContext("2d").drawImage(img,0,0,canvas.width,canvas.height);
    const result=await worker.recognize(canvas);
    if(Number(result.data.confidence)>=45)profileText=result.data.text||'';
    const capability=/capability\\s+awakening|awakening\\s+points/i.test(profileText);
    const explicit=/\\b(?:sparkling\\s+(?:type\\s*)?(?:[IVX]+|10|[1-9]|dazzling|shadow|umbral)|(?:active|current|equipped)\\s+(?:appearance|look)|personality(?:\\s+type)?\\s*[:·-]?\\s*[IE][NS][TF][JP])\\b/i.test(profileText);
    if(explicit&&!capability){
     // This is a partial profile proposal, not a numeric capability reading.
     return {kind:'profile',identity:profileText,profileText};
    }
   }catch{/* A failed optional text pass must not prevent the calibrated scanner. */}
   if(ratio<1.7||ratio>2.5)throw Error("Use a full Capability Awakening screenshot or a clearly labelled appearance/personality screen.");
  }
  await worker.setParameters({tessedit_char_whitelist:"0123456789",tessedit_pageseg_mode:"10"});''')
change('starSuggestion,identity,preferred:detectAniimoThumbs(img)','starSuggestion,identity,profileText,preferred:detectAniimoThumbs(img)')
p.write_text(s)
p=Path('sw.js');s=p.read_text();assert 'aniimo-codex-125' in s;p.write_text(s.replace('aniimo-codex-125','aniimo-codex-126'))
