// Zet de items in window.LED_NIEUW (lijst met ids) op het ledscherm en controleert ze.
// Draait in een tab op http://192.168.43.1:18080. Staat een id al op het kastje, dan wordt dat item vervangen.
(async()=>{
const md5=u=>{const n=u.length,N=((n+8)>>6)+1,w=new Int32Array(N*16);for(let i=0;i<n;i++)w[i>>2]|=u[i]<<(i%4*8);w[n>>2]|=128<<(n%4*8);w[N*16-2]=n*8;const K=[...Array(64)].map((_,i)=>Math.floor(Math.abs(Math.sin(i+1))*2**32)|0),S=[7,12,17,22,5,9,14,20,4,11,16,23,6,10,15,21];let h=[1732584193,-271733879,-1732584194,271733878];for(let o=0;o<w.length;o+=16){let[a,b,c,d]=h;for(let i=0;i<64;i++){const r=i>>4;let f,g;if(r==0){f=b&c|~b&d;g=i}else if(r==1){f=d&b|~d&c;g=(5*i+1)%16}else if(r==2){f=b^c^d;g=(3*i+5)%16}else{f=c^(b|~d);g=7*i%16}const t=a+f+K[i]+w[o+g]|0,s=S[r*4+i%4];a=d;d=c;c=b;b=b+(t<<s|t>>>32-s)|0}h=[h[0]+a|0,h[1]+b|0,h[2]+c|0,h[3]+d|0]}return h.map(x=>[0,8,16,24].map(s=>(x>>>s&255).toString(16).padStart(2,'0')).join('')).join('')};
const base='http://192.168.43.1:18080',src='https://madebyvalentine.github.io/ledscherm/',wait=ms=>new Promise(r=>setTimeout(r,ms));
const lijst=async()=>(await (await fetch(base+'/programsSimple')).json()).data;
const uit={gezet:[],fouten:[]};
const items=await (await fetch(src+'items.json?net='+Date.now(),{cache:'no-store'})).json();
const extra=await (await fetch(src+'uit.json?net='+Date.now(),{cache:'no-store'})).json();
const al=new Set((await lijst()).map(p=>p.id)); let k=0; const uid=()=>'c-'+Date.now()+'-'+(k++);
document.body.innerHTML='';document.body.style.cssText='background:#444;margin:8px;display:flex;flex-wrap:wrap;gap:8px';
const nieuw=new Set(window.LED_NIEUW||[]);
for(const it of [...items,...extra].filter(i=>nieuw.has(i.id))){try{
 const u=new Uint8Array(await (await fetch(new URL(it.film,src))).arrayBuffer()),file=it.id+'.mp4',m=md5(u.slice(0,1048576)),key=m+'-'+u.length;
 const dur=await new Promise((ok,nee)=>{const v=document.createElement('video');v.onloadedmetadata=()=>ok(Math.round(v.duration*1000));v.onerror=()=>nee('film onleesbaar');v.src=URL.createObjectURL(new Blob([u],{type:'video/mp4'}))});
 const fd=new FormData();fd.append('file',new Blob([u],{type:'video/mp4'}),file);
 const up=await (await fetch(base+'/uploadMedia/1/'+key,{method:'POST',body:fd})).json();if(up.code!==200)throw 'upload '+up.code;
 const p={id:it.id,name:it.naam,width:512,height:512,play:false,isDefault:false,isUsbProgram:false,playTime:0,adapterScreen:1,screen:[],thumb:'',time:Date.now(),property:JSON.stringify({backgroundColor:0,discountType:0,discountValue:0,marqueeDensity:0,marqueeMode:0,marqueeSpeed:0,marqueeStyle:0,marqueeWidth:0,audioMd5s:[]}),windows:[{id:uid(),x:0,y:0,width:512,height:512,mediaIndex:0,effectType:0,effectProperty:JSON.stringify({style:'m_1_1_64.bmp',dir:1,speed:1,bgStyle:0,bgSpeed:3,bgFireWorksWidth:2,bgFireWorksHeight:2,bgAnimSize:20,bgAnimNum:30,rotation:0}),mediaList:[{id:uid(),name:file,type:1,md5:m,size:u.length,md5AndLength:key,path:'',duration:dur,alpha:1,width:512,height:512,thumb:'',property:JSON.stringify({scaleType:1,volume:100,anim:'NONE',enterTime:2000,cropLeft:0,cropRight:0,cropTop:0,cropBottom:0,rotation:0,playCount:0,startTime:0,endTime:0,isVolumeGradual:false,alpha:1})}]}]};
 if(it.lus){const lu=new Uint8Array(await (await fetch(new URL(it.lus.film,src))).arrayBuffer()),lm=md5(lu.slice(0,1048576)),lk=lm+'-'+lu.length,lf=new FormData();lf.append('file',new Blob([lu],{type:'video/mp4'}),it.id+'-lus.mp4');
  const l2=await (await fetch(base+'/uploadMedia/1/'+lk,{method:'POST',body:lf})).json();if(l2.code!==200)throw 'lus '+l2.code;const ml=p.windows[0].mediaList;
  for(let n=0;n<it.lus.keer;n++)ml.push({...ml[0],id:uid(),name:it.id+'-lus.mp4',md5:lm,size:lu.length,md5AndLength:lk,duration:it.lus.ms})}
 const pr=await (await fetch(base+'/uploadProgram',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(p)})).json();if(pr.code!==200)throw 'item '+pr.code;
 await wait(1000);await fetch(base+'/program/play?'+new URLSearchParams({id:it.id,name:it.naam}));await wait(3500);
 const c=document.createElement('canvas');c.width=344;c.height=172;c.getContext('2d').drawImage(await createImageBitmap(await (await fetch(base+'/logoRaw?'+Date.now())).blob()),0,0);document.body.append(c);
 uit.gezet.push([it.id,(await lijst()).some(x=>x.id===it.id&&x.play)]);
}catch(e){uit.fouten.push([it.id,String(e)])}}
const nu=await lijst();uit.opScherm=nu.map(p=>[p.id,p.name,p.play]);uit.doorGebruikerGewist=items.filter(i=>!nu.some(p=>p.id===i.id)).map(i=>i.id);uit.nietInApp=nu.filter(p=>![...items,...extra].some(i=>i.id===p.id)).map(p=>p.id);
return uit})()
