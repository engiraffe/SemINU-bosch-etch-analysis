/* 산업·기술 파트 최종본: 1~5번 다섯 페이지. 좌표는 1280×720 기준 픽셀이다. 공통 함수(E, ttl, svg, path, wrap 등)는 common.js 의 것을 쓴다
   1번은 직접 그린 HBM 개념도를 쓴 표지, 2~5번은 D램 → HBM → TSV 식각 흐름으로 다시 짰다 */
// 단계마다 바뀌는 머리. 제목과 출처의 각 항목은 [시작 단계, 끝 단계(없으면 null), 내용]
const so=(a,b)=>`data-s="${a}"${b==null?"":` data-o="${b}"`}`;
const heads=(k,ts,ss)=>`<div class="k" data-s="0">${k}</div>`+ts.map(([a,b,p])=>ttl(a,p,b).replace("<h1",a?"<h1 style='--td:.35s'":"<h1")).join("")+ss.map(([a,b,t,c=""])=>`<div class="src ${c}" ${so(a,b)} style="--d:.5s">${t}</div>`).join("")+'<div class="no"></div>';

/* ───────── 1 표지와 목차 ───────── */
S.push({name:"표지",tone:"blue",part:PA,sec:10,steps:1,html:`<div class="side"></div>`
 +E(0,box(190,186,430),`<img class="cutout flt" alt="구멍을 뚫은 칩 개념도" src="{{chip_back}}" style="animation-delay:3.4s">`,{c:"chip z",d:.45})+E(0,box(28,322,430),`<img class="cutout flt" alt="칩을 쌓은 HBM 개념도" src="{{chip_front}}" style="animation-delay:1.5s">`,{c:"chip z",d:.7})
 +E(0,box(664,176),"삼성전자 DS 메모리사업부",{c:"c",d:.3}).replace("--d","font-size:2.4rem;font-weight:700;--d")
 +ttl(0,[["반도체공정기술",0]]).replace("<h1",'<h1 style="left:66.4rem;top:20.4rem;font-size:6.4rem;line-height:1.3;--td:.4s"')
 +E(0,box(664,300),"식각 공정의 핵심 공정변수를 데이터로 찾다",{d:.9}).replace("--d","font-size:2.5rem;color:var(--sub);--d")
 +E(0,box(664,356,552),"",{c:"hl t",d:1})+["산업·기술 환경","JD·JS 및 현직자","데이터 분석·직무 수행","KSA·GAP"].map((t,i)=>E(0,box(664,376+i*56),`<span class="c" style="display:inline-block;width:6rem">0${i+1}</span>${t}`,{c:"l",d:1.1+i*.15}).replace("--d","font-size:2.4rem;font-weight:600;--d")+E(0,box(664,423+i*56,552),"",{c:"hl",d:1.15+i*.15})).join("")
 +`<div class="src" data-s="0" style="left:66.4rem;--d:1.4s">2026-2학기 INU 직무분석경진대회  /  HBM 그림: 직접 그린 개념도</div><div class="no"></div>`});

/* ───────── 2 전자제품과 메모리: 매일 쓰는 제품에서 시작해 메모리 반도체로 이어진다 ───────── */
const GOODS=[["{{phone}}","스마트폰","사진과 앱을 저장하고 실행"],["{{laptop}}","노트북","문서와 게임을 저장하고 실행"],["{{super}}","슈퍼컴퓨터","아주 많은 계산을 한꺼번에 처리"]];
S.push({name:"전자제품과 메모리",part:PA,sec:20,steps:2,html:heads("ELECTRONICS  →  MEMORY",[[0,1,[["스마트폰부터 슈퍼컴퓨터까지, 그 안에 ",0],["메모리 반도체",1],["가 있습니다",0]]],[1,null,[["그래서 ",0],["메모리 반도체",1],["에 주목하게 됐습니다",0]]]],[[0,null,"제품 그림: 직접 그린 개념도"]])
 +GOODS.map(([k,n,d],i)=>E(0,box(64+i*403,206,346,312),"",{c:"pn",d:.3+i*.4})+E(0,box(84+i*403,222,306,204),`<img class="cutout" alt="${n}" src="${k}">`,{c:"gd",d:.4+i*.4})+E(0,box(64+i*403,434,346),`<b>${n}</b><span>${d}</span>`,{c:"gn",d:.5+i*.4})).join("")
 // 제품이 달라도 메모리가 하는 일은 같다 → 저장하고, 빠르게 꺼낸다
 +wrap(0,1,E(0,box(64,536,1152,112),`데이터를 <span class="c">저장</span>하고, 필요한 순간에 <span class="c">빠르게 꺼내</span> 써야 하기 때문입니다`,{c:"pn gl",d:1.7}))
 +[["데이터를 저장","사진, 앱, 문서를 보관","pn"],["빠르게 꺼내기","필요한 순간에 바로 전달","pn"],["메모리 반도체","두 가지 일을 맡는 부품","ho"]].map(([a,b,c],i)=>E(1,box(64+i*403,536,346,112),`<b>${a}</b><span>${b}</span>`,{c:"bx7 z "+c,d:.3+i*.4})).join("")+E(1,box(425,566),"+",{c:"op",d:.6})+E(1,box(829,579),"",{c:"ar l",d:1})});

