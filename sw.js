const S='app-59', F=['./','index.html','manifest.json','icoon.png'];
self.addEventListener('install',e=>e.waitUntil(caches.open(S).then(c=>c.addAll(F.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==S&&x!=='beelden').map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==location.origin||u.searchParams.has('net')||u.pathname.includes('/klanten/'))return;
  e.respondWith((async()=>{
    const hit=await caches.match(e.request)||(e.request.mode==='navigate'?await caches.match('index.html'):null);
    if(hit&&e.request.mode==='navigate')e.waitUntil(fetch('index.html',{cache:'no-store'}).then(r=>r.ok&&caches.open(S).then(c=>Promise.all([c.put('index.html',r.clone()),c.put('./',r.clone())]))).catch(()=>{}));
    return hit||fetch(e.request)})())});
