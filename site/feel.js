// Shared by the pieces: a canvas that fits its column, one clock, and the list of things to take away.
const Feel=(()=>{
const C={paper:'#F7F5F0',ink:'#161513',soft:'#4D4843',muted:'#6B655B',line:'#D5CFC2',stone:'#CFC8BA',out:'#C8321A',water:'#2A6F97',pale:'#A9C6D6',bam:'#66752B',leaf:'#C3C98F',ochre:'#B77800',flesh:'#DDB1A2',deep:'#B4624C',
 pot:'#1B5BD8',con:'#B77800',enc:'#D63A1F',cons:'#924D35'};
const all=[],still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const V=440; // every picture is drawn 440 units wide
function picture(cv,high,draw){
  const x=cv.getContext('2d');let k=1;
  const p={W:V,H:high,fs:px=>px/k,paint(){x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,cv.width,cv.height);const d=cv.width/p.W;x.setTransform(d,0,0,d,0,0);x.lineJoin=x.lineCap='round';draw(x,p)}};
  const fit=()=>{const w=cv.clientWidth||V,r=Math.min(3,devicePixelRatio||1);if(cv.dataset.px){p.W=w;p.H=+cv.dataset.px}k=w/p.W;cv.style.height=p.H*k+'px';cv.width=Math.round(w*r);cv.height=Math.round(p.H*k*r);p.paint()};
  p.fit=fit;return p;
}
function piece(root,{step,pics}){
  const me={root,run:!still,seen:false,step,tick(d){for(let n=Math.ceil(d/.02),q=d/n;n--;)step(q)},paint(){pics.forEach(p=>p.paint())}};
  const b=document.createElement('button');b.textContent=me.run?'Pause':'Play';b.className='pause';
  const set=v=>{me.run=v;b.textContent=v?'Pause':'Play'};
  b.addEventListener('click',()=>set(!me.run));root.querySelector('.tools').append(b);
  me.wake=()=>{if(!me.run)set(true);me.paint()};
  const ro=new ResizeObserver(()=>pics.forEach(p=>p.fit()));ro.observe(root);
  const io=new IntersectionObserver(e=>me.seen=e[e.length-1].isIntersecting);io.observe(root);
  document.fonts?.ready.then(()=>me.paint());
  all.push(me);return me;
}
let was=0;requestAnimationFrame(function loop(now){const d=Math.min(.05,(now-was)/1000);was=now;for(const m of all)if(m.run&&m.seen&&d>0&&!Feel.hold){m.tick(d);m.paint()}requestAnimationFrame(loop)});
// A list of switches. words = [on, off]
function switches(ul,rows,on,words,change){
  ul.innerHTML=rows.map(r=>`<li><button role="switch"><b>${r[0]}</b><i>${r[1]}</i><span></span></button></li>`).join('');
  const bs=[...ul.querySelectorAll('button')];
  const show=()=>bs.forEach((b,i)=>{b.setAttribute('aria-checked',!!on[i]);b.className=on[i]?'':'off';b.lastChild.textContent=words[on[i]?0:1]});
  bs.forEach((b,i)=>b.addEventListener('click',()=>{on[i]=on[i]?0:1;show();change(i)}));show();return{show,bs};
}
const say=(el,t)=>{if(el.textContent!==t)el.textContent=t};
const mix=(a,b,t)=>a+(b-a)*t,cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),ease=t=>{t=cl(t);return t*t*(3-2*t)};
const rnd=i=>{const v=Math.sin(i*127.1+11.7)*43758.5453;return v-Math.floor(v)};
const dot=(x,X,Y,r,f,s,w=1.6)=>{x.beginPath();x.arc(X,Y,Math.max(0,r),0,7);if(f){x.fillStyle=f;x.fill()}if(s){x.strokeStyle=s;x.lineWidth=w;x.stroke()}};
const text=(x,p,t,X,Y,o={})=>{x.font=`${o.i?'italic ':''}${p.fs(o.px||16)}px 'Source Serif 4',Georgia,serif`;x.textAlign=o.a||'left';x.textBaseline=o.b||'alphabetic';x.fillStyle=o.c||C.ink;x.fillText(t,X,Y)};
// Hold and cross over time, with the regime each moment is in. hist rows are [time, hold, cross], levels 0 to 1.
const REG=['Encounter','Conservation','Construction','Potentiality'],RC=[C.enc,C.cons,C.con,C.pot]; // index = hold + 2*cross
const regime=(h,c)=>(h>.5?1:0)+(c>.5?2:0);
function traces(cv,hist,span){return picture(cv,190,(x,p)=>{
  const T=hist.length?hist[hist.length-1][0]:0,X=t=>p.W-10-(T-t)/span*(p.W-10),Y=v=>146-v*130;
  x.setLineDash([2,5]);x.strokeStyle=C.muted;x.lineWidth=1;x.beginPath();x.moveTo(0,Y(.5));x.lineTo(p.W,Y(.5));x.stroke();x.setLineDash([]);
  for(const[k,col]of[[1,C.bam],[2,C.water]]){x.beginPath();hist.forEach((h,i)=>x[i?'lineTo':'moveTo'](X(h[0]),Y(h[k])));x.strokeStyle=col;x.lineWidth=2.2;x.stroke();const l=hist[hist.length-1];if(l)dot(x,p.W-10,Y(l[k]),4,col)}
  for(let i=0;i<hist.length;){const g=regime(hist[i][1],hist[i][2]);let j=i;while(j<hist.length&&regime(hist[j][1],hist[j][2])===g)j++;const a=Math.max(0,X(hist[i][0])),b=X(hist[Math.min(j,hist.length-1)][0]);x.fillStyle=RC[g];x.fillRect(a,160,Math.max(1,b-a-1),4);if(b-a>REG[g].length*7.4+12)text(x,p,REG[g],a,183,{px:15,c:C.soft});i=j}
})}
return{REG,regime,traces,C,all,still,picture,piece,switches,say,mix,cl,ease,rnd,dot,text,hold:false};
})();
