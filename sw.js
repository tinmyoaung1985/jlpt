const C='jlpt-v85';
const SC='jlpt-strokes-1',SF=['n5','n4','n3','n2','n1'].map(l=>'strokes_'+l+'.json');
const AC='jlpt-audio-1';
const FILES=['./','index.html','data.json','quiz.json','furi.json','kanji.json','exam.json','vocab.json','vocab_n2.json','vocab_n3.json','vocab_n4.json','vocab_n5.json','silence.mp3','manifest.json','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(FILES)).catch(()=>{}))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C&&k!==SC&&k!==AC).map(k=>caches.delete(k)))).then(()=>self.clients.claim()).then(()=>{caches.open(SC).then(async c=>{for(const f of SF)if(!await c.match(f))await c.add(f).catch(()=>{})})})));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;
  if(/\/strokes_n\d\.json$/.test(new URL(e.request.url).pathname)){e.respondWith(caches.open(SC).then(async c=>{const m=await c.match(e.request);if(m)return m;const r=await fetch(e.request);if(r.ok)c.put(e.request,r.clone());return r}));return}
  if(/\/audio\/[^/]+\.mp3$/.test(new URL(e.request.url).pathname)){e.respondWith(audio(e.request));return}
  e.respondWith(fetch(e.request,{cache:'no-cache'}).then(r=>{if(r.ok){const c=r.clone();caches.open(C).then(x=>x.put(e.request,c))}return r}).catch(()=>caches.match(e.request,{ignoreSearch:true})));
});
// listening audio: cached on first play; Safari needs proper 206 answers to Range requests
async function audio(q){
  const c=await caches.open(AC),u=q.url.split('?')[0];let r=await c.match(u);
  if(!r){r=await fetch(u);if(!r.ok||r.status!==200)return r;await c.put(u,r.clone()).catch(()=>{})}
  const g=/bytes=(\d*)-(\d*)/.exec(q.headers.get('range')||'');if(!g||(!g[1]&&!g[2]))return r;
  const b=await r.arrayBuffer(),n=b.byteLength,s=g[1]?+g[1]:Math.max(0,n-g[2]),e=g[1]&&g[2]?Math.min(+g[2],n-1):n-1;
  if(s>=n)return new Response(null,{status:416,headers:{'Content-Range':'bytes */'+n}});
  return new Response(b.slice(s,e+1),{status:206,headers:{'Content-Type':'audio/mpeg','Accept-Ranges':'bytes','Content-Length':String(e-s+1),'Content-Range':`bytes ${s}-${e}/${n}`}});
}
