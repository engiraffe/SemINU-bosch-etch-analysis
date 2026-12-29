// 진행 제어: 장면 전환, 단계, 이어지는 도형, 웨이퍼 점 88개, 키보드
"use strict";
const $=i=>document.getElementById(i),stage=$("stage"),scenes=$("scenes"),flyL=$("fly"),nav=$("nav"),now=()=>performance.now();
scenes.innerHTML=S.map(s=>`<section class="${s.part===PT||s.part===PA?'dt':''}${s.tone?' t-'+s.tone:''}">${s.html}</section>`).join("");S.forEach((s,n)=>{s.el=scenes.children[n];s.el.querySelector(".no").textContent=n+1});
// A파트 시네마틱. 중간평가본처럼 함께 묶었을 때만 있다
const A=typeof CINEMA==="undefined"?null:CINEMA;let inA=false;
let i=0,st=0,wait=0,auto=0,born=[],scale=1,t0=now();
const q=k=>k>st?-1:(now()-(born[k]??-Infinity))/1000;
function fit2(cv){const w=Math.round(stage.clientWidth*(devicePixelRatio||1)),h=Math.round(w*9/16);if(cv.width!==w){cv.width=w;cv.height=h}const g=cv.getContext("2d");g.setTransform(w/1280,0,0,w/1280,0,0);return g}

/* 숫자 올라가기. 멈추거나 건너뛰면 최종값으로 끝난다 */
const runs=new Map(),fin=e=>{e.textContent=e.dataset.pre+Math.abs(+e.dataset.n).toFixed(e.dataset.f)+e.dataset.suf};
function countUp(box){const d=(parseFloat(getComputedStyle(box).getPropertyValue("--d"))||0)*1000;box.querySelectorAll("[data-n]").forEach(e=>runs.set(e,now()+d))}
function stopCount(el){for(const e of [...runs.keys()])if(!el||el.contains(e)){runs.delete(e);fin(e)}}
function tickCount(t){for(const [e,s] of runs){const u=(t-s)/900;if(u>=1){runs.delete(e);fin(e)}else e.textContent=e.dataset.pre+(Math.abs(+e.dataset.n)*eo(u)).toFixed(e.dataset.f)+e.dataset.suf}}

/* 이어지는 도형: 앞 장면의 자리에서 다음 장면의 자리로 옮겨 가고 사라진다. r=[x,y,너비,높이,둥글기], bg·col=[처음 색, 끝 색] */
function fly(c,a,b,{dur=.8,d=0,html="",fs,bg,col}={}){const e=document.createElement("div"),k=(r,o,f)=>({left:P(r[0]),top:P(r[1]),width:P(r[2]),height:P(r[3]),borderRadius:P(r[4]||0),opacity:o,...(f?{fontSize:P(f)}:{})}),sh=n=>({...(bg?{backgroundColor:bg[n]}:{}),...(col?{color:col[n]}:{})});e.className="f "+c;e.innerHTML=html;flyL.append(e);
 e.animate([{...k(a,1,fs&&fs[0]),...sh(0),easing:"cubic-bezier(.6,0,.15,1)"},{...k(b,1,fs&&fs[1]),...sh(1),offset:.8},{...k(b,0,fs&&fs[1]),...sh(1)}],{duration:dur*1250,delay:d*1000,fill:"both"}).onfinish=()=>e.remove()}
