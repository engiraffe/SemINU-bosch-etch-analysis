/* 직무·현직자 파트 최종본: 6~11번 여섯 페이지. 좌표는 1280×720 기준 픽셀이다. 공통 함수(E, ttl, svg, path 등)와 질문(ASK)은 common.js 의 것을 쓴다
   확인 → 원인 → 개선(WAY)이 6쪽에서 나와 7쪽 공고, 11쪽 질문, 12~15쪽 이름표까지 이어진다 */
// 단계마다 바뀌는 머리. 제목의 각 항목은 [시작 단계, 끝 단계(없으면 null), 내용]
const so=(a,b)=>`data-s="${a}"${b==null?"":` data-o="${b}"`}`;
const heads=(k,ts,src,c="")=>`<div class="k" data-s="0">${k}</div>`+ts.map(([a,b,p,td])=>ttl(a,p,b).replace("<h1",a?`<h1 style='--td:${td||".35s"}'`:"<h1")).join("")+`<div class="src ${c}" data-s="0" style="--d:.5s">${src}</div><div class="no"></div>`;
const X3=[64,467,870],WAY=["확인","원인","개선"];

/* ───────── 6 공정기술의 접근: 5쪽의 덜 깎인 구멍을 받아 확인 → 원인 → 개선으로 푼다 ───────── */
const X6=[404,684,964],G=(d,h)=>`<g data-s="0" style="--d:${d}s">${h}</g>`;
const PIC6=[x=>[...Array(10)].map((_,k)=>`<circle cx="${x+44+(k%5)*41}" cy="${262+(k/5|0)*44}" r="15" fill="${[1,4,7].includes(k)?"var(--warn)":"var(--tint)"}"/>`).join(""),
 x=>`<path d="M${x+28} 306H${x+110}L${x+134} 268L${x+158} 306H${x+224}" fill="none" stroke="var(--key)" stroke-width="4" stroke-linejoin="round"/><circle cx="${x+134}" cy="280" r="33" fill="#c83c0814" stroke="var(--warn)" stroke-width="5"/><path d="M${x+158} 304L${x+180} 326" stroke="var(--warn)" stroke-width="8" stroke-linecap="round"/>`,
 x=>[.72,.34,.56].map((v,k)=>`<path d="M${x+30} ${252+k*32}H${x+222}" stroke="#c9d0ec" stroke-width="7" stroke-linecap="round"/><circle class="kn" style="animation-delay:${-k*.9}s" cx="${x+30+192*v}" cy="${252+k*32}" r="11" fill="#fff" stroke="var(--key)" stroke-width="5"/>`).join("")];
S.push({name:"공정기술의 접근",part:B,sec:15,steps:2,wait:[4.2,3],html:heads("PROCESS TECHNOLOGY  /  반도체공정기술",[[0,null,[["반도체 공정기술 직무는 ",0],["이런 문제에 어떻게 접근",1],["할까요?",0]]]],"삼성전자 DS부문 2026년 하반기 채용공고 6쪽을 바탕으로 팀이 정리  /  그림은 개념 표현")
 +E(0,box(64,212,300,300),"",{c:"pn",d:.2})+E(0,box(64,226,300),"덜 깎인 구멍",{c:"n6 ct",d:.4})
 +svg(G(.7,`<rect x="94" y="272" width="240" height="150" rx="10" fill="var(--key)"/><path d="M191 272h46v84h-46z" fill="#000"/>`)+G(1.1,`<path d="M192.5 357.5h43v43h-43z" fill="#fff4ee" stroke="var(--warn)" stroke-width="3" stroke-dasharray="6 5"/><path d="M104 401H186M242 401H324" stroke="#fff" stroke-width="2" stroke-dasharray="7 6"/>`))
 +E(0,box(64,440,300),`<span class="co">목표 깊이에 못 미침</span>`,{c:"n6 ct",d:.9})
 +X6.map((x,i)=>E(0,box(x,212,252,300),"",{c:"pn",d:1+i*.8})+E(0,box(x-(i?27:33),349),"",{c:"ar l",d:.9+i*.8})+svg(G(1.2+i*.8,PIC6[i](x)))+E(0,box(x+26,360),`<b><i>${i+1}</i>${WAY[i]}</b><p>${["어떤 웨이퍼가<br>다른가?","무엇이<br>달라졌는가?","어떤 조건을<br>바꿔야 하는가?"][i]}</p>`,{c:"w6",d:1.15+i*.8})).join("")
 +E(1,box(64,536,1152,100),"",{c:"ho z",d:.1})+E(1,box(102,558),`목표는 <u>수율</u>, 즉 정상 제품의 비율을 높이는 것입니다`,{c:"y6",d:.3})
 +svg([...Array(16)].map((_,k)=>`<rect data-s="1" class="${[3,9,12].includes(k)?"fx":""}" x="${922+(k%8)*32}" y="${560+(k/8|0)*28}" width="26" height="23" rx="4" fill="#fff" style="--d:${.5+k*.03}s"/>`).join(""))});

