/* KSA와 GAP 파트: 24~27번 네 페이지. 좌표는 1280×720 기준 픽셀이다. 공통 함수(E, ttl, svg, path 등)는 common.js 의 것을 쓴다
   16번과 18번은 같은 표를 쓴다: 왼쪽에 줄 이름, 오른쪽에 K·S·A 세 칸 */
const so=(a,b)=>`data-s="${a}"${b==null?"":` data-o="${b}"`}`;
const heads=(k,t,s)=>`<div class="k" data-s="0">${k}</div>`+ttl(0,t)+`<div class="src" data-s="0" style="--d:.5s">${s}</div><div class="no"></div>`;
const XC=[202,546,890],WC=326,LET=[["K","지식"],["S","기술"],["A","태도"]];
// 두 쪽이 함께 쓰는 틀: K·S·A 이름, 줄 이름 세 개, 줄 사이 화살표
const grid=rows=>LET.map(([k,t],i)=>E(0,box(XC[i]+4,194),`<b>${k}</b>${t}`,{c:"kh",d:.3+i*.12})).join("")+E(0,box(64,254,1152),"",{c:"hl t",d:.3})
 +[[264,68],[342,186],[542,54]].map(([y,h],i)=>E(i?1:0,box(64,y,130,h),`<div>${rows[i]}</div>`,{c:"rl",d:i?.1+i*.15:.4})).join("")+[353,489].map((y,i)=>E(1,box(64+65-17.5,y-16)+"width:3.5rem;height:5.8rem;","",{c:"ar dn",d:.1+i*.15})).join("");
const need=(a,b,i,c="")=>E(0,box(XC[i],264,WC,68),`<b>${a}</b>${b?`<span>${b}</span>`:""}`,{c:"nd "+c,d:.55+i*.25});
const got=(t,i)=>E(i+1,box(XC[i],542,WC,54),t,{c:"gt ho z",d:1.5});

/* ───────── 16 KSA: 직무가 요구하는 것 → 직접 해본 것 → 얻은 역량 ───────── */
const JOBS={{jobs}},asked=n=>`비교한 직무 ${JOBS.cols.length}개 중 ${Object.keys(JOBS.comp.find(c=>c[0]===n)[1]).length}개에 적힘`;
const FLAG="{{flags}}",BAR=[["계산","{{calc}}"],["실측","{{loss}}"]];
const DID=[["깊이 = 속도 × 시간","식각 깊이가 정해지는 원리를 정리"],[`얕아진 <span class="wn">21장</span>의 원인을 좁힘`,"식각 시간이 3.227초 짧음을 계산"],["계산과 실측을 대조","얕아진 깊이가 맞는지 다시 확인"]];
const PIC=[
 E(1,box(XC[0]+28,358,270,92),"",{c:"si",d:.3})+[26,50,78].map((h,i)=>E(1,box(XC[0]+72+i*80,358,24,h),"",{c:"gw hole",d:.5+i*.25}).replace("--d","transition-duration:.7s!important;--d")).join(""),
 svg([...FLAG].map((f,i)=>{const x=XC[1]+27+Math.floor(i/4)*13,y=371+i%4*22;return`<circle data-s="2" cx="${x}" cy="${y}" r="5" fill="#a9b3de" style="--d:${(.25+i*.006).toFixed(2)}s"/>`+(+f?`<circle data-s="2" cx="${x}" cy="${y}" r="6" fill="var(--warn)" style="--d:${(.95+i*.006).toFixed(2)}s"/>`:"")}).join("")),
 BAR.map(([t,v],i)=>E(3,box(XC[2]+24,364+i*44),t,{c:"bl8",d:.3+i*.3})+E(3,box(XC[2]+72,362+i*44,+v*360,32),"",{c:"fill br"+i,d:.4+i*.4})+E(3,box(XC[2]+82+v*360,364+i*44),v+" μm",{c:"bl8 n",d:.9+i*.4})).join("")];
S.push({name:"KSA",part:D4,sec:35,steps:4,wait:[3,3.2,3.2,4],html:heads("JOB  →  K·S·A",[["직무를 직접 해보며 ",0],["K·S·A",1],["를 쌓았습니다",0]],"요구 역량: 12쪽의 공통 역량 표, 현직자 인터뷰  /  데이터: 공개 BOSCH 식각 실험  /  개인별 평가가 아님")
 +grid(["직무가<br>요구하는 것","직접<br>해본 것","얻은<br>역량"])
 +[["공정·소자 이해",asked("공정·소자 이해")],["데이터·통계 분석",asked("데이터·통계 분석")],["엔지니어의 추론","힌트 2. 추론은 엔지니어가 한다"]].map(([a,b],i)=>need(a,b,i)).join("")
 +DID.map(([a,b],i)=>E(i+1,box(XC[i],342,WC,186),`<b>${a}</b><span>${b}</span>`,{c:"did pn z",d:.1})+PIC[i]).join("")
 +["깊이 차이를 공정 원리로 설명","데이터에서 원인을 좁히기","판단을 실측으로 확인"].map(got).join("")
 +E(3,"top:61.3rem;",`조사, 해석, 분석, 제작을 나눠 맡고 하나로 통합하며 쌓은 <span class="c">팀의 역량</span>입니다`,{c:"end",d:2})});