const circ=(x,y,r)=>[x-r,y-r,2*r,2*r,r];
const KEY="#1428a0",CARD="#eef0f5";
const LINK={ // "앞>뒤": 두 장면을 잇는 움직임. 5>6은 파란 상자가 먼저 보여 뺐다. 10>11, 11>12는 웨이퍼 점 88개가 직접 옮겨 간다
 "2>3":()=>fly("bl",[870,484,346,112,16],[111,214,447,340,20],{dur:.85,bg:[KEY,CARD]}),
 "3>4":()=>fly("bl",[696,214,500,340,20],[444,476,252,120,4],{dur:.85,bg:[CARD,CARD]}),
 "4>5":()=>[0,1,2].forEach(n=>fly("cy",[558,266,26,334],[580+n*250,250,30,270],{d:n*.08,dur:.85,bg:["#000","#000"]})),
 "6>7":()=>{ // "반도체공정기술 엔지니어"가 제목 자리로 간다
  const g=document.createElement("canvas").getContext("2d");g.font="700 40px Pretendard";const a=g.measureText("반도체").width,w=g.measureText(ORB6).width,x=640-w/2,t=s=>`<span style="white-space:nowrap">${s}</span>`,col=["#fff","#000"];
  fly("tx",[x,494,a,40],[x-24,494,a,40],{html:t("반도체"),fs:[40,40],dur:.3,d:.2,col:["#fff","#fff"]});fly("tx",[x+a,494,w-a,40],[64,135,w-a,46],{html:t("공정기술 엔지니어"),fs:[40,46],dur:.9,d:.25,col});S[i].el.querySelector("h1").style.setProperty("--td","1s");born[0]=now()+750},
 "7>8":()=>[1,3,4].forEach((r,n)=>fly("bl",[64,264+r*70,643,64],[50,270+n*100,754,89,16],{d:n*.08,dur:.75,bg:[KEY,n?"#000":KEY]})),
 "8>9":()=>[0,1,2].forEach(n=>fly("bl",[553,290+n*100,170,50,12],[64+n*403,212,346,282,20],{d:n*.09,dur:.75,bg:[CARD,CARD]})),
 "9>10":()=>[[64,240,452,310,20],[566,222,310,132,20],[906,222,310,132,20]].forEach((r,n)=>fly("bl",[64+n*403,540,346,78,16],r,{d:n*.08,dur:.8,bg:[KEY,n?CARD:"#000"]})),
 "12>13":()=>fly("bl",[870,222,346,112,20],[64,222,346,128,20],{dur:.85,bg:[CARD,CARD]}),
 "13>14":()=>[[901,90],[998,90],[1095,120]].forEach(([x,w],n)=>fly("cy",[x,89,w,28,14],[X9[n],212,190,32,4],{d:n*.1,dur:.85})),
 "14>15":()=>["K","S","A"].forEach((k,r)=>fly("tx",[64,319+r*106,40,50],[88+r*403,226,70,84],{html:k,fs:[50,84],d:r*.09,dur:.9})),
 "15>16":()=>fly("bl",[64,531,1152,114,20],[64,528,900,44,20],{dur:.9,bg:[KEY,KEY]})};

/* 웨이퍼 88장을 뜻하는 점. 장면 6에서 7로 그대로 이어진다 */
const DOT=DATA.w.map(([lot,n,y,r,adj,res,on,sec],k)=>({lot,n,y,r,adj,res,on,sec,jx:((lot*7)%10-4.5)*2.6,x:0,yy:0,a:0,s:3,f:null}));{let a=0,b=0;DOT.forEach(d=>d.k=d.r?b++:a++)}
const dcv=$("dots");let dT=-1,dDirty=true;
function setDots(fn,{jump,dur=1,stg=.4}={}){dT=now();dDirty=true;DOT.forEach((d,k)=>{const t=fn(d,k);d.f={x:d.x,y:d.yy,a:d.a,s:d.s};d.t=t;d.d=jump?-1e9:((k*37)%88)/88*stg*1000;d.u=dur*1000;if(jump){d.x=t.x;d.yy=t.y;d.a=t.a;d.s=t.s}})}
const hideDots=jump=>setDots(d=>({x:d.x,y:d.yy,a:0,s:d.s}),{jump,dur:.4,stg:.1});
function drawDots(t){if(!dDirty)return;const g=fit2(dcv);g.clearRect(0,0,1280,720);let live=false;for(const p of [0,1])for(const d of DOT){if(d.r!==p)continue;if(d.t){const u=(t-dT-d.d)/d.u,e=ez(u);if(u<1)live=true;d.x=mix(d.f.x,d.t.x,e);d.yy=mix(d.f.y,d.t.y,e);d.a=mix(d.f.a,d.t.a,d.t.a?clamp(u*2):clamp(u*2.5-1.5));d.s=mix(d.f.s,d.t.s,e)}if(d.a<.01)continue;g.globalAlpha=d.a;g.fillStyle=d.r?hue(t):KEY;g.beginPath();g.arc(d.x,d.yy,d.s,0,7);g.fill()}g.globalAlpha=1;dDirty=live}