/* ───────── 7 채용공고: 문서가 돌다가 공고 6쪽 한 장만 왼쪽에 남고, 업무 세 줄을 크게 꺼낸다 ───────── */
const jd=`<div class="doc jd"><small>삼성전자 DS · 메모리사업부 직무소개 발췌</small><h3>반도체공정기술</h3><p>공정기술을 연구·개발해 생산성, 품질, 수율을 높이는 직무</p>${[["8대 공정기술 개발 및 생산관리","신제품 양산을 위한 공정 최적화","측정 데이터 정기 모니터링"],["검사/계측 기술 개발 및 생산 관리","검사, 계측 데이터 모니터링","검사, 계측 조건 최적화"],["Defect(불량) 개선 Engineering","발생원인 규명 및 개선"],["공정/설비 문제 분석 및 자동화","빅데이터 분석을 활용한 자동화"]].map(([h,...l])=>`<h4>${h}</h4>${l.map(x=>`<li>· ${x}</li>`).join("")}`).join("")}<u></u><span>삼성전자 DS 직무소개</span></div>`;
const docI=(k,t)=>`<div class="doc"><img alt="${t}" src="${k}"><u></u><span>${t}</span></div>`;
// 공고에서 그대로 옮긴 문구, 그 문구가 있던 항목, 문서 위 표시의 위치 [y, 너비](원본 1000×1444 기준), 번호의 x
const JD7=[["공정별 측정된 데이터의 정기 모니터링","8대 공정기술 개발 및 생산관리",769,602,270],["Defect 발생원인 규명 및 개선","Defect(불량)개선 Engineering",1001,582,264],["수율/품질 향상을 위한 불량 해결 및 공정 조건 표준화","8대 공정기술 개발 및 생산관리",737,470,68]],K7=.298;
S.push({name:"채용공고",part:B,sec:25,steps:2,wait:[4.5,4.5],
 html:heads("JOB DESCRIPTION  /  JOB SPECIFICATION",[[0,null,[["반도체 공정기술 채용공고도 ",0],["불량 해결과 수율",1],["을 말합니다",0]]]],"삼성전자 DS부문 2026년 하반기 3급 신입사원 채용공고 6쪽에서 발췌 (접수 종료)  /  노란 표시와 번호는 팀이 추가<br>직무 분석의 주 근거는 채용공고  /  보조 자료: 삼성전자 DS 직무소개 (2026.12.22 확인), NCS 식각장비 운영 (장비와 공정의 접점 확인)","s2")
 +`<div id="ring">${docI("{{jd6}}","채용공고 6쪽 메모리사업부 공정기술")}${docI("{{jd1}}","채용공고 표지")}${jd}${docI("{{doc3}}","NCS 식각장비 운영")}</div>`
 +E(1,box(84,206,298,430),`<img alt="공개본에서 뺀 채용공고 6쪽, 출처 표시" src="{{jd6}}">`,{c:"pg7",d:1.75})
 +JD7.map(([t,h,y,w,bx],i)=>E(1,box(84+76*K7,206+(y-14)*K7,w*K7,28*K7),"",{c:"mk7",d:2.3+i*.5})+E(1,box(bx+17,206+y*K7-12,24,24),i+1,{c:"no7 z",d:2.4+i*.5})
  +E(1,box(400,206+i*148,816,134),`<i>${i+1}</i><em>${WAY[i]}</em><p><b>${t}</b><span>${h}</span></p>`,{c:"t7 pn r",d:2.4+i*.5})).join(""),
 hook(q,now){const el=this.docs??=[...this.el.querySelectorAll("#ring .doc")],c=q(1);el[0].parentNode.style.display=c>2.4?"none":"";if(c>2.4)return;
  const n=el.length,a=now*.2,intro=eo(q(0)/1.6);el.forEach((e,k)=>{const th=a+k*Math.PI*2/n,g=ez((c-.05*(k%5))/1),zf=(Math.cos(th)+1)/2,x=Math.sin(th)*440,z=Math.cos(th)*330-110,y=Math.cos(th)*26+14;
   let X=x*intro,Y=y,Z=mix(-900,z,intro),R=-Math.sin(th)*32,op=intro,sc=1;
   if(c>0){X=mix(X,0,g);Y=mix(Y,10,g);Z=mix(Z,k?-40-k*4:0,g);R=mix(R,0,g);const u=ez((c-.95)/.85);if(k)op*=1-clamp((c-.95)/.35);else{sc=mix(1,430/271,u);X=mix(X,-407,u);Y=mix(Y,57.5,u)}}
   e.style.transform=`translate3d(${P(X)},${P(Y)},${P(Z)}) rotateY(${R}deg) scale(${sc})`;e.style.opacity=op;e.children[e.children.length-2].style.opacity=c>0&&!k?0:1-mix(mix(.2,.97,zf**1.4),.9,c>0?g:0);e.style.zIndex=k||c<=0?Math.round(zf*100):200;e.lastElementChild.style.opacity=c>0?1-clamp(c*3):clamp(zf*2.2-.9)})}});