/* ───────── 3 D램과 HBM → 그 D램을 만드는 삼성전자 메모리사업부 ───────── */
// 저장 칸 그림. 전원이 꺼지는 순간 D램의 칸만 비워진다 (반복)
const cells=(x,y,off)=>[...Array(24)].map((_,k)=>`<rect class="${off?"vol":""}" x="${x+(k%6)*37}" y="${y+(k/6|0)*37}" width="30" height="30" rx="4" fill="${(k*7)%5<3?"var(--key)":"var(--tint)"}"/>`).join("");
const MEM=[["D램","계산 중인 데이터를 기억","빠르게 읽고 씀","스마트폰, 노트북의 RAM",`전원이 꺼지면 <b>사라짐</b>`],["낸드플래시","데이터를 오래 저장","D램보다 느림","SSD, 스마트폰 저장 공간",`전원이 꺼져도 <b class="c">남음</b>`]];
// 비스듬히 본 D램 칩 한 장. 칩을 꿰는 점은 위아래를 잇는 통로
const chip3=(cx,cy,W,H,f,top)=>{const p=(u,v,z=0)=>`${(cx+(u-v)*W).toFixed(1)},${(cy+(u+v-1)*H+z).toFixed(1)}`;return`<polygon points="${p(0,1)} ${p(1,1)} ${p(1,0)} ${p(1,0,6)} ${p(1,1,6)} ${p(0,1,6)}" fill="#7f8dcf"/><polygon points="${p(0,0)} ${p(1,0)} ${p(1,1)} ${p(0,1)}" fill="${f}" stroke="#1428a0" stroke-width="1.2"/>`+(top?[.3,.5,.7].flatMap(u=>[.38,.62].map(v=>{const [x,y]=p(u,v).split(",");return`<circle cx="${x}" cy="${y}" r="2.6" fill="#1428a0"/>`})).join(""):"")};
const WHY=[["38%","D램 점유율 1위","2026년 3분기, 매출 기준"],["세계 최초","HBM4 양산 출하","2026년 2월, 회사 발표"],["식각 공정","메모리사업부 공정기술의 업무","채용공고의 8대 공정에 포함"]];
S.push({name:"D램과 삼성전자",part:PA,sec:30,steps:2,wait:[6,5],html:heads("MEMORY  /  SAMSUNG ELECTRONICS",[[0,1,[["전자제품이 빨라지려면 ",0],["빠른 D램",1],["이 필요합니다",0]]],[1,null,[["성능 높은 D램인 HBM을 만드는 ",0],["삼성전자 메모리사업부",1],["를 선정했습니다",0]]]],
  [[0,1,"D램과 낸드: 삼성반도체 용어사전을 바탕으로 팀이 정리  /  HBM: 삼성반도체 제품 소개, 삼성전자 뉴스룸 (2026.2.12)  /  그림은 개념 표현"],
   [1,null,"점유율: 카운터포인트리서치 (파이낸셜뉴스, 2026.11.5)  /  HBM4: 삼성전자 뉴스룸 (2026.2.12), 그림은 개념도<br>식각: 삼성전자 DS부문 2026년 하반기 채용공고 6쪽  /  선정은 팀의 판단","s2"]]).replace(`<h1 style='--td:.35s' data-s="1"`,`<h1 class="long" style='--td:.35s' data-s="1"`)
 +wrap(0,1,MEM.map(([n,a,b,w,f],i)=>{const x=64+i*588,t=.3+i*.5;return E(0,box(x,206,564,280),"",{c:"pn z",d:t})+E(0,box(x+32,222),`<b>${n}</b><p>${a}<br>${b}</p>`,{c:"mem",d:t+.15})+E(0,box(x+32,356),`<small>쓰이는 곳</small>${w}`,{c:"mem",d:t+.3})
   +E(0,box(x+310,226,222,38),`<span class="on1">전원 켜짐</span><span class="on2">전원 꺼짐</span>`,{c:"pw",d:t+.3})+E(0,"inset:0;transform:none;",svg(cells(x+310,274,!i)),{d:t+.4})+E(0,box(x+32,430,500),f,{c:"mf",d:t+.8})}).join("")
  +E(0,box(333,492),"",{c:"ar dn",d:1.9})
  +E(0,box(64,524,1152,126),"",{c:"ho z",d:2})+svg([...Array(6)].map((_,l)=>`<g data-s="0" style="--d:${(2.3+l*.14).toFixed(2)}s">${chip3(164,618-l*11,62,24,l===5?"#fff":"#c9d2f6",l===5)}</g>`).join(""))
  +E(0,box(262,542),`<b>HBM</b><span>D램을 <u>위로 쌓아</u>, 한꺼번에 더 많은 데이터를 주고받는 메모리</span>`,{c:"hb",d:2.5})+E(0,box(262,600),`<b>슈퍼컴퓨터</b>에 쓰이며, 삼성전자 HBM4는 1초에 최대 3.3TB를 전송 (앞 세대의 <b>약 2.7배</b>)`,{c:"hbs",d:3}))
 +E(1,box(64,206,456,322),`<img alt="칩을 쌓은 HBM 개념도" src="{{hbm4}}">`,{c:"ph z",d:.2})+E(1,box(64,536,456),"칩을 쌓아 만드는 HBM",{c:"ct cpt",d:.5})
 +WHY.map(([a,b,c],i)=>E(1,box(544,206+i*119,672,108),`<i>${i+1}</i><b>${a}</b><p>${b}<br><span>${c}</span></p>`,{c:"why pn r",d:.5+i*.6})).join("")
 +E(1,box(64,576,1152,60),`그렇다면 이제, D램을 쌓은 <span class="c">HBM의 구조</span>와 <span class="c">식각이 필요한 이유</span>를 살펴봅니다`,{c:"so ho z",d:2.4})});