/* 단계 그리기. jump면 움직임 없이 그 단계의 마지막 화면을 만든다 */
function draw(jump){const s=S[i],el=s.el;if(jump){el.classList.add("now");el.querySelectorAll("[data-s]").forEach(e=>e.classList.remove("v","x"));el.offsetWidth;flyL.replaceChildren();stopCount();for(let k=0;k<=st;k++)born[k]=-Infinity;born.length=st+1}else el.classList.remove("now");
 el.querySelectorAll("[data-s]").forEach(e=>{const v=+e.dataset.s<=st&&!wait,x=v&&e.dataset.o!=null&&+e.dataset.o<=st;if(v&&!x&&!e.classList.contains("v")&&!jump&&e.querySelector("[data-n]"))countUp(e);e.classList.toggle("v",v);e.classList.toggle("x",x)});
 el.querySelectorAll("[data-r]").forEach(e=>e.classList.toggle("cur",+e.dataset.r===st&&!jump));s.step?s.step(st,el,jump):hideDots(jump);
 if(jump){el.offsetWidth;requestAnimationFrame(()=>el.classList.remove("now"))}
 S.forEach((e,n)=>e.el.classList.toggle("on",n===i&&!wait&&!inA));$("part").textContent=s.part;stage.dataset.tone=s.tone||"";const all=S.reduce((a,e)=>a+e.steps,0),done=S.slice(0,i).reduce((a,e)=>a+e.steps,0)+st+1;$("pg").style.width=done/all*100+"%";
 mark()}