/* ───────── 8 다른 직무와의 차이: 같은 문제를 네 직무가 다르게 만난다 ───────── */
const JX=[92,232,434,932],JOB=[["만들기 전","회로설계","시스템 반도체의 회로를 설계하고 검증","직접 다루지 않음"],["만들기 전","반도체공정설계","모든 공정 프로세스와 최적의 소자를 설계","목표 깊이를 정함"],["만드는 동안","반도체공정기술","8대 공정기술을 개발해 품질과 수율을 향상","원인을 찾고 공정을 개선"],["만든 뒤","평가및분석","공정 변경점과 산포를 관리해 품질을 개선","완성품의 품질을 확인"]];
S.push({name:"다른 직무와의 차이",part:B,sec:20,steps:1,html:heads("JOB COMPARISON  /  다른 직무와의 차이",[[0,null,[["공정기술은 ",0],["공정을 직접 고쳐 수율을 높이는",1],[" 직무입니다",0]]]],"삼성전자 DS부문 2026년 하반기 채용공고 4, 6, 9, 23, 26, 29쪽  /  회로설계는 S.LSI, 평가및분석은 TSP총괄<br>‘언제’와 ‘식각 문제에서 맡는 일’ 칸은 팀의 해석","s2")
 +E(0,box(64,206,1152,346),"",{c:"pn",d:.2})+["언제","직무","채용공고에 적힌 일","식각 문제에서 맡는 일"].map((x,i)=>E(0,box(JX[i],217),x,{c:"j8h",d:.3})).join("")+E(0,box(92,258,1096),"",{c:"hl t",d:.3})
 +JOB.map((w,k)=>{const y=266+k*70,on=k===2;return(on?E(0,box(76,y,1128,66),"",{c:"ho",d:1.5}):"")+w.map((x,i)=>E(0,box(JX[i],y+14),x,{c:"j8"+(i%2?" n":"")+(on?" inv":""),d:on?1.6:.4+k*.25})).join("")}).join("")
 +E(0,box(64,570,1152,64),`불량의 <u>원인을 찾아 공정을 개선하는</u> 직무라서 선정했습니다`,{c:"go7 ho z",d:2.4})});