/* ───────── 17 팀: 직무 분석 → 공정 해석 → 데이터 분석 → 제작. 이름과 전공은 team.json에만 적는다 ───────── */
const TEAM={{team}},ICO=[
 x=>`<rect x="${x-23}" y="226" width="46" height="58" rx="6" fill="#fff" stroke="var(--key)" stroke-width="4"/><path d="M${x-12} 243H${x+12}M${x-12} 255H${x+12}M${x-12} 267H${x+3}" stroke="var(--key)" stroke-width="4" stroke-linecap="round"/>`,
 x=>`<rect x="${x-40}" y="244" width="80" height="42" rx="6" fill="var(--key)"/><rect x="${x-11}" y="244" width="22" height="27" fill="#000"/>${[-22,0,22].map(d=>`<path d="M${x+d} 222v13" stroke="var(--warn)" stroke-width="4" stroke-linecap="round"/>`).join("")}`,
 x=>`<path d="M${x-36} 222V284H${x+38}" fill="none" stroke="#3b3f4a" stroke-width="4" stroke-linecap="round"/>${[[-20,30],[0,44],[20,18]].map(([d,h],i)=>`<rect x="${x+d-7}" y="${280-h}" width="14" height="${h}" rx="3" fill="${i===2?"var(--warn)":"var(--key)"}"/>`).join("")}`,
 x=>`<rect x="${x-40}" y="224" width="80" height="50" rx="6" fill="var(--key)"/><path d="M${x-8} 237l18 12l-18 12Z" fill="#fff"/><path d="M${x-18} 285H${x+18}" stroke="#3b3f4a" stroke-width="4" stroke-linecap="round"/>`];
S.push({name:"팀 역할",part:D4,sec:20,steps:2,wait:[5,3],html:heads("TEAM  /  전공과 역할",[["네 명이 전공을 살려 ",0],["역할을 나눠",1],[" 진행했습니다",0]],"팀원마다 주로 맡은 일과, 그 일에 쓴 대표 역량을 적음")
 +TEAM.map((m,i)=>{const x=64+i*296,d=.3+i*.45;return E(0,box(x,206,264,360),"",{c:"pn",d})+E(0,"inset:0;transform:none;",svg(ICO[i](x+132)),{d:d+.1})
  +E(0,box(x,294,264),`<b>${m.name}</b>${m.lead?"<i>팀장</i>":""}`,{c:"tn",d:d+.1})+E(0,box(x,344,264,60),`<p>${m.major}</p>`,{c:"tm",d:d+.15})+E(0,box(x+24,412,216),"",{c:"hl",d:d+.15})
  +E(0,box(x,420,264),m.role,{c:"tr4",d:d+.2})+E(0,box(x,464,264),m.did,{c:"tm",d:d+.25})+E(0,box(x+42,527,180,30),`<b>역량</b>${m.skill}`,{c:"cp6",d:d+.3})+(i?E(0,box(x-29,361),"",{c:"ar l",d:d-.05}):"")}).join("")
 +E(1,box(64,578,1152,58),"직접 해보니 <u>부족한 점</u>도 보였고, 세 가지로 채우려고 합니다",{c:"tb ho z",d:.1})});

/* ───────── 18 GAP: 해보니 부족한 것 → 채울 방법 → 할 수 있게 되는 것 ───────── */
// ADsP 시험은 데이터 이해 10, 데이터분석 기획 10, 데이터분석 30문항이다
const lens=(x,y)=>svg(`<g data-s="1" style="--d:.7s"><rect x="${x}" y="${y}" width="74" height="70" rx="6" fill="#c9d0ea"/><rect x="${x+27}" y="${y}" width="20" height="34" fill="#000"/><path d="M${x+27} ${y+38}V${y+62}H${x+47}V${y+38}" fill="none" stroke="var(--warn)" stroke-width="2.5" stroke-dasharray="5 4"/><circle cx="${x+42}" cy="${y+42}" r="27" fill="#ffffff66" stroke="var(--key)" stroke-width="5"/><path d="M${x+62} ${y+62}L${x+80} ${y+80}" stroke="var(--key)" stroke-width="9" stroke-linecap="round"/></g>`);
const PLAN=[`<b>반도체 공정기술<br>학부 연구생</b><span>점화 문제와 반도체<br>공정기술을 깊이 이해</span>`,
 `<b><big>ADsP</big>데이터분석 준전문가</b><span>통계적 공정관리·실험계획법을<br>통한 수율 개선 방안 학습</span>`,
 `<b>외부 공정실습·인턴</b><em>2027년 상반기 계획</em>`];
