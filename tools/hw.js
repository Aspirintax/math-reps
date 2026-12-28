/* ---------- On-device handwriting reader (offline edition) ----------
   Reads digits, minus, decimal point and R from the pad's ANSWER box with a small neural network
   (trained on MNIST digits plus R), then learns this writer's own handwriting: every answer that
   grades correct, or that is confirmed with "That's what I wrote", is saved as a personal example. */
window.HW=(function(){
  const M=window.HW_MODEL,L=[];
  for(let i=0;M["W"+i];i++){const w=M["W"+i],raw=atob(w.q),q=new Int8Array(raw.length);for(let k=0;k<raw.length;k++)q[k]=(raw.charCodeAt(k)<<24)>>24;
    const f=new Float32Array(q.length);for(let k=0;k<q.length;k++)f[k]=q[k]*w.s;L.push({W:f,b:Float32Array.from(M["b"+i]),n:w.shape[0],m:w.shape[1]})}
  const LAB="0123456789R",KEY="mathreps-hw",CAP=40;
  let mine={};try{mine=JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){}
  const cache={};function vecs(c){if(!cache[c])cache[c]=(mine[c]||[]).map(b=>{const r=atob(b),v=new Float32Array(784);for(let i=0;i<784;i++)v[i]=r.charCodeAt(i)/255;return v});return cache[c]}
  function net(x){let h=x;L.forEach((l,li)=>{const o=new Float32Array(l.m);for(let j=0;j<l.m;j++)o[j]=l.b[j];for(let i=0;i<l.n;i++){const xi=h[i];if(!xi)continue;const r=i*l.m;for(let j=0;j<l.m;j++)o[j]+=xi*l.W[r+j]}
    if(li<L.length-1)for(let j=0;j<l.m;j++)if(o[j]<0)o[j]=0;h=o});const mx=Math.max(...h);let s=0;const p=h.map(v=>{const e=Math.exp(v-mx);s+=e;return e});return p.map(v=>v/s)}
  function bbox(pts){let a=1e9,b=1e9,c=-1e9,d=-1e9;pts.forEach(p=>{if(p[0]<a)a=p[0];if(p[1]<b)b=p[1];if(p[0]>c)c=p[0];if(p[1]>d)d=p[1]});return{x0:a,y0:b,x1:c,y1:d,w:c-a,h:d-b}}
  function segment(strokes){
    const ss=strokes.filter(s=>s.pts&&s.pts.length).map(s=>({s,b:bbox(s.pts)})).sort((p,q)=>p.b.x0-q.b.x0),G=[];
    ss.forEach(o=>{const g=G[G.length-1];if(g){const ov=Math.min(g.b.x1,o.b.x1)-Math.max(g.b.x0,o.b.x0),mn=Math.max(4,Math.min(g.b.w,o.b.w));
        const inside=(o.b.x0>=g.b.x0-3&&o.b.x1<=g.b.x1+3)||(g.b.x0>=o.b.x0-3&&g.b.x1<=o.b.x1+3);if(ov>=0.3*mn||inside){g.st.push(o.s);g.b={x0:Math.min(g.b.x0,o.b.x0),y0:Math.min(g.b.y0,o.b.y0),x1:Math.max(g.b.x1,o.b.x1),y1:Math.max(g.b.y1,o.b.y1)};g.b.w=g.b.x1-g.b.x0;g.b.h=g.b.y1-g.b.y0;return}}
      G.push({st:[o.s],b:{...o.b}})});return G}
  function raster(g){const c=document.createElement("canvas");c.width=c.height=28;const x=c.getContext("2d");x.fillStyle="#000";x.fillRect(0,0,28,28);
    const b=g.b,sz=Math.max(b.w,b.h,1),sc=20/sz,ox=14-(b.x0+b.w/2)*sc,oy=14-(b.y0+b.h/2)*sc;
    x.strokeStyle="#fff";x.lineCap="round";x.lineJoin="round";x.lineWidth=2.3;
    g.st.forEach(s=>{x.beginPath();s.pts.forEach((p,i)=>{const X=p[0]*sc+ox,Y=p[1]*sc+oy;i?x.lineTo(X,Y):x.moveTo(X,Y)});if(s.pts.length===1)x.lineTo(s.pts[0][0]*sc+ox+.1,s.pts[0][1]*sc+oy);x.stroke()});
    const d=x.getImageData(0,0,28,28).data,a=new Float32Array(784);let m=0,cx=0,cy=0;for(let i=0;i<784;i++){a[i]=d[i*4]/255;m+=a[i];cx+=a[i]*(i%28);cy+=a[i]*Math.floor(i/28)}
    if(!m)return a;cx/=m;cy/=m;const dx=14-cx,dy=14-cy,o=new Float32Array(784);
    for(let y=0;y<28;y++)for(let xx=0;xx<28;xx++){const sx=xx-dx,sy=y-dy,x0=Math.floor(sx),y0=Math.floor(sy),fx=sx-x0,fy=sy-y0;let v=0;
      for(const[ix,iy,w]of[[x0,y0,(1-fx)*(1-fy)],[x0+1,y0,fx*(1-fy)],[x0,y0+1,(1-fx)*fy],[x0+1,y0+1,fx*fy]])if(ix>=0&&ix<28&&iy>=0&&iy<28)v+=w*a[iy*28+ix];o[y*28+xx]=v}
    return o}
  function cos(a,b){let s=0,na=0,nb=0;for(let i=0;i<784;i++){s+=a[i]*b[i];na+=a[i]*a[i];nb+=b[i]*b[i]}return s/Math.sqrt(na*nb+1e-9)}
  function classify(v,allowR){const p=net(v);const sc=p.slice();
    for(const c of LAB){const vs=vecs(c);if(!vs.length)continue;let best=0;vs.forEach(u=>{const s=cos(v,u);if(s>best)best=s});if(best>0.8)sc[LAB.indexOf(c)]+=(best-0.8)/0.2*0.9}
    if(!allowR)sc[10]=-1;let k=0;sc.forEach((v,i)=>{if(v>sc[k])k=i});return{c:LAB[k],p:Math.min(1,sc[k])}}
  let last=null;
  function read(strokes,cur){
    const G=segment(strokes);if(!G.length){last=null;return{answer:"",clear:false}}
    const H=Math.max(...G.map(g=>g.b.h)),top=Math.min(...G.map(g=>g.b.y0));let out="",clear=true;const glyphs=[];
    G.forEach((g,i)=>{const b=g.b,diag=Math.hypot(b.w,b.h),cy=(b.y0+b.y1)/2-top;
      if(diag<0.22*H&&cy>0.45*H&&cur.dec){out+=".";return}
      if(diag<0.12*H)return; /* stray speck */
      if(g.st.length===1&&b.h<0.35*H&&b.w>1.3*b.h&&i===0&&cur.kind!=="div"){out+="-";return}
      const v=raster(g),r=classify(v,cur.kind==="div"&&/\d/.test(out));if(r.p<0.6)clear=false;
      if(r.c==="R")out+=" R ";else out+=r.c;glyphs.push(v)});
    last={glyphs};return{answer:out.replace(/\s+/g," ").trim(),clear}}
  function learn(label){if(!last)return;const chars=String(label).replace(/[\s.\-]/g,"").split("");if(chars.length!==last.glyphs.length)return;
    chars.forEach((c,i)=>{if(!LAB.includes(c))return;const v=last.glyphs[i];let s="";for(let k=0;k<784;k++)s+=String.fromCharCode(Math.round(v[k]*255));
      (mine[c]=mine[c]||[]).push(btoa(s));if(mine[c].length>CAP)mine[c].shift();delete cache[c]});
    try{localStorage.setItem(KEY,JSON.stringify(mine))}catch(e){}last=null}
  return{read,learn,count:()=>Object.values(mine).reduce((s,a)=>s+a.length,0)}
})();