/* ───────── 9 전공과 역량: 권하는 과목 + 요구 역량 → 빅데이터 분석을 골라 직접 해 봄 ───────── */
const MJ=[["전기전자","소자, 전자기학, 집적공정, 회로"],["재료·화학","공정, 물성, 물리화학"],["기계","역학, 열유체"],["물리","고체, 양자, 플라즈마"]],NEED=[["공정기술 개선","반도체 원리를 알고 공정을 고치는 능력"],["물리·재료화학 분석","문제의 원인을 원리로 설명하는 능력"],["빅데이터 분석","많은 데이터를 다루고 해석하는 능력"]];
S.push({name:"전공과 역량",part:B,sec:20,steps:2,wait:[4.5,3],html:heads("MAJOR  /  COMPETENCY",[[0,null,[["이 직무에는 ",0],["공정 지식과 데이터 분석",1],["이 함께 필요합니다",0]]]],"요구 역량: 삼성전자 DS부문 2026년 하반기 채용공고 8쪽  /  권장 과목: 삼성전자 DS 직무소개  /  전공은 권장이며 자격 조건이 아님")
 +E(0,box(64,206,508,346),"",{c:"pn",d:.2})+["전공","직무소개에서 권하는 과목"].map((x,i)=>E(0,box([92,226][i],220),x,{c:"j8h",d:.3})).join("")+E(0,box(92,264,452),"",{c:"hl t",d:.3})
 +MJ.map((w,k)=>w.map((x,i)=>E(0,box([92,226][i],284+k*64),x,{c:"j8"+(i?"":" n"),d:.4+k*.15})).join("")).join("")
 +E(0,box(596,206,620,346),"",{c:"pn",d:.9})+E(0,box(620,220),"채용공고의 요구 역량",{c:"j8h",d:1})
 +NEED.map(([a,b],i)=>E(0,box(614,266+i*92,584,82),`<i>${i+1}</i><p><b>${a}</b><span>${b}</span></p>`,{c:"nd9 r",d:1.2+i*.35})).join("")
 +E(1,box(614,450,584,82),`<i>3</i><p><b>${NEED[2][0]}</b><span>${NEED[2][1]}</span></p>`,{c:"nd9 ho z",d:.1})
 +E(1,box(64,570,1152,64),`이 중 <u>빅데이터 분석</u> 역량을 선택해 직접 데이터 분석을 진행해봤습니다`,{c:"go7 ho z",d:.6})});

/* ───────── 10 현직자의 방법: 공식 인터뷰 한 줄 → 현직자의 답 → 힌트 세 개 → 우리 분석 ───────── */
const Q8=[["형태, 유닛, 반복 주기로<br>불량의 범위를 좁힌다","범위를 좁힌다","얕은 웨이퍼의 순서와<br>공정 변수를 하나씩 확인"],["분석 자동화 도구가 추론까지<br>대신 해 주지는 못한다","추론은 엔지니어가 한다","센서 기록을 직접 읽고<br>식각 원리로 추론"],["설비 작업 뒤에는<br>공정의 변경점을 검증한다","바뀐 점은 검증한다","계산한 깊이 손실을<br>실제 측정값과 대조"]],C8=[88,454,868],R8=i=>350+i*76;
S.push({name:"현직자의 방법",part:B,sec:40,steps:4,wait:[5.5,3.5,3.5,3],html:heads("FIELD INTERVIEW  /  현직자 인터뷰",[[0,null,[["현직자는 ",0],["데이터로 좁히고, 직접 판단",1],["합니다",0]]]],"공식 인터뷰: 삼성전자 반도체 뉴스룸 (2024.1.18)  /  만난 현직자: 반도체 현직자, 포토 공정 사례 중심<br>개인의 경험이며 회사 공식 입장이 아님  /  힌트와 적용은 팀의 해석","s2")
 +E(0,box(64,206,1152,98),"",{c:"pn",d:.2})+E(0,box(74,214,140,82),`<img alt="공개본에서 뺀 인터뷰 기사 화면, 출처 표시" src="{{etchnews}}">`,{c:"nw8",d:.4})
 +E(0,box(236,215),`<small>공식 인터뷰  /  메모리사업부 식각 공정 엔지니어</small><b>공정 데이터를 먼저 보고, 추세를 벗어나면 <span class="c">설비를 멈추거나 레시피를 바꿉니다</span></b>`,{c:"of8",d:.5})
 +`<div class="band8"></div>`+["우리가 만난 현직자의 답","얻은 힌트","우리 분석에서"].map((t,c)=>E(0,box(C8[c],314),t,{c:"th h8",d:1.6+c*.08})).join("")+E(0,box(64,349,1152),"",{c:"hl t",d:1.65})
 +Q8.map((r,i)=>r.map((t,c)=>E(i,box(C8[c],R8(i),0,76),c===1?`<div class="h1t"><i>힌트 ${i+1}</i>${t}</div>`:`<div>${t}</div>`,{c:"q8 "+["","","a8"][c],g:i,d:(i?0:1.8)+[0,.4,.9][c]})).join("")+E(i,box(64,R8(i)+76,1152),"",{c:"hl",d:i?.1:1.9})).join("")
 +E(3,box(64,586,1152,50),"그래서 이 방법을 식각 데이터 분석에 직접 적용해 봤습니다",{c:"go7 ho z",d:.2}),
 step(st,el,jump){const b=el.querySelector(".band8");b.style.top=P(R8(Math.min(st,2))+3);b.style.opacity=st>2?0:1;el.querySelectorAll("[data-g]").forEach(e=>e.classList.toggle("dim8",st<3&&+e.dataset.g<st));hideDots(jump)}});

