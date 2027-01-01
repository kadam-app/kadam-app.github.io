// A small language-understanding model that runs in plain JavaScript on the device.
// It reads a question and says which teaching fits. It never writes Gurbani.
self.Engine=(()=>{
let M,V;
const dq=(o)=>{ // 8-bit rows back to numbers
  const [r,c]=o.s,q=new Int8Array(M.buf,o.o,r*c),s=new Float32Array(M.buf.slice(o.o+r*c,o.o+r*c+4*r)),f=new Float32Array(r*c);
  for(let i=0;i<r;i++)for(let j=0,k=i*c;j<c;j++,k++)f[k]=q[k]*s[i];return f};
const ff=o=>new Float32Array(M.buf.slice(o.o,o.o+4*o.n));
async function load(meta,buf){
  M={buf,meta};const t=meta.t,g=n=>t[n].s?dq(t[n]):ff(t[n]);
  V=new Map(meta.vocab.map((w,i)=>[w,i]));
  const [r,c]=t.emb.s;M.emb={q:new Int8Array(buf,t.emb.o,r*c),s:new Float32Array(buf.slice(t.emb.o+r*c,t.emb.o+r*c+4*r))};
  M.pos=g('pos');M.typ=g('typ');M.n0w=g('n0w');M.n0b=g('n0b');M.L=[];
  for(let i=0;i<meta.layers;i++){const l={};for(const k of ['q','k','v','o','u','d'])l[k]=[g(i+k+'w'),g(i+k+'b')];l.n1=[g(i+'n1w'),g(i+'n1b')];l.n2=[g(i+'n2w'),g(i+'n2b')];M.L.push(l)}
  M.W=g('W');M.B=g('B')}
function tok(s){
  s=s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[’‘]/g,"'");
  const out=[V.get('[CLS]')];
  for(const w of s.match(/[a-z0-9]+|[^\sa-z0-9]/g)||[]){let i=0,p=[];
    while(i<w.length){let e=w.length,id;for(;e>i;e--){id=V.get((i?'##':'')+w.slice(i,e));if(id!==undefined)break}
      if(id===undefined){p=[V.get('[UNK]')];break}p.push(id);i=e}
    out.push(...p);if(out.length>62)break}
  out.length=Math.min(out.length,63);out.push(V.get('[SEP]'));return out}
function lin(x,n,[W,b],a,c){const y=new Float32Array(n*c);
  for(let i=0;i<n;i++)for(let j=0;j<c;j++){let s=b[j],k=j*a,p=i*a;for(let t=0;t<a;t++)s+=W[k+t]*x[p+t];y[i*c+j]=s}return y}
function norm(x,n,[w,b],d){for(let i=0;i<n;i++){let p=i*d,m=0,v=0;for(let j=0;j<d;j++)m+=x[p+j];m/=d;for(let j=0;j<d;j++)v+=(x[p+j]-m)**2;v=Math.sqrt(v/d+1e-12);for(let j=0;j<d;j++)x[p+j]=(x[p+j]-m)/v*w[j]+b[j]}return x}
const erf=x=>{const s=x<0?-1:1;x=Math.abs(x);const t=1/(1+.3275911*x);return s*(1-((((1.061405429*t-1.453152027)*t+1.421413741)*t-.284496736)*t+.254829592)*t*Math.exp(-x*x))};
function run(q){
  const ids=tok(q),n=ids.length,d=384,H=12,h=32;let x=new Float32Array(n*d);
  for(let i=0;i<n;i++)for(let j=0;j<d;j++)x[i*d+j]=M.emb.q[ids[i]*d+j]*M.emb.s[ids[i]]+M.pos[i*d+j]+M.typ[j];
  norm(x,n,[M.n0w,M.n0b],d);
  for(const l of M.L){const Q=lin(x,n,l.q,d,d),K=lin(x,n,l.k,d,d),U=lin(x,n,l.v,d,d),A=new Float32Array(n*d);
    for(let e=0;e<H;e++)for(let i=0;i<n;i++){const a=new Float32Array(n);let mx=-1e9;
      for(let j=0;j<n;j++){let s=0;for(let t=0;t<h;t++)s+=Q[i*d+e*h+t]*K[j*d+e*h+t];a[j]=s/Math.sqrt(h);if(a[j]>mx)mx=a[j]}
      let z=0;for(let j=0;j<n;j++)z+=a[j]=Math.exp(a[j]-mx);
      for(let j=0;j<n;j++){const p=a[j]/z;for(let t=0;t<h;t++)A[i*d+e*h+t]+=p*U[j*d+e*h+t]}}
    const o=lin(A,n,l.o,d,d);for(let i=0;i<x.length;i++)x[i]+=o[i];norm(x,n,l.n1,d);
    const u=lin(x,n,l.u,d,1536);for(let i=0;i<u.length;i++)u[i]*=.5*(1+erf(u[i]/Math.SQRT2));
    const w=lin(u,n,l.d,1536,d);for(let i=0;i<x.length;i++)x[i]+=w[i];norm(x,n,l.n2,d)}
  const m=new Float32Array(d);for(let i=0;i<n;i++)for(let j=0;j<d;j++)m[j]+=x[i*d+j]/n;
  const z=Math.hypot(...m);for(let j=0;j<d;j++)m[j]/=z;
  const C=M.meta.classes,o=C.map((c,i)=>{let s=M.B[i];for(let j=0;j<d;j++)s+=M.W[i*d+j]*m[j];return s}),mx=Math.max(...o),e=o.map(v=>Math.exp(v-mx)),S=e.reduce((a,b)=>a+b);
  const R=C.map((c,i)=>[c,e[i]/S]).sort((a,b)=>b[1]-a[1]);R.m=m;return R}
// new answers need no new training: the question is compared with example questions
let X;
function refs(x){X={id:x.id,q:Int8Array.from(atob(x.b),c=>c.charCodeAt(0))}}
const unit=a=>{const z=Math.hypot(...a);return Array.from(a,v=>v/z)};
function close(id){const i=X?X.id.indexOf(id):-1;return i<0?[]:rank(unit(X.q.subarray(i*384,i*384+384)))}
function near(q){const r=run(q);if(!X)return r;const n=rank(r.m);n.old=r;return n}
function rank(m){const d=384,b={};
  X.id.forEach((c,i)=>{let s=0,z=0;for(let j=0;j<d;j++){const v=X.q[i*d+j];s+=v*m[j];z+=v*v}s/=Math.sqrt(z);if(!(b[c]>s))b[c]=s});
  const n=Object.entries(b).sort((a,b)=>b[1]-a[1]);return n}
return{load,run,tok,refs,near,close}})();
if(typeof module!=='undefined')module.exports=self.Engine;
// the same file also runs beside the page (as a worker), so that the page never freezes while a question is being understood
if(typeof WorkerGlobalScope!=='undefined'&&self instanceof WorkerGlobalScope)self.onmessage=async({data:d})=>{try{let ok;
  if(d.m){const m=JSON.parse(d.m),x=JSON.parse(d.x);await Engine.load(m,d.b);Engine.refs(x);const close={};for(const id of new Set(x.id))close[id]=Engine.close(id).slice(0,14);ok={th:m.th,close}}
  else{const n=Engine.near(d.q);ok={n:[...n],old:[...n.old]}}
  self.postMessage({i:d.i,ok})}catch(e){self.postMessage({i:d.i,e:String(e)})}};