/* ───────── 4 HBM과 식각: 위로 쌓는다 → 쌓기만 하면 칩이 끊긴다 → 식각 공정으로 구멍을 뚫어 잇는다 ───────── */
const FL=12,FH=31,BY=622,TY=BY-FL*FH,HX=[495,605,715],CX=HX.flatMap(c=>[c-46,c+16]);
const floor4=(f,k)=>{const y=BY-(f+1)*FH,s=f<4?0:1,d=f<4?.5+f*.1:.1+(f-4)*.13;return`<g data-s="${s}" style="--d:${d}s">`+(k
  ?`<rect x="440" y="${y+2}" width="330" height="${FH-4}" rx="3" fill="url(#nd)"/>`+CX.map(x=>`<rect x="${x}" y="${y+7}" width="30" height="${FH-14}" rx="3" fill="#a9b4e3"/>`).join("")
  :`<rect x="70" y="${y}" width="320" height="${FH}" fill="#eceef6" stroke="#c9cee2"/>`+[88,122,156,278,312,346].map((x,i)=>`<rect x="${x}" y="${y+8}" width="26" height="15" rx="2" fill="${(i+f)%3?"#a9b3de":"#c9d0ec"}"/>`).join(""))+"</g>"};
const NOTE="비유와 개념도이며 실제 구조와 크기가 아님";
S.push({name:"HBM과 식각",part:PA,sec:35,steps:4,wait:[3,3.4,4,6],html:heads("HBM  /  ETCH",[[0,2,[["HBM은 ",0],["D램을 위로 쌓아",1],[" 만듭니다",0]]],[2,3,[["그런데 쌓기만 하면 ",0],["칩이 이어지지 않습니다",1]]],[3,null,[["칩을 관통하는 구멍을 ",0],["식각 공정",1],["으로 뚫습니다",0]]]],
  [[0,3,"HBM4 12단, 최대 36GB: 삼성전자 뉴스룸 (2026.2.12)  /  "+NOTE],[3,null,"식각: 가스로 필요한 부분을 깎아 내는 공정  /  "+NOTE+", 실제로는 구멍을 먼저 만들고 쌓음<br>TSV와 순서: 삼성전자 뉴스룸 (2019.10.7), SemiEngineering (2026.4.22)을 바탕으로 팀이 정리","s2"]])
 +E(0,box(70,212,320),"아파트",{c:"th ct",d:.3,o:3})+E(0,box(440,212,330),"HBM 개념도",{c:"th ct",d:.4,o:3})+E(3,box(70,212,320),`아파트의 <span class="c">엘리베이터 통로</span>`,{c:"th ct",d:.3})+E(3,box(440,212,330),`HBM의 <span class="c">TSV</span> (실리콘 관통 전극)`,{c:"th ct",d:.9})
 +svg(`<defs><linearGradient id="nd" x2="1"><stop stop-color="#b9bfd2"/><stop offset=".5" stop-color="#e9ebf3"/><stop offset="1" stop-color="#b9bfd2"/></linearGradient></defs>`+[...Array(FL)].map((_,f)=>floor4(f,0)+floor4(f,1)).join("")
  +`<path data-s="0" d="M50 ${BY+1}H410M420 ${BY+1}H790" stroke="#000" stroke-width="3" style="--d:.3s"/>`
  +`<g data-s="0" data-o="3" style="--d:1.2s" fill="#1428a01f" stroke="var(--key)" stroke-width="4"><rect x="70" y="${BY-2*FH}" width="320" height="${FH}" rx="4"/><rect x="440" y="${BY-2*FH}" width="330" height="${FH}" rx="4"/></g>`
  +`<g data-s="2" data-o="3" style="--d:.2s" stroke="var(--warn)" stroke-width="3" stroke-dasharray="9 7">${[...Array(FL-1)].map((_,f)=>`<path d="M70 ${BY-(f+1)*FH}H390M440 ${BY-(f+1)*FH}H770"/>`).join("")}</g>`
  +[...Array(FL)].map((_,f)=>`<g data-s="3" style="--d:${(1.2+f*.11).toFixed(2)}s" fill="var(--key)">${CX.map(x=>`<rect x="${x}" y="${TY+f*FH+7}" width="30" height="${FH-14}" rx="3"/>`).join("")}</g>`).join(""))
 +[230,605].map((c,i)=>E(2,box(c-112,TY+158,224,58),"위아래가 끊김",{c:"cutp z",d:.6+i*.2,o:3})).join("")
 +E(3,box(212,TY,36,FL*FH),`<i class="car"></i>`,{c:"shaft gw",d:.2})+HX.map((c,i)=>E(3,box(c-13,TY-4,26,FL*FH+4),[0,1,2].map(k=>`<i class="el" style="animation-delay:${-(k*1.1+i*.4).toFixed(1)}s"></i>`).join(""),{c:"hole gw",d:.9})).join("")
 +[["한 층 = D램 칩 한 장에 대응","칩마다 데이터를 따로 기억 가능합니다"],["만약 층을 높이 적층한다면?","같은 면적에서 더 많은 용량을<br>확보할 수 있습니다<br>HBM4는 12단에 최대 36GB를<br>확보 가능합니다"]].map(([a,b],i)=>E(i,box(806,TY+i*126,410,i?216:112),`<b>${a}</b><span>${b}</span>`,{c:"r pn ca",d:i?.8:1.2,o:2})).join("")
 +E(2,box(806,TY,410,146),`<b>왜 뚫어야 할까요?</b><span>쌓기만 하면 칩이 따로 떨어져 있어<br>엘리베이터가 없는 아파트와 같습니다</span>`,{c:"r pn ca",d:.3})
 +E(3,box(806,TY+156,410,216),`<b>TSV로 칩을 잇는 순서</b><p><i>1</i><u>식각</u>으로 깊은 구멍을 뚫음</p><p><i>2</i>구멍에 금속을 채움</p><p><i>3</i>칩 뒷면을 갈아 금속을 드러냄</p><p><i>4</i>칩을 쌓아 위아래를 연결</p>`,{c:"r ho ca c4",d:1.6})});