/* ───────── 11 데이터를 고른 이유: HBM 데이터는 쓸 수 없음 → 같은 보쉬 공정 → 공개 실험 88장 → 질문 세 개 ───────── */
// 보쉬 공정: 보호막을 입히고 바닥을 깎는 일을 여덟 번 되풀이해 깊은 구멍을 만든 뒤, 처음부터 다시 보여 준다
const bosch=(g,u)=>{const x=612,y=216,w=204,h=230,X0=x+66,X1=x+138,Y0=y+62,H=18,N=8,CY=1.5,v=u%(N*CY+2.6),p=Math.min(N,v/CY),n=Math.min(N,Math.floor(p)),f=p-n,dep=n<N?clamp(f/.3):1,et=n<N?clamp((f-.34)/.62):0,bot=Y0+(n+et)*H,film=n<N&&f<.34;
 g.save();g.beginPath();g.roundRect(x,y,w,h,14);g.clip();g.fillStyle="#000";g.fillRect(x,y,w,h);g.fillStyle="#1428a0";g.fillRect(x,Y0,w,h);g.fillStyle="#fff";g.fillRect(x,Y0-12,X0-x,12);g.fillRect(X1,Y0-12,w,12);
 const side=(s,X)=>{for(let k=0;k<n+(et>0?1:0);k++){const e=k<n?H:H*et,a=s>0?Y0+k*H:bot-(k<(et>0?1:0)?0:(k-(et>0?1:0))*H+(et>0?H*et:0)),q=s>0?e:-(k===0&&et>0?H*et:H);g.quadraticCurveTo(X-s*7*Math.abs(q)/H,a+q/2,X,a+q)}};
 g.fillStyle="#000";g.beginPath();g.moveTo(X0,Y0);side(1,X0);g.lineTo(X1,bot);side(-1,X1);g.closePath();g.fill();
 if(n||dep){g.strokeStyle="#c79bff";g.lineWidth=4;g.globalAlpha=n?1:dep;for(const [X,s] of [[X0,1],[X1,-1]]){g.beginPath();g.moveTo(X,Y0);for(let k=0;k<n;k++)g.quadraticCurveTo(X-s*7,Y0+(k+.5)*H,X,Y0+(k+1)*H);g.stroke()}if(n<N&&et<.1){g.globalAlpha=dep;g.beginPath();g.moveTo(X0,bot);g.lineTo(X1,bot);g.stroke()}g.globalAlpha=1}
 if(n<N){g.fillStyle=film?"#c79bff":"#fff";for(let i=0;i<11;i++){const q=(u*1.5+i*.381)%1;g.globalAlpha=Math.sin(q*Math.PI)*.95;g.beginPath();g.arc(X0+9+(i*23)%(X1-X0-18),mix(y+40,bot-4,q),2.6,0,7);g.fill()}g.globalAlpha=1;
  g.fillStyle=film?"#c79bff":"#fff";g.beginPath();g.roundRect(x+w/2-46,y+7,92,29,15);g.fill();g.font="700 19px Pretendard";g.textAlign="center";g.fillStyle="#000";g.fillText(film?"보호막":"깎기",x+w/2,y+28)}
 g.restore()};
