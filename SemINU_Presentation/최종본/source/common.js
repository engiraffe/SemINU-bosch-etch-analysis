/* 모든 장면이 함께 쓰는 도구 함수. DATA 자리에는 build.py가 data.json을 넣는다 */
// 중간평가본 V5의 16개 장면. 좌표는 1280×720 기준 픽셀이다. steps는 → 를 누르는 횟수, sec는 대본 시간(초)이다.
// tone: 없으면 흰 바탕, "blue"는 삼성 블루 바탕, "black"은 검정 바탕. 색은 style.css 맨 위의 변수(--key, --ink 등)를 쓴다.
"use strict";
const P=v=>v/10+"rem",box=(x,y,w,h)=>`left:${P(x)};top:${P(y)};${w?`width:${P(w)};`:""}${h?`height:${P(h)};`:""}`;
const E=(s,css,html="",o={})=>`<div class="${o.c||""}" data-s="${s}"${o.o!=null?` data-o="${o.o}"`:""}${o.g!=null?` data-g="${o.g}"`:""} style="${css}--d:${o.d||0}s">${html}</div>`;
// 글자가 하나씩 떠오르는 제목
const ttl=(s,parts,o)=>{let n=0;return`<h1 data-s="${s}"${o!=null?` data-o="${o}"`:""}>`+parts.map(([t,a])=>`<span${a?' class="c"':""}>`+[...t].map(ch=>`<i style="--i:${n++}">${ch===" "?"&nbsp;":ch}</i>`).join("")+"</span>").join("")+"</h1>"};
const head=(k,parts,src,n,s=0)=>`<div class="k" data-s="0">${k}</div>${ttl(s,parts)}<div class="src" data-s="${s}" style="--d:.5s">${src}</div><div class="no">${n}</div>`;
const num=(v,f,pre="",suf="")=>`<span data-n="${v}" data-f="${f}" data-pre="${pre}" data-suf="${suf}">${pre}${Math.abs(v).toFixed(f)}${suf}</span>`;
const path=(s,d,t,p,c="var(--key)",x="")=>`<path class="dr" pathLength="1" data-s="${s}" d="${p}" style="stroke:${c};--d:${d}s;--t:${t}s" ${x}/>`;
const pop=(s,d,x,y,r=10,f="var(--key)",x2="")=>`<circle class="pop" data-s="${s}" cx="${x}" cy="${y}" r="${r}" fill="${f}" style="--d:${d}s" ${x2}/>`;
const svg=h=>`<svg viewBox="0 0 1280 720">${h}</svg>`,clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),mix=(a,b,t)=>a+(b-a)*t,ez=t=>{t=clamp(t);return t<.5?4*t*t*t:1-(-2*t+2)**3/2},eo=t=>1-(1-clamp(t))**3;
const B="02   JD·JS 및 현직자",C="03   데이터 분석·직무 수행",D4="04   KSA·GAP",S=[];

const PA="01   산업·기술 환경",ORB6="반도체공정기술 엔지니어";
// 단계가 넘어가면 제목과 출처가 바뀌는 장면 머리
const head2=(k,at,a,sa,b,sb)=>`<div class="k" data-s="0">${k}</div>${ttl(0,a,at)}${ttl(at,b).replace("<h1","<h1 style='--td:.35s'")}<div class="src" data-s="0" data-o="${at}" style="--d:.5s">${sa}</div><div class="src" data-s="${at}" style="--d:.5s">${sb}</div><div class="no"></div>`;

const DATA=/*DATA*/null,PT="03   데이터 분석·직무 수행";
// 점화에 두 번 이상 실패한 21장의 색(주황). 분리하기 전에는 다른 웨이퍼와 같은 삼성 블루다
const HC={a:0,b:0,t:-1e9},hue=t=>{const k=mix(HC.a,HC.b,ez((t-HC.t)/800)),[p,q]=[[20,40,160],[200,60,8]];return`rgb(${p.map((v,i)=>Math.round(mix(v,q[i],k)))})`};
const hot=(v,jump)=>{const n=performance.now();if(HC.b!==v){HC.a=HC.b;HC.b=v;HC.t=n}if(jump)HC.t=-1e9};
const JOB=["검사·계측","결함 개선","공정·설비 분석"],ASK=["어떤 웨이퍼가 다른가?","왜 달라졌는가?","핵심 공정변수는 무엇인가?"],q9=k=>`질문 ${k+1}  /  ${ASK[k]}`,job=k=>`<div class="job">${JOB.map((t,i)=>`<span class="${i===k?"on":""}">${t}</span>`).join("")}</div>`;
const T=(s,x,y,w,t,o={})=>E(s,box(x,y,w),t,{...o,c:"ax "+(o.c||"ct")});

const wrap=(s,o,h)=>`<div class="a" data-s="${s}" data-o="${o}" style="transform:none">${h}</div>`;