/* ───────── 5 덜 깎인 구멍: 뚫기 → 채우기 → 뒷면 갈기 → 쌓기를 정상과 나란히 보여 준다 ───────── */
const TC=[661,1031],T5=250,TH=186,TD=[128,84],TL=T5+TD[0]; // 구멍의 가운데, 칩 윗면, 처음 두께, 구멍 깊이(정상, 덜 깎임), 뒷면을 갈아낸 뒤의 바닥
const R5=(g,x,y,w,h,r,c)=>{g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()},X5=(g,t,x,y,px,c,al="center")=>{g.font=`700 ${px}px Pretendard`;g.textAlign=al;g.fillStyle=c;g.fillText(t,x,y)};
const P5=[[.4,2.2,"1 뚫기"],[2.5,3.4,"2 채우기"],[3.7,4.7,"3 뒷면 갈기"],[5,5.8,"4 쌓기"]];
const tsv5=(g,u,t)=>{const a=P5.map(([s,e])=>ez((u-s)/(e-s))),on=clamp((u-5.8)/.5);
 TC.forEach((c,bad)=>{const w=150,y=T5,D=Math.min(TD[bad],TD[0]*a[0]),bot=mix(y+TH,TL,a[2]);
  R5(g,c-w,y,2*w,bot-y,10,"#1428a0");g.fillStyle="#000";g.fillRect(c-23,y,46,D);
  if(a[0]>0&&a[0]<1)for(let n=0;n<8;n++){const v=(u*1.9+n*.37)%1;g.globalAlpha=Math.sin(v*Math.PI);g.fillStyle="#fff";g.beginPath();g.arc(c-16+(n*13)%33,mix(y-14,y+D-4,v),2.6,0,7);g.fill();g.globalAlpha=1}
  if(a[1]){g.fillStyle="#f0b45a";const h=TD[bad]*a[1];g.fillRect(c-23,y+TD[bad]-h,46,h)}
  if(u<3.7||a[2]<1){g.strokeStyle="#fff";g.lineWidth=2;g.setLineDash([7,6]);g.globalAlpha=clamp((u-.2)*2);g.beginPath();g.moveTo(c-w+8,TL);g.lineTo(c+w-8,TL);g.stroke();g.setLineDash([]);g.globalAlpha=1}
  if(a[2]>0&&a[2]<1){g.fillStyle="#8b90a0";R5(g,c-w-8,bot,2*w+16,12,4,"#8b90a0");for(let n=0;n<12;n++){const v=(u*2.4+n*.31)%1;g.globalAlpha=1-v;g.fillStyle="#6f7fd0";g.beginPath();g.arc(c-w+((n*61)%(2*w)),bot+16+v*22,2.6,0,7);g.fill()}g.globalAlpha=1}
  if(bad&&a[2]>=1){g.strokeStyle="#c83c08";g.lineWidth=3;g.setLineDash([6,5]);g.fillStyle="#fff4ee";g.beginPath();g.rect(c-23,y+TD[1],46,TL-y-TD[1]);g.fill();g.stroke();g.setLineDash([]);g.globalAlpha=.75+.25*Math.sin(t*6);X5(g,"✕",c,y+TD[1]+32,28,"#c83c08");g.globalAlpha=1}
  if(a[3]){const Y=mix(TL+70,TL,a[3]);g.globalAlpha=a[3];R5(g,c-w,Y,2*w,64,10,on&&bad?"#8b90a0":"#1428a0");R5(g,c-44,Y,88,11,3,on&&!bad?"#f0b45a":"#cfd6f0");X5(g,"아래 칩",c-w+14,Y+43,21,"#fff","left");g.globalAlpha=on;X5(g,bad?"신호·전력 없음":"신호·전력 도착",c+w-12,Y+43,21,"#fff","right");
   if(!bad&&on){g.strokeStyle="#8fa4ff";g.lineWidth=4;g.globalAlpha=on*(.5+.5*Math.sin(t*5));g.beginPath();g.roundRect(c-w+2,Y+2,2*w-4,60,9);g.stroke()}g.globalAlpha=1}
  if(on){const L=bad?TD[1]:TL-y;for(let n=0;n<4;n++){const v=(t*.7+n/4)%1;g.globalAlpha=on*Math.sin(clamp(v*1.1)*Math.PI);g.fillStyle="#fff";g.beginPath();g.arc(c,y+6+v*(L-12),5.5,0,7);g.fill()}g.globalAlpha=1}
  X5(g,"위 칩",c-w+14,y+30,21,"#fff","left")});
 P5.forEach(([s,e,n],i)=>{const x=506+i*173,k=u>=s-.1,cur=k&&(i===3?u<6.2:u<P5[i+1][0]-.1);R5(g,x,524,161,38,19,cur?"#1428a0":k?"#cfd6f0":"#fff");X5(g,n,x+80.5,551,21,cur?"#fff":k?"#1428a0":"#5b6070")})};