const B11=[[64,270],[373,458],[870,346]],D9=[["쓰고 싶은 데이터","실제 HBM<br>공정 데이터","기업 내부 자료라<br>사용할 수 없었습니다"],["같은 식각 방식","보쉬 공정","보호막을 입히고<br>바닥을 깎는 일을<br>번갈아 되풀이"],["사용한 데이터","공개된 보쉬 식각 실험","공개된 실리콘 웨이퍼 88장의<br>깊이와 센서 기록을 확보"]];
S.push({name:"데이터를 고른 이유",part:B,sec:25,steps:2,wait:[6,3.5],html:heads("DATA  →  QUESTION",[[0,null,[["공개된 보쉬 식각 실험으로 ",0],["직무를 직접",1],[" 해봤습니다",0]]]],"데이터: Sayyed et al. (2025), A Multi-Model Dataset for BOSCH Plasma-Etching, Zenodo, doi.org/10.5281/zenodo.17122442<br>라이선스: CC BY 4.0 (creativecommons.org/licenses/by/4.0), 원자료를 전처리해 SemINU가 독자적으로 분석  /  삼성전자 HBM의 데이터나 양산 조건이 아님<br>TSV와 보쉬 공정: SemiEngineering (2026.4.22)  /  움직이는 그림은 원리를 보여 주는 개념도  /  웨이퍼 지도: 이 공개 데이터로 그림","s2 s3")
 +D9.map(([a,b,c],i)=>{const [x,w]=B11[i];return E(0,box(x,206,w,250),"",{c:"pn"+(i>1?" bd9":""),d:.3+i*.8})+E(0,box(x+24,216),`<small>${a}</small><b>${b}</b>`,{c:"d9",d:.45+i*.8})+E(0,box(x+24,i===1?296:382),c,{c:"cell d9s",d:.6+i*.8})+(i?E(0,box(x-33,312),"",{c:"ar l",d:.2+i*.8}):"")}).join("")
 +E(0,box(397,408),"TSV를 뚫는 방식",{c:"cell d9s c",d:1.6})
 +svg(G(.7,`<path d="M183 346v-10a15 15 0 0 1 30 0v10" fill="none" stroke="#8b90a0" stroke-width="6"/><rect x="172" y="344" width="52" height="36" rx="7" fill="#8b90a0"/><circle cx="198" cy="358" r="4.5" fill="#fff"/><path d="M198 358v11" stroke="#fff" stroke-width="4"/>`))
 +`<canvas class="cv cb"></canvas>`+E(0,box(999,286,88,88),`<img alt="" src="{{wafer}}">`,{c:"im z wafer",d:2.3})
 +E(1,box(64,467),"현직자의 방법대로 세 가지를 차례로 묻습니다",{c:"th l h8"})
 +WAY.map((w,i)=>E(1,box(X3[i],506,346,122),`<small>${i+1}. ${w}</small><b>${ASK[i]}</b>`,{c:"qs9 ho z",d:.2+i*.35})+(i?E(1,box(X3[i]-41,554),"",{c:"ar l",d:.1+i*.35}):"")).join(""),
 hook(q,t){const c=this.cv??=this.el.querySelector(".cb"),g=fit2(c),u=q(0)-1.2;g.globalAlpha=1;g.clearRect(0,0,1280,720);if(u<=0){this.t0=t;return}if(st===0||this.t0==null)this.t0=t-(u<900?u:6);bosch(g,t-this.t0)} // 단계가 넘어가도 멈추거나 튀지 않게 시작한 때부터 잰다
});

/* 장면을 잇는 움직임 */
const MYLINK={
 "5>6":()=>{fly("bl",[881,250,300,128,10],[94,272,240,150,10],{dur:.9,bg:[KEY,KEY]});fly("cy",[1008,250,46,84],[191,272,46,84],{dur:.9,bg:["#000","#000"]})},
 "7>8":()=>fly("bl",[400,206,816,430,20],[64,206,1152,346,20],{dur:.8,bg:[CARD,CARD]}),
 "8>9":()=>fly("bl",[76,406,1128,66,20],[596,206,620,346,20],{dur:.8,bg:[KEY,CARD]}),
 "9>10":()=>fly("bl",[614,450,584,82,16],[64,206,1152,98,20],{dur:.8,bg:[KEY,CARD]}),
 "10>11":()=>B11.forEach(([x,w],n)=>fly("bl",[454,364+n*76,390,48,12],[x,206,w,250,20],{d:n*.09,dur:.75,bg:[CARD,CARD]})),
 "11>12":()=>fly("bl",[64,506,346,122,20],[64,206,1152,84,20],{dur:.85,bg:[KEY,CARD]})};
