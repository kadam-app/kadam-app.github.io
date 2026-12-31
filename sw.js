/* keeps the whole app on the phone, so it opens without internet. Videos are never touched */
const C='seva-cf94b61b2512',F=["./", "manifest.webmanifest", "apple-touch-icon.png", "icon-192.png", "icon-512.png", "sk/love.webp", "sk/par-la.webp", "sk/par-be.webp", "sk/par-maya.webp", "sk/vt-sanjam.webp", "sk/vt-daya.webp", "sk/vt-santokh.webp", "sk/vt-dharam.webp", "sk/vt-nimrata.webp", "f/gurmukhi-500.woff2", "f/gurmukhi-600.woff2", "f/gurmukhi-700.woff2", "f/gurmukhi-800.woff2", "f/hand-600.woff2", "f/latin-500.woff2", "f/latin-600.woff2", "f/latin-700.woff2", "f/latin-800.woff2"],P='seva-pic-3';
/* a picture of a sakhi or a chapter is kept when it is first seen, so nothing big downloads by itself */
const pic=async q=>{const c=await caches.open(P),h=await c.match(q.url)||await caches.match(q.url);if(h)return h;const r=await fetch(q.url,{mode:'cors',credentials:'omit'});if(r.ok)await c.put(q.url,r.clone());return r};
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(F.map(u=>new Request(u,{cache:'reload'}))))));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('seva-')&&x!==C&&x!==P).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('message',e=>{if(e.data==='go')self.skipWaiting();});
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET')return;
  if(u.hostname==='i.ytimg.com'||/\/sk\/[\w-]+\.webp$/.test(u.pathname))return e.respondWith(pic(e.request));
  if(u.origin!==location.origin||u.href.startsWith(self.registration.scope+'get/'))return;
  /* the phone's own copy first. If the phone is slow to find it, the internet may answer instead */
  const mine=caches.open(C).then(c=>c.match(e.request.mode==='navigate'?'./':e.request,{ignoreSearch:true})).catch(()=>null);
  e.respondWith(new Promise((ok,no)=>{let end=0;const give=r=>{if(r&&!end){end=1;ok(r)}},web=()=>fetch(e.request).then(give,x=>mine.then(r=>r?give(r):end||no(x))),t=setTimeout(web,1500);mine.then(r=>{if(r){clearTimeout(t);give(r)}else{clearTimeout(t);if(!end)web()}})}))});
