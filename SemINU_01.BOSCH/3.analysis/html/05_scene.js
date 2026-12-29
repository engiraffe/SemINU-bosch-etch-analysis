/* BOSCH 계측 전략 장면: 발표 HTML에 넣는 부품. <bosch-metrology> 태그 하나로 쓴다.
   자동 생성 파일(SemINU_Presentation/BOSCH_SCENE)을 직접 고치지 말고 3.analysis/html/05_scene.js를 고친 뒤 05_metrology_simulator.py를 실행한다.
   모든 화면은 시각(time) 하나로 결정된다. 전역 키보드·스타일을 건드리지 않는다. */
(()=>{"use strict";
if(customElements.get("bosch-metrology"))return;
const D=/*DATA*/null;
/*CORE*/
// ── 이야기에 쓰는 값. 처음 화면에 붙을 때 한 번만 계산해 모든 장면이 공유한다
let M;
function facts(){if(M)return M;
 // 계측 위치는 기존 9점으로 고정한다. 현장에서는 계측 포인트를 옮길 수 없다
 const A=D.layouts["기존 9점"],at=(x,y)=>D.xy.findIndex(p=>p[0]===x&&p[1]===y),w1=D.keys.indexOf("2024-08-07_01"),w2=D.keys.indexOf("2024-08-01_07"),bad=at(-76,-38);
 const w3=D.lot.findIndex((l,i)=>l===3&&D.no[i]===2),bad3=at(95,-19),pick=(i,s)=>s.map(p=>D.Y[i][p]),r=run(A,0,false),y1=D.Y[w1],y2=D.Y[w2];
 return M={A,w1,w2,bad,y1,y2,map1:r.out[w1].map,rec1:r.out[w1].rec,rec2:r.out[w2].rec,
  v:{mean1:mean(y1),nu1:nu(y1),nineNu:nu(pick(w1,A)),direct:mean(r.use.map(i=>Math.abs(mean(pick(i,A))-mean(D.Y[i])))),mapOnly:score(r,"map").mean,model:score(r,"rec").mean,n:W,
   badTrue:y2[bad],badRec:r.out[w2].rec[bad],other:median(D.Y.map(y=>y[bad3]))-D.Y[w3][bad3],wafer1:`Lot ${D.lot[w1]} · ${D.no[w1]}번 웨이퍼`,wafer2:`Lot ${D.lot[w2]} · ${D.no[w2]}번 웨이퍼`,wafer3:`Lot ${D.lot[w3]} · ${D.no[w3]}번 웨이퍼`}}}
// ── 단계: 길이(초), 문구, 숫자. 문구는 copy 속성으로 바꾼다. {이름}과 {이름:자릿수}에는 계산값이 들어간다
const STEPS=[
 {id:"scan",sec:5,wafer:"wafer1",title:"웨이퍼 한 장을 89곳에서 쟀습니다",rows:[["평균 식각 깊이","mean1","mean1",2,"µm"],["비균일도","nu1","nu1",1,"%","hot"]],note:"기둥이 높고 밝을수록 깊게 식각된 지점"},
 {id:"nine",sec:4,wafer:"wafer1",title:"9곳만 재면 외곽을 놓칩니다",rows:[["89점으로 본 비균일도","nu1","nu1",1,"%"],["9점만으로 본 비균일도","nu1","nineNu",1,"%","bad"]],note:"기존 9점은 반경 76 mm까지만 잰다"},
 {id:"map",sec:5,wafer:"wafer1",title:"위치는 그대로 두고, 다른 Lot의 89점 지도를 겹칩니다",rows:[["9점 단순 평균의 깊이 오차","direct","direct",3,"µm"],["지도만 쓴 깊이 오차","direct","mapOnly",3,"µm","hot"]],note:"흐린 점은 아직 이 웨이퍼의 값이 아닌 평균 지도"},
 {id:"rebuild",sec:5,wafer:"wafer1",title:"9점의 측정값으로 나머지 80곳을 맞춥니다",rows:[["지도만 쓴 깊이 오차","mapOnly","mapOnly",3,"µm"],["9점을 더한 깊이 오차","mapOnly","model",3,"µm","hot"]],note:"Lot을 하나씩 빼고 평가한 웨이퍼 {n:0}장의 평균. 추정이 정확해진 것이며 균일도 개선이 아님"},
 {id:"miss",sec:6,wafer:"wafer2",title:"그래도 9점 밖의 국부 이상은 놓칩니다",rows:[["추정한 깊이","badRec","badRec",1,"µm"],["실제 깊이","badRec","badTrue",1,"µm","bad"]],note:"{wafer3}의 한 점도 {other:1} µm 얕았지만 놓쳤다. 새 Lot에서 다시 검증해야 한다"}];
const START=STEPS.map((_,i)=>STEPS.slice(0,i).reduce((s,x)=>s+x.sec,0)),TOTAL=START.at(-1)+STEPS.at(-1).sec;
const clamp=v=>Math.max(0,Math.min(1,v)),ease=v=>v*v*v*(v*(v*6-15)+10),mix=(a,b,t)=>a+(b-a)*t,rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const RAMP=["#4f86ff","#3fb0ff","#62d9ff","#eafcff"].map(rgb),tone=v=>{const t=clamp((v-39)/14)*3,i=Math.min(2,Math.floor(t));return RAMP[i].map((c,k)=>Math.round(mix(c,RAMP[i+1][k],t-i)))};
const f=(v,n)=>v.toFixed(n).replace("-","−"),minus=s=>String(s).replace(/-/g,"−");
const CSS=`:host{display:block;position:relative;width:100%;aspect-ratio:16/9;container-type:size;color:var(--bm-text,#fff);font-family:inherit;line-height:1.35;word-break:keep-all;text-align:left}
:host([hidden]){display:none}*{box-sizing:border-box;margin:0}canvas{position:absolute;left:0;top:0;width:64%;height:100%}:host([view=map]) canvas{width:100%}:host([view=map]) .side{display:none}
.side{position:absolute;left:65%;right:0;top:0;bottom:0}.p{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;gap:3.2cqh;opacity:0;visibility:hidden}
.w{font-size:max(1.5cqw,2.6cqh);color:var(--bm-accent,#62d9ff);font-weight:600}.t{font-size:max(2.5cqw,4.2cqh);font-weight:700;line-height:1.3}
.l{font-size:max(1.5cqw,2.6cqh);color:var(--bm-muted,#a9bce6)}.n{font-size:max(4.6cqw,7.6cqh);font-weight:700;line-height:1.1;font-variant-numeric:tabular-nums}.n small{font-size:.42em;font-weight:500;margin-left:.25em}
.hot{color:var(--bm-accent,#62d9ff)}.bad{color:var(--bm-warn,#ff8f73)}.o{font-size:max(1.3cqw,2.3cqh);color:var(--bm-muted,#a9bce6)}:host([live]) canvas{cursor:pointer}`;
class Scene extends HTMLElement{
 static observedAttributes=["steps","view","live"];
 #t=0;#raf=0;#goal=0;#last=0;#copy={};#ro;#hit=[];#picked;#w;
 constructor(){super();this.speed=1;const r=this.attachShadow({mode:"open"});r.innerHTML=`<style>${CSS}</style><canvas role="img"></canvas><div class="side"></div>`;this.cv=r.querySelector("canvas");this.sd=r.querySelector(".side");
  this.cv.addEventListener("click",e=>{if(!this.live)return;e.stopPropagation();const b=this.cv.getBoundingClientRect(),x=(e.clientX-b.left)/b.width,y=(e.clientY-b.top)/b.height*b.height/b.width;let q=-1,d=.035;for(const[p,hx,hy]of this.#hit){const k=Math.hypot(hx-x,hy-y);if(k<d){d=k;q=p}}if(q>=0){this.#picked.has(q)?this.#picked.delete(q):this.#picked.add(q);this.render()}})}
 connectedCallback(){facts();this.#picked??=new Set(M.A);this.#w??=M.w1;this.#panels();if(this.#t<this.#lo)this.#t=this.#lo;this.#ro=new ResizeObserver(()=>this.render());this.#ro.observe(this);this.render()}
 disconnectedCallback(){this.pause();this.#ro?.disconnect()}
 attributeChangedCallback(k){if(!M||!this.isConnected||!this.pn)return;if(k==="steps"){this.pause();this.#t=this.#lo}if(k==="live"){this.pause();this.#panels()}this.render()}
 // 이 장면에서 쓸 구간. steps="map-miss"처럼 처음과 끝 단계 이름을 적는다
 get range(){const s=this.getAttribute("steps");if(!s)return[0,STEPS.length-1];const[a,b=a]=s.split("-").map(x=>STEPS.findIndex(q=>q.id===x.trim()));if(a<0||b<a)throw new Error(`bosch-metrology: steps="${s}"를 읽을 수 없습니다. 단계: ${STEPS.map(x=>x.id)}`);return[a,b]}
 get #lo(){return START[this.range[0]]}get #hi(){const b=this.range[1];return START[b]+STEPS[b].sec}
 get steps(){const[a,b]=this.range;return STEPS.slice(a,b+1).map(s=>s.id)}
 get duration(){return this.#hi-this.#lo}
 get time(){return this.#t-this.#lo}set time(v){this.pause();this.#set(this.#lo+Math.max(0,Math.min(this.duration,+v||0)))}
 get progress(){return this.time/this.duration}set progress(v){this.time=v*this.duration}
 get playing(){return !!this.#raf}
 get step(){if(this.#t<=this.#lo+1e-6)return-1;const[a,b]=this.range;let i=b;while(i>a&&this.#t<=START[i]+1e-6)i--;return i-a}
 get live(){return this.hasAttribute("live")}set live(v){this.toggleAttribute("live",!!v)}
 get copy(){return this.#copy}set copy(v){this.#copy=v||{};if(M){this.#panels();this.render()}}
 get wafer(){return D.keys[this.#w]}set wafer(k){const i=D.keys.indexOf(k);if(i<0)throw new Error("bosch-metrology: 없는 웨이퍼 "+k);this.#w=i;if(M)this.render()}
 get values(){return{...facts().v}}
 #at(s){const n=typeof s==="string"?this.steps.indexOf(s):s;if(!(n>=0&&n<this.steps.length))throw new Error("bosch-metrology: 없는 단계 "+s);return n+this.range[0]}
 go(s,{jump=false}={}){const i=this.#at(s),end=START[i]+STEPS[i].sec;this.pause();if(jump){this.#set(end);return}this.#set(START[i]);this.#run(end)}
 next(){if(this.playing){const g=this.#goal;this.pause();this.#set(g);return true}const n=this.step;if(n>=0&&this.#t<START[this.#at(n)]+STEPS[this.#at(n)].sec-1e-6){this.#run(START[this.#at(n)]+STEPS[this.#at(n)].sec);return true}if(n+1>=this.steps.length)return false;this.go(n+1);return true}
 prev(){const n=this.step;if(n<0)return false;this.pause();n===0?this.#set(this.#lo):this.go(n-1,{jump:true});return true}
 play(){if(this.#t>=this.#hi)this.#set(this.#lo);this.#run(this.#hi)}
 pause(){cancelAnimationFrame(this.#raf);this.#raf=0}
 reset(){this.time=0}
 #run(goal){this.pause();this.#goal=goal;this.#last=0;const tick=n=>{const d=this.#last?Math.min(.1,(n-this.#last)/1000)*this.speed:0;this.#last=n;const t=Math.min(goal,this.#t+d);this.#raf=t<goal?requestAnimationFrame(tick):0;this.#set(t);if(t>=goal)this.dispatchEvent(new CustomEvent("stepend",{detail:{step:this.step,id:this.steps[this.step]},bubbles:true}))};this.#raf=requestAnimationFrame(tick)}
 #set(t){const a=this.step;this.#t=t;const b=this.step;this.render();if(a!==b)this.dispatchEvent(new CustomEvent("stepchange",{detail:{step:b,id:b<0?null:this.steps[b]},bubbles:true}))}
 #fill(s){return minus(String(s)).replace(/\{(\w+)(?::(\d))?\}/g,(m,k,n)=>k in M.v?(typeof M.v[k]==="number"?f(M.v[k],+(n??2)):M.v[k]):m)}
 #panels(){this.sd.replaceChildren();const div=(c,t,to)=>{const e=document.createElement("div");e.className=c;e.textContent=t;to.append(e);return e};
  const list=this.live?[{title:"직접 골라 보세요",rows:[["고른 계측점",0,0,0,"개"],["복원 지도 오차",0,0,3,"µm","hot"],["평균 깊이 오차",0,0,3,"µm"]],note:"점을 누르면 계측점이 추가되거나 빠진다. 가상 비교이며 현장의 계측 위치는 옮길 수 없다"}]:STEPS;
  this.pn=list.map(s=>{const c=this.#copy[s.id||"live"]||{},e=div("p","",this.sd);const w=div("w",s.wafer?M.v[s.wafer]:"",e);div("t",this.#fill(c.title??s.title),e);
   const nums=s.rows.map((r,i)=>{const b=div("","",e);div("l",this.#fill(c.labels?.[i]??r[0]),b);const n=div("n "+(r[5]||""),"",b),t=document.createTextNode("");n.append(t);const u=document.createElement("small");u.textContent=r[4];n.append(u);return{b,t,r}});div("o",this.#fill(c.note??s.note),e);return{e,w,nums}})}
 // ── 그리기: 같은 시각이면 항상 같은 화면
 render(){if(!M||!this.isConnected)return;const cv=this.cv,cw=cv.clientWidth,ch=cv.clientHeight;if(!cw||!ch)return;
  const box=cv.getBoundingClientRect(),q=Math.min(3,Math.max(1,devicePixelRatio*(box.width/cw||1))),pw=Math.round(cw*q),ph=Math.round(ch*q);if(cv.width!==pw||cv.height!==ph){cv.width=pw;cv.height=ph}
  const g=cv.getContext("2d"),cs=getComputedStyle(this),hot=cs.getPropertyValue("--bm-accent").trim()||"#62d9ff",warn=cs.getPropertyValue("--bm-warn").trim()||"#ff8f73",font=cs.fontFamily;
  const T=this.#t,s=(i,a,b)=>ease(clamp((T-START[i]-a)/(b-a))),live=this.live;
  // 카메라: 위에서 내려다보다가 기울어지며 천천히 돈다
  const tilt=live?.35:mix(mix(.15,1.0,s(0,.6,4.2)),mix(.62,.98,s(2,0,2)),s(1,0,2)),yaw=live?0:mix(-.55,-.12,s(0,0,4.6))+mix(0,.12,s(1,0,2))+mix(0,.3,s(2,0,5))-mix(0,.62,s(4,0,2.4));
  const S=Math.min(cw/232,ch/206)*(live?.76:mix(.8,1,clamp((tilt-.15)/.6))),cy=Math.cos(yaw),sy=Math.sin(yaw),ct=Math.cos(tilt),st=Math.sin(tilt),K=4;
  const P=(x,y,z)=>{const X=x*cy-y*sy,Y=x*sy+y*cy,k=620/(620+Y*st-z*ct);return[cw/2+X*k*S,ch*(.5+.07*st)-(Y*ct+z*st)*k*S,k,Y]};
  g.setTransform(q,0,0,q,0,0);g.clearRect(0,0,cw,ch);g.lineCap="round";
  const ring=(r,z)=>{g.beginPath();for(let i=0;i<=90;i++){const a=i/90*Math.PI*2,[x,y]=P(r*Math.cos(a),r*Math.sin(a),z);i?g.lineTo(x,y):g.moveTo(x,y)}g.closePath()};
  ring(100,-5);g.fillStyle="#0a1c4a";g.fill();ring(100,0);const [gx,gy]=P(0,0,0),gr=g.createRadialGradient(gx,gy,0,gx,gy,105*S);gr.addColorStop(0,"#15357c");gr.addColorStop(1,"#0a1d4c");g.fillStyle=gr;g.fill();g.strokeStyle="#5f8fe0";g.lineWidth=1.4*S;g.stroke();
  g.lineWidth=.35*S;g.strokeStyle="#7fa9f040";for(let v=-76;v<=76;v+=38){const h=Math.sqrt(1e4-v*v);for(const[a,b]of[[[v,-h,0],[v,h,0]],[[-h,v,0],[h,v,0]]]){const p=P(...a),r=P(...b);g.beginPath();g.moveTo(p[0],p[1]);g.lineTo(r[0],r[1]);g.stroke()}}
  const guide=(r,a,c,l)=>{if(a<=0)return;g.globalAlpha=a;ring(r,.3);g.setLineDash([4*S,3*S]);g.lineWidth=.8*S;g.strokeStyle=c;g.stroke();g.setLineDash([]);const p=P(r*Math.cos(-.95),r*Math.sin(-.95),0);g.font=`600 ${5.4*S}px ${font}`;g.fillStyle=c;g.textAlign="left";g.fillText(l,p[0]+3*S,p[1]+7*S);g.globalAlpha=1};
  // 기둥 목록을 만든다: v 깊이, h 솟은 정도, a 진하기, r 계측 표시
  const L=[];this.#hit=[];let out;
  if(live){const idx=[...this.#picked].sort((a,b)=>a-b);out=run(idx,0,false).out[this.#w];D.xy.forEach(([x,y],p)=>L.push({p,x,y,v:out.rec[p],h:1,a:.9,r:this.#picked.has(p)?1:0,bad:out.off.some(o=>o.p===p)?1:0}))}
  else{const dim=s(1,.1,1.3),sw=s(4,.2,1.8),fall=s(4,2.4,3.8),{A}=M;
   guide(76,s(1,.8,1.6)*(1-s(2,0,.8)),"#a9bce6","76 mm");
   D.xy.forEach(([x,y],p)=>{const R=Math.hypot(x,y),up=s(0,.5+R/95*2,1.5+R/95*2);
    // 9점은 끝까지 제자리에서 이 웨이퍼의 측정값을 보여준다
    if(A.includes(p)){L.push({p,x,y,v:mix(M.y1[p],M.y2[p],sw),h:up,a:up,r:s(1,.4+R/95,1.1+R/95)});return}
    // 나머지 80곳: 납작해졌다가, 평균 지도가 위에서 흐리게 내려앉고, 가까운 측정점부터 추정값으로 진해진다
    const near=Math.min(...A.map(b=>Math.hypot(x-D.xy[b][0],y-D.xy[b][1]))),m=s(2,.4+R/95*1.3,1.9+R/95*1.3),re=s(3,.4+near/60*2.2,1.5+near/60*2.2);
    if(m<1)L.push({p,x,y,v:M.y1[p],h:up*(1-dim),a:up*mix(1,.3,dim)*(1-m),r:0});
    if(m<=0)return;let a=clamp(m*4)*mix(mix(.9,.4,m),1,re);
    if(p===M.bad){a*=1-.65*fall;if(fall>0)L.push({x,y,v:mix(M.rec2[p],M.y2[p],fall),h:1,a:clamp(fall*4),r:0,bad:1,tag:clamp(fall*2-1)})}
    L.push({p,x,y,v:mix(mix(M.map1[p],M.rec1[p],re),M.rec2[p],sw),h:1,a,r:0,lift:(1-m)*75})})}
  L.sort((a,b)=>P(b.x,b.y,0)[3]-P(a.x,a.y,0)[3]);
  for(const o of L){if(o.a<=.003)continue;const z=(o.v-39)*K*o.h+(o.lift||0),b=P(o.x,o.y,0),t=P(o.x,o.y,z),k=t[2]*S,c=o.bad?warn:`rgb(${tone(o.v)})`;if(o.p!==undefined)this.#hit.push([o.p,t[0]/cw,t[1]/cw]);g.globalAlpha=o.a;
   if(Math.hypot(t[0]-b[0],t[1]-b[1])>.5){g.globalAlpha=o.a*clamp(1-(o.lift||0)/25);const l=g.createLinearGradient(b[0],b[1],t[0],t[1]);l.addColorStop(0,o.bad?warn:"#2447b533");l.addColorStop(1,c);g.strokeStyle=l;g.lineWidth=5*k;g.beginPath();g.moveTo(b[0],b[1]);g.lineTo(t[0],t[1]);g.stroke()}
   g.globalAlpha=o.a;g.fillStyle=c;g.beginPath();g.arc(t[0],t[1],3.5*k,0,7);g.fill();
   if(o.r>0){g.globalAlpha=o.a*o.r;const u=P(o.x,o.y,z+mix(70,26,o.r));if(!live&&st>.3){const l=g.createLinearGradient(t[0],t[1],u[0],u[1]);l.addColorStop(0,"#ffffffcc");l.addColorStop(1,"#ffffff00");g.strokeStyle=l;g.lineWidth=.9*k;g.beginPath();g.moveTo(t[0],t[1]);g.lineTo(u[0],u[1]);g.stroke()}g.strokeStyle="#fff";g.lineWidth=1.3*k;g.beginPath();g.arc(t[0],t[1],mix(11,5.4,o.r)*k,0,7);g.stroke()}
   if(o.tag>0){g.globalAlpha=o.tag;g.font=`700 ${6.6*S}px ${font}`;g.fillStyle=warn;g.textAlign="left";g.lineWidth=2.4*S;g.strokeStyle="#061028";const m=`${f(o.v,1)} µm`;g.strokeText(m,t[0]+7*S,t[1]+3*S);g.fillText(m,t[0]+7*S,t[1]+3*S)}
   g.globalAlpha=1}
  // 숫자판
  if(live){const y=D.Y[this.#w],p=this.pn[0],v=[this.#picked.size,rmse(out.rec,y),Math.abs(mean(out.rec)-mean(y))];p.e.style.cssText="opacity:1;visibility:visible";p.w.textContent=`Lot ${D.lot[this.#w]} · ${D.no[this.#w]}번 웨이퍼`;p.nums.forEach((n,i)=>n.t.data=f(v[i],n.r[3]))}
  else this.pn.forEach((p,i)=>{const a=s(i,.1,.7)*(i+1<STEPS.length?1-s(i+1,0,.35):1);p.e.style.opacity=a;p.e.style.visibility=a>0?"visible":"hidden";p.nums.forEach((n,k)=>{const at=k?1.6:.6,u=s(i,at,at+.5);n.b.style.opacity=u;n.b.style.transform=`translateY(${(1-u)*12}px)`;n.t.data=f(mix(M.v[n.r[1]],M.v[n.r[2]],s(i,at+.4,at+2.2)),n.r[3])})});
  cv.setAttribute("aria-label",live?"계측점을 고르는 웨이퍼 지도":this.step<0?"웨이퍼 지도":this.#fill(STEPS[this.step+this.range[0]].title))}
 // 이 부품의 계산이 Python 결과와 같은지 확인한다. 반환값은 최대 차이
 verify(){let w=0,n=0;for(const c of D.check){const r=run(c.idx,c.noise,c.hand);for(const k of["rec","shift"]){const s=score(r,k);[s.rmse,s.mean,s.nu,s.med].forEach((v,i)=>{w=Math.max(w,Math.abs(v-c[k][i]));n++})}}return{compared:n,maxDiff:w,ok:w<1e-6}}
}
customElements.define("bosch-metrology",Scene);
})();