S.push({name:"GAP",part:D4,sec:45,steps:4,wait:[3.4,3.4,3.4,4],html:heads("GAP  →  PLAN",[["해보니 부족한 점은 ",0],["세 가지로",1],[" 채웁니다",0]],"ADsP: 한국데이터산업진흥원 시험 안내 (2026.12.26 확인)  /  실습 예: 렛유인 서울테크노파크 공정실습 (식각 실습이 있는 과정의 예)  /  준비계획(안)")
 +[[1,0],[2],[3]].map((k,i)=>k.map((n,q)=>E(i+1,box(XC[i]+98+q*118,203,110,42),TEAM[n].name,{c:"who",d:.1+q*.15})).join("")).join("") // 제목 옆에 담당 팀원
 +grid(["한계점","보완 방법","할 수 있게<br>되는 것"])
 +["점화가 실패한 이유는<br>아직 밝히지 못함","분석 결과를 다른 조건과<br>장비에서 확인하지 못함","제안한 개선안을 실제<br>장비로 검증하지 못함"].map((t,i)=>need(t,"",i,"gp")).join("")
 +PLAN.map((t,i)=>E(i+1,box(XC[i],342,WC,186),t,{c:"pl pn z",d:.1})).join("")
 +lens(XC[0]+226,430)
 +[[0,10,"#a9b3de"],[10,10,"#7f8dcf"],[20,30,"var(--key)"]].map(([a,n,c],i)=>E(2,box(XC[1]+18+a*5.8,474,n*5.8-3,12)+`background:${c};border-radius:.4rem;`,"",{d:.7+i*.2})).join("")+E(2,box(XC[1]+18,490),"50문항 중 30문항이 데이터 분석",{c:"bl8 s",d:1.2})
 +E(3,box(XC[2]+18,434,140,84),`<img alt="공개본에서 뺀 공정실습 사진, 출처 표시" src="{{practice}}">`,{c:"pr15",d:.5})+E(3,box(XC[2]+170,431),"점화와 식각<br>시간을 장비로<br>직접 확인",{c:"tx15",d:.7})
 +["장비 신호로 점화 원인을 검증","개선 효과를 통계로 검증","부작용까지 확인하는 태도"].map(got).join("")
 +E(3,"top:61.3rem;",`데이터와 현장을 함께 아는 <span class="c">공정기술 엔지니어</span>가 되겠습니다`,{c:"end",d:2})});

/* ───────── 19 마무리: 발표를 다섯 줄로 정리한 뒤 다짐만 남는다 ───────── */
S.push({name:"마무리",tone:"black",part:D4,sec:20,steps:2,wait:[5,3],html:`<div class="photo" style="background-image:url({{photo}})"></div><div class="glint"></div><div class="k" data-s="0" data-o="1">CONCLUSION</div>`+ttl(0,[["직무를 분석하고, ",0],["직접 수행했습니다",1]],1)
 +[["산업","D램과 HBM을 조사해 <b>식각 공정의 문제</b>를 선정"],["직무","공정의 변화를 확인하고, <b>원인을 찾아 개선</b>"],["분석","웨이퍼 88장 중 21장에서 <b>식각 시간 3.227초 부족</b> 확인"],["개선","<b>점화 실패 경고</b>와 <b>식각 시간 보정</b> 제안"],["성장","연구, 자격증, 공정실습으로 <b>부족한 역량 보완</b>"]].map(([a,b],i)=>E(0,box(64,250+i*80),`<span class="pill">${a}</span><span class="fw">${b}</span>`,{c:"l big",d:.6+i*.45,o:1}).replace('style="','style="font-size:2.9rem;')).join("")
 +ttl(1,[["원인을 찾고,",0]]).replace("<h1",'<h1 style="top:22rem;font-size:7.6rem"')+ttl(1,[["공정을 개선하는",1]]).replace("<h1",'<h1 style="top:33rem;font-size:7.6rem"')
 +E(1,box(64,466),"반도체 공정기술 엔지니어가 되겠습니다",{c:"fe",d:.9})
 +`<div class="src" data-s="0">삼성전자 메모리사업부 반도체공정기술 직무분석  /  SemINU  /  인물은 생성 이미지</div><div class="no"></div>`});

/* 장면을 잇는 움직임 */
const MYLINK={
 "18>19":()=>XC.forEach((x,n)=>fly("bl",[x,542,WC,54,14],[64,250+(n+2)*80,84,36,18],{d:n*.08,dur:.85,bg:[KEY,KEY]}))};