function mark(){[...nav.querySelectorAll(".g")].forEach((b,n)=>b.classList.toggle("on",n===i&&!inA));A&&$("ga").classList.toggle("on",inA);info()}
const total=S.reduce((a,s)=>a+s.sec,A?A.TOTAL:0);
function info(){$("info").textContent=(inA?`A. 시네마틱  ${clock(A.t)} / ${clock(A.TOTAL)}`:`${i+1}. ${S[i].name}  ${st+1}/${S[i].steps}`)+(auto&&auto.talk?`  전체 ${clock((now()-t0)/1000)} / ${clock(total)}`:"")}
const clock=s=>`${s/60|0}:${String(s%60|0).padStart(2,"0")}`;
function clear(s){s.el.classList.add("now");s.el.querySelectorAll("[data-s]").forEach(e=>e.classList.remove("v","x"));s.el.offsetWidth;s.el.classList.remove("now")}
function settle(cut){if(!wait)return false;clearTimeout(wait);wait=0;if(cut)flyL.replaceChildren();born=[now()];S[i].m&&S[i].m.next();draw();return true}
/* 시네마틱: 시간에 맞춰 스스로 흐른다. 다음·이전은 그 안의 9개 장면을 오간다 */
function toA(v=0,run){if(wait){clearTimeout(wait);wait=0}flyL.replaceChildren();stopCount();S[i].m&&S[i].m.pause();inA=true;i=st=0;hideDots(true);S.forEach(s=>s.el.classList.remove("on"));document.body.classList.add("cine");A.seek(v);if(!run!==!A.running)A.toggle();mark();return true}
function leaveA(){inA=false;if(A.running)A.toggle();document.body.classList.remove("cine")}
const endA=()=>A.t>=A.TOTAL-.01;
function nextA(){if(endA())return go(0,{link:true});if(A.t>.01){const n=A.starts.findIndex(x=>x>A.t+1e-6);A.seek(n<0?A.TOTAL:A.starts[n])}if(endA()===A.running)A.toggle();return true}
function prevA(){if(A.t<.01)return false;const h=A.starts.findLastIndex(x=>x<=A.t+1e-6);A.seek(A.starts[A.t-A.starts[h]>1?h:Math.max(0,h-1)]);if((A.t>0)!==A.running)A.toggle();return true}
const holdA=()=>endA()?next():A.toggle();
// 끝나기 직전에 직무소개의 문서 그림을 미리 풀어 두어 넘어갈 때 멈칫하지 않게 한다
let ready1=0;const warm1=()=>{if(!ready1&&A.t>112){ready1=1;S[0].el.querySelectorAll("img").forEach(m=>m.decode().catch(()=>{}))}};
if(A){A.onrender=()=>{if(inA){info();warm1()}};A.onend=()=>auto&&next()}
function go(n,{back,link}={}){if(n<0||n>=S.length)return false;const fromA=inA;if(inA)leaveA();if(wait){clearTimeout(wait);wait=0}flyL.replaceChildren();stopCount();S[i].m&&S[i].m.pause();
 const prev=i;i=n;const s=S[n];st=back?s.steps-1:0;born=[now()];if(back){s.m&&s.m.go(s.m.steps.at(-1),{jump:true});draw(true);return true}
 clear(s);s.m&&s.m.reset();
 if(n===6)s.el.querySelector("h1").style.removeProperty("--td");if(link){const f=LINK[`${fromA?"A":prev+1}>${n+1}`];f&&f()}s.m&&s.m.next();draw();return true}
function next(){if(inA)return nextA();if(settle(true))return true;const m=S[i].m;if(m&&m.playing){m.next();draw(true);return true}if(st<S[i].steps-1){st++;born[st]=now();m&&m.next();draw();return true}return go(i+1,{link:true})}
function prev(){if(inA)return prevA();if(wait)return go(3,{back:true});if(A&&!i&&!st)return toA(A.TOTAL);const m=S[i].m;if(st>0){st--;m&&m.go(st,{jump:true});draw(true);return true}return go(i-1,{back:true})}
function jumpTo(n,k){if(inA)leaveA();if(wait){clearTimeout(wait);wait=0}S[i].m&&S[i].m.pause();i=n;st=clamp(k,0,S[n].steps-1);S[n].m&&S[n].m.go(st,{jump:true});draw(true)}

/* 자동 재생: 빠르게 보기, 또는 대본 시간에 맞춘 연습 */
function play(on,talk){clearInterval(auto&&auto.id);auto=0;$("au").textContent="자동 재생";$("tk").textContent="발표 시간 연습";if(on){if(talk){A?toA(0,true):go(0);t0=now()}else if(inA&&!A.running)holdA();let at=now();auto={talk};(talk?$("tk"):$("au")).textContent="멈춤";
 auto.id=setInterval(()=>{info();if(inA){at=now();return}const s=S[i];if(wait||!talk&&s.m&&s.m.playing){if(!talk)at=now();return}const need=talk?s.sec/s.steps:s.m?1.6:(s.wait&&s.wait[st])||2.4;if((now()-at)/1000<need)return;at=talk?at+need*1000:now();if(talk&&s.m&&s.m.playing)next();if(i===S.length-1&&st===s.steps-1||!next())play(0)},50)}info()}