S.push({name:"덜 깎인 구멍",part:PA,sec:35,steps:2,wait:[8.5,4],html:heads("ETCH PROBLEM",[[0,null,[["구멍이 덜 깎이면 ",0],["칩이 이어지지 않을 수",1],[" 있습니다",0]]]],[[0,null,"덜 깎인 정도를 크게 그린 개념도  /  순서: 삼성전자 뉴스룸 (2019.10.7), SemiEngineering (2026.4.22)을 바탕으로 팀이 정리<br>식각 장비: 디일렉 (2023.11.29), 그림은 개념도","s2"]])
 +[["구멍이 덜 깎이면","목표 깊이에 닿지 못함",.6],["뒷면을 갈아도","금속이 드러나지 않음",4.6],["그대로 쌓으면","위아래 칩의 연결이 끊김",6]].map(([a,b,d],i)=>E(0,box(64,206+i*91,388,82),`<small class="co">${a}</small><b>${b}</b>`,{c:"b5 pn"+(i>1?" co2":""),d})).join("")
 +E(0,box(64,480,388,92),`<img alt="식각 장비 개념도" src="{{syndion}}"><span><b>TSV 식각 장비의 예</b><br>램리서치 신디온<br>삼성전자 공급 보도 (2023)</span>`,{c:"eqp pn",d:1.2})
 +E(0,box(476,206,740,366),"",{c:"pn",d:.2})+`<canvas class="cv"></canvas>`
 +E(0,box(TC[0]-150,214,300),"목표 깊이까지 깎임",{c:"t5",d:.5})+E(0,box(TC[1]-150,214,300),`<span class="co">덜 깎임</span>`,{c:"t5",d:.6})
 +E(0,box(TC[0]-95,462,190),"연결됨",{c:"v5 z",d:6})+E(0,box(TC[1]-95,462,190),"끊김",{c:"v5 bad z",d:6.2})
 +E(1,box(64,584,1152,58),`반도체 공정기술 직무에서는 식각이 덜 된 문제를 어떻게 <u>분석</u>하고, <u>개선</u>할까요?`,{c:"ho z bn",d:.2}),
 hook(q,t){const c=this.cv??=this.el.querySelector(".cv"),g=fit2(c),u=q(0)-.5;g.globalAlpha=1;g.clearRect(0,0,1280,720);if(u>-.2)tsv5(g,Math.min(u,99),t)}});

/* 장면을 잇는 움직임 */
const MYLINK={
 "2>3":()=>fly("bl",[870,536,346,112,20],[64,206,564,280,20],{dur:.85,bg:[KEY,CARD]}),
 "3>4":()=>fly("bl",[64,206,456,322,20],[440,BY-4*FH,330,4*FH,4],{dur:.85,bg:[CARD,CARD]}),
 "4>5":()=>[0,1].forEach(n=>fly("cy",[HX[n]-13,TY,26,FL*FH],[TC[n]-23,T5,46,TD[n]],{d:n*.1,dur:.85,bg:["#000","#000"]}))};