nav.innerHTML='<button id="pv">이전</button>'+(A?'<button id="ga" title="시네마틱">A</button>':'')+S.map((s,n)=>`<button class="g" title="${s.name}">${n+1}</button>`).join("")+'<button id="nx">다음</button><button id="au">자동 재생</button><button id="tk">발표 시간 연습</button><button id="fu">전체 화면</button><span id="info"></span>';
const full=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen().catch(()=>{});
$("pv").onclick=()=>{play(0);prev()};$("nx").onclick=()=>{play(0);next()};if(A)$("ga").onclick=()=>{play(0);toA()};$("au").onclick=()=>{const on=!(auto&&!auto.talk);play(on);if(!on&&inA&&A.running)A.toggle()};$("tk").onclick=()=>{const on=!(auto&&auto.talk);play(on,true);if(!on&&inA&&A.running)A.toggle()};$("fu").onclick=full;nav.querySelectorAll(".g").forEach((b,n)=>b.onclick=()=>{play(0);go(n)});nav.addEventListener("click",()=>document.activeElement.blur());
stage.onclick=e=>{if(inA){if(e.composedPath()[0].tagName==="CANVAS"){play(0);holdA()}return}play(0);next()};stage.oncontextmenu=e=>{e.preventDefault();play(0);prev()};
addEventListener("keydown",e=>{if(e.ctrlKey||e.altKey||e.metaKey)return;const k=e.key;if(inA&&(A.busy||["KeyD","KeyR","KeyM","Escape"].includes(e.code)||e.shiftKey&&/^Arrow(Left|Right)$/.test(k))){A.key(e);return}if(inA&&k===" "){e.preventDefault();if(!e.repeat){play(0);holdA()}return}
 if([" ","ArrowRight","ArrowDown","PageDown","Enter"].includes(k)){e.preventDefault();if(!e.repeat){play(0);next()}}else if(["ArrowLeft","ArrowUp","PageUp","Backspace"].includes(k)){e.preventDefault();if(!e.repeat){play(0);prev()}}else if(k==="Home"){play(0);A?toA():go(0)}else if(k==="End"){play(0);jumpTo(S.length-1,9)}else if(k==="f"||k==="F")full()});
let idle;addEventListener("mousemove",()=>{document.body.classList.remove("idle");clearTimeout(idle);idle=setTimeout(()=>document.fullscreenElement&&document.body.classList.add("idle"),1800)});
// F11로 키운 창에서도 아래 단추 줄을 숨긴다
function fit(){const fs=!!document.fullscreenElement||!navigator.webdriver&&innerHeight>=screen.height-1&&innerWidth>=screen.width-1&&innerWidth>innerHeight*1.4,bar=fs?0:52;document.body.classList.toggle("fs",fs);const w=Math.min(innerWidth,(innerHeight-bar)*16/9);document.documentElement.style.fontSize=w/128+"px";stage.style.top=(innerHeight-bar-w*9/16)/2+"px";dDirty=true}
addEventListener("resize",fit);document.addEventListener("fullscreenchange",fit);fit();
(function loop(){const t=now();tickCount(t);drawDots(t);const s=S[i];s.hook&&!wait&&!inA&&s.hook(q,t/1000);requestAnimationFrame(loop)})();
// 주소 끝에 #7 을 붙이면 7번, #7.3 을 붙이면 7번의 세 번째 단계의 마지막 화면에서 시작한다
// #A 는 시네마틱 처음, #A.5 는 시네마틱의 다섯 번째 장면부터
const hs=location.hash.slice(1).split(".").map(Number),hA=/^#a(?:\.(\d))?$/i.exec(location.hash);Promise.race([document.fonts.ready,new Promise(r=>setTimeout(r,6000))]).then(()=>{if(A)A.warm();document.body.classList.add("rdy");if(inA||S[i].el.classList.contains("on"))return;if(A&&(hA||!location.hash))toA(hA&&A.starts[hA[1]-1]||0,!!(hA&&hA[1]>1));else if(hs[0]>=1&&hs[0]<=S.length)hs[1]?jumpTo(hs[0]-1,hs[1]-1):go(hs[0]-1);else go(0)});
