/* 데이터 파트 최종본: 12~15번 네 페이지. 좌표는 1280×720 기준 픽셀이다. 공통 함수(E, ttl, T, path 등)는 common.js 의 것을 쓴다
   단위: 깊이·손실 μm, 시간 초, 속도 μm/초, 변화율 %. 실측값은 소수 3자리, 속도는 화면에 4자리(계산은 data.json의 6자리 값으로 한다), 6초 사이클 구성은 1자리, 장수와 횟수는 정수 */
// 단계마다 바뀌는 머리. 각 항목은 [시작 단계, 끝 단계(없으면 null), 내용]
const so=(a,b)=>`data-s="${a}"${b==null?"":` data-o="${b}"`}`;
const heads=(ks,ts)=>ks.map(([a,b,k])=>`<div class="k" ${so(a,b)}>${k}</div>`).join("")+ts.map(([a,b,p])=>ttl(a,p,b).replace("<h1",a?"<h1 style='--td:.35s'":"<h1")).join("")+'<div class="no"></div>';
// 오른쪽 위 이름표는 6쪽의 확인 → 원인 → 개선, 왼쪽 위 이름표는 10쪽에서 얻은 현직자 힌트
const WAY=["확인","원인","개선"],job=k=>`<div class="job">${WAY.map((t,i)=>`<span class="${i===k?"on":""}">${i+1}. ${t}</span>`).join("")}</div>`;
const hint=(s,o,n)=>E(s,box(414,87),`<b>현직자 힌트 ${n}</b>${["범위를 좁힌다","추론은 엔지니어가 한다","바뀐 점은 검증한다"][n-1]}`,{c:"hnt l",d:.6,o});
const jobs=a=>a.map(([s,o,k])=>job(k).replace('class="job"',`class="job" ${so(s,o)}`)).join("");
const sg=(v,f)=>(v<0?"−":v>0?"+":"")+Math.abs(v).toFixed(f),grp=f=>DATA.w.filter(r=>r[8]===f),avg=a=>a.reduce((x,y)=>x+y,0)/a.length;
const end=(s,y,t,o={})=>E(s,`top:${P(y)};`,t,{c:"end",...o});
// 원인이라면 → 실제로는 → 그래서
const why=(s,y,h,rows,d,gap=.9)=>rows.map(([a,b],i)=>E(s,box([64,462,860][i],y,356,h),`<small>${a}</small><b>${b}</b>`,{c:"wy z "+(i>1?"ho":"pn"),d:d+i*gap})+(i?E(s,box([,428,826][i],y+h/2-13),"",{c:"ar l",d:d+i*gap-.15}):"")).join("");
const RR=(g,x,y,w,h,r,c)=>{g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()};
const TX=(g,t,x,y,px,c="#000",al="center")=>{g.font=`700 ${px}px Pretendard`;g.textAlign=al;g.fillStyle=c;g.fillText(t,x,y)};
const BLUE="#1428a0",WARN="#c83c08",GRAY="#a7abb8";
// 그래프의 축. xs, ys는 [위치, 눈금 글자]. in이면 가로축 이름을 눈금과 같은 줄에 둔다
const axis=(s,x0,y0,x1,y1,xs,ys,xn,yn,d,m="")=>E(s,"inset:0;transform:none;",svg(ys.map(([y])=>`<path d="M${x0} ${y}H${x1}" stroke="#d3d7e4"/>`).join("")+`<path d="M${x0} ${y0}V${y1}H${x1}" fill="none" stroke="#3b3f4a" stroke-width="2"/>`+xs.map(([x])=>`<path d="M${x} ${y1}v5" stroke="#3b3f4a" stroke-width="2"/>`).join("")),{d})
 +ys.map(([y,t])=>E(s,box(x0-68,y-12,60),t,{c:"xt rt",d})).join("")+xs.map(([x,t])=>E(s,box(x-60,y1+(m==="in"?3:5),120),t,{c:(m==="b"?"gt":"xt")+" ct",d})).join("")
 +(xn?E(s,box(x0,y1+(m==="in"?3:m==="b"?31:27),x1-x0),xn,{c:"xl ct",d}):"")+(yn?E(s,box(x0-52,y0-(m==="b"?33:26)),yn,{c:"xl",d}):"");

/* ───────── 12 문제: 기준선보다 더 얕은 21장 ───────── */
// 이어서 깎은 웨이퍼 네 장: Lot 1의 3~6번. 5번이 얕은 21장에 들지만 여기서는 따로 표시하지 않는다
const W4=DATA.w.filter(r=>r[0]===1&&r[1]>2&&r[1]<7).map(r=>[r[1],r[2],r[3]]),PD=d=>{const a=W4.map(r=>r[1]),lo=Math.min(...a),hi=Math.max(...a);return 74+(d-lo)/(hi-lo)*68};
// ds: [깊이(px), 문제 웨이퍼=1]. 덜 깎인 몫은 정상이면 옅은 파랑, 문제면 주황으로 채운다
const fourW=(g,x0,ds,u)=>{const y=360,D0=142*clamp(u/2.4);ds.forEach(([d,bad],i)=>{const x=x0+i*112,c=x+50,D=Math.min(d,D0);RR(g,x,y,100,176,12,BLUE);g.fillStyle="#000";g.fillRect(c-23,y,46,D);
  if(u>0&&D<d)for(let n=0;n<5;n++){const v=(u*1.7+n*.27)%1;g.globalAlpha=Math.sin(v*Math.PI);g.fillStyle="#fff";g.beginPath();g.arc(c-15+(n*13)%31,mix(y-16,y+D-4,v),2.4,0,7);g.fill();g.globalAlpha=1}
  const k=clamp((u-2.6)/.5);if(d<139&&k){g.globalAlpha=k;g.fillStyle=bad?"#ff7a3d":"#8d9be0";g.fillRect(c-23,y+d,46,142-d);if(bad){g.strokeStyle=WARN;g.lineWidth=5;g.beginPath();g.roundRect(x-5,y-5,110,186,15);g.stroke()}g.globalAlpha=1}});
 const k=clamp((u-2.4)/.5);if(k){g.strokeStyle="#000";g.lineWidth=2;g.setLineDash([7,6]);g.beginPath();g.moveTo(x0-10,y+142);g.lineTo(x0-10+(ds.length*112+4)*k,y+142);g.stroke();g.setLineDash([])}
 g.strokeStyle="#3b3f4a";g.lineWidth=2.5;g.beginPath();g.moveTo(x0-32,y+4);g.lineTo(x0-32,y+138);g.moveTo(x0-38,y+132);g.lineTo(x0-32,y+139);g.lineTo(x0-26,y+132);g.stroke()};
// Lot 1개 = 웨이퍼 10장. 아래 그림에 나오는 3~6번째만 진하게 칠한다
const lot10=(g,u)=>{for(let n=1;n<=10;n++){const k=eo((u-n*.12)/.5);if(k<=0)continue;const x=378+(n-1)*45,on=n>2&&n<7;g.globalAlpha=k;g.fillStyle=on?BLUE:"#c5cdee";g.beginPath();g.arc(x,248,19*k,0,7);g.fill();TX(g,n,x,255.5,21,on?"#fff":BLUE)}g.globalAlpha=1};
// 순번에 따른 깊이. 위가 웨이퍼 표면, 아래로 갈수록 깊다
const HN=n=>170+(n-1)*70,DY=d=>284+(d-42.75)*139,TRD=n=>DATA.base+DATA.trend[0]*(n-1)+DATA.trend[1]*(n-1)**2,jit=d=>((d.lot*7)%10-4.5)*3.2;
const curve=f=>[...Array(37)].map((_,i)=>`${i?"L":"M"}${HN(1+i/4).toFixed(1)} ${DY(f(1+i/4)).toFixed(1)}`).join("");
const f3=v=>v.toFixed(3),N3=k=>f3(DATA.v[k]),f4=v=>v.toFixed(4);
S.push({name:"문제: 기준선보다 얕은 21장",part:PT,sec:45,steps:3,wait:[8,6,6],html:heads([[0,null,q9(0)]],
  [[0,1,[["문제 정의: 같은 레시피인데 ",0],["깊이가 다릅니다",1]]],[1,2,[["정상 웨이퍼도 공정이 진행될수록 ",0],["서서히",1],[" 식각 깊이가 얕아집니다",0]]],[2,null,[["웨이퍼 21장은 기준선보다 ",0],[`평균 ${N3("loss")} μm`,1],[" 더 얕았습니다",0]]]])+jobs([[0,null,0]])+hint(2,null,1)
 // 12-1 예상과 실제
 +wrap(0,1,E(0,box(64,206,1152,84),"",{c:"pn",d:.1})+E(0,box(88,231),"<b>Lot 1개</b> = 웨이퍼 10장",{c:"pt lt",d:.2})+E(0,box(842,215,370),"모두 같은 레시피(설정값)로<br>1번째부터 차례로 깎았습니다",{c:"gt lr",d:1.5})
  +E(0,box(64,304,564,302),"",{c:"pn",d:1.7})+E(0,box(652,304,564,302),"",{c:"pn co2",d:1.8})
  +E(0,box(88,312),`<b>예상</b>: 이론적 식각 깊이는 모두 같아야 합니다`,{c:"pt",d:1.9})+E(0,box(676,312),`<b>실제</b>: 특정 웨이퍼들이 더 얕은 경향이 있습니다`,{c:"pt co",d:2})+E(0,box(64,670),"Lot 1의 3~6번째 웨이퍼, 차이를 크게 그림",{c:"xt",d:2.1})
  +`<canvas class="cv c0"></canvas>`+[[80,0],[668,1]].map(([x])=>E(0,box(x-8,500,60),"깊이<br>(μm)",{c:"xt ct",d:2.1})).join("")
  +[0,1].map(b=>W4.map(([n,y],i)=>E(0,box((b?719:131)+i*112,540,110),`<small>${n}번째</small>${b?f3(y):"같음"}`,{c:"vl",d:4.3+(b?i*.12:0)})).join("")).join("")
  +end(0,626,`어떤 차이를 정상적인 변화로 보고, <span class="c">어떤 차이를 문제로 판단</span>할 수 있을까요?`,{d:5.2}))
 // 12-2, 12-3 순번에 따른 깊이와 기준선
 +wrap(1,3,E(1,"inset:0;transform:none;",svg(`<path d="M130 232H844V528a14 14 0 0 1-14 14H144a14 14 0 0 1-14-14Z" fill="#cfd6f0"/>`+[...Array(10)].map((_,n)=>`<rect x="${HN(n+1)-24}" y="230" width="48" height="${(DY(TRD(n+1))-230).toFixed(1)}" fill="#fff"/>`).join("")+`<path d="M124 254q15-12 30 0${"t30 0".repeat(23)}" fill="none" stroke="#fff" stroke-width="9"/>`),{d:.2})
  +axis(1,130,268,844,542,[...Array(10)].map((_,n)=>[HN(n+1),n+1]),[43,43.5,44,44.5].map(v=>[DY(v),v.toFixed(1)]),"처리 순서 (번째)","",.3)+E(1,box(64,199),`<b>깊이 (μm)</b> 아래로 갈수록 깊음, Lot(웨이퍼 묶음) 차이는 뺀 값`,{c:"xt",d:.4})
  +svg(path(1,1.9,1.4,curve(TRD),"var(--key)",'stroke-width="5"')+path(2,.7,1,curve(n=>TRD(n)-DATA.v.loss),"var(--warn)",'stroke-width="5"'))
  +E(1,box(700,478),"정상",{c:"pl z",d:1.4})+E(2,box(364,284),"얕은 21장",{c:"pl w2 z",d:1.5})
  +E(1,box(868,206,348,168),`<em>정상 67장</em><b>${f3(TRD(1)-TRD(10))} μm 서서히 얕아짐</b><span>1번째 ${f3(TRD(1))} μm<br>10번째 ${f3(TRD(10))} μm</span>`,{c:"gd pn r",d:1.6})
  +E(1,box(868,386,348,164),`<small>예상 깊이 (기준선)</small><b>이 순서의 웨이퍼라면<br>나와야 하는 깊이</b>`,{c:"bs ho r",d:2.6,o:2})
  +E(2,box(868,386,348,164),`<em>얕은 21장</em><b>평균 ${N3("loss")} μm 더 얕음</b><span>장비 기록으로 나눈 21장 (14쪽)<br>모두 얕음, Lot·순번 영향 제외</span>`,{c:"gd pn co2 r",d:.9})
  +end(1,616,`10개 Lot에서 모두 반복되어, <span class="c">예상 깊이</span>를 계산할 수 있습니다`,{d:2.8,o:2})
  +E(1,box(64,660),"중간 세정 없이 10장을 연달아 깎은 데이터  /  ‘정상’은 합격 판정이 아니라 비교 기준이라는 뜻입니다",{c:"xt ln",d:3.6,o:2})+end(2,616,`정상은 조금씩, 21장은 <span class="c">갑자기</span> 얕아졌습니다. <span class="c">왜 더 얕은지</span> 찾아야 합니다`,{d:2.6})),
 hook(q,t){const c=this.cv??=this.el.querySelector(".c0");c.style.opacity=st?0:1;if(st)return;const g=fit2(c),u=q(0);g.globalAlpha=1;g.clearRect(0,0,1280,720);
  lot10(g,u-.3);if(u>1.7){g.globalAlpha=1;fourW(g,136,W4.map(()=>[142,0]),u-2.1);fourW(g,724,W4.map(([,d])=>[PD(d),0]),u-2.1)}},
 step(k,el,jump){hot(k===2?1:0,jump);if(!k)setDots(d=>({x:HN(d.n)+jit(d),y:250,a:0,s:5}),{jump:true});else setDots(d=>d.r&&k<2?{x:HN(d.n)+jit(d),y:DY(DATA.base+d.adj+DATA.v.loss),a:0,s:6}:{x:HN(d.n)+jit(d),y:DY(DATA.base+d.adj),a:.95,s:d.r?8:5},{jump,dur:.9,stg:.4})}});

/* ───────── 13 원리와 좁히기 ───────── */
// 가스만 있을 때(rf=0)와 RF까지 켜졌을 때(rf=1)의 챔버. dep는 0~1의 식각 진행
const chamber=(g,x,w,rf,dep,t)=>{const y=206,h=262,Y0=y+158,c=x+(rf?w*.6:w/2),d=rf?10+dep*78:10,k=rf?70:46;g.save();g.beginPath();g.roundRect(x,y,w,h,20);g.clip();g.fillStyle="#000";g.fillRect(x,y,w,h);
 if(rf){const z=g.createRadialGradient(c,y+52,10,c,y+52,330);z.addColorStop(0,`rgba(130,150,255,${.86+.12*Math.sin(t*9)})`);z.addColorStop(.55,"rgba(60,80,220,.5)");z.addColorStop(1,"rgba(20,40,160,0)");g.fillStyle=z;g.fillRect(x,y,w,Y0-y);
  g.lineWidth=5;for(let i=-3;i<4;i++){g.strokeStyle="#fff";g.shadowColor="#a9b9ff";g.shadowBlur=18;g.beginPath();g.arc(c+i*46,y+20,10,0,7);g.stroke()}g.shadowBlur=10;g.lineWidth=2.4;for(let i=0;i<4;i++){const s=Math.floor(t*7+i*2.3),r=n=>Math.abs(Math.sin(s*12.9+n*78.2+i*37.7))%1;if((s+i)%3===0)continue;let a=c+(i-1.5)*82;g.globalAlpha=.85;g.beginPath();g.moveTo(a,y+32);for(let n=1;n<5;n++)g.lineTo(a+(r(n)-.5)*42,y+32+n*22);g.stroke()}g.shadowBlur=0;g.globalAlpha=1}
 g.fillStyle=BLUE;g.fillRect(x,Y0,w,h);g.fillStyle="#fff";g.fillRect(x,Y0-14,c-k-x,14);g.fillRect(c+k,Y0-14,w,14);g.fillStyle="#000";g.fillRect(c-k,Y0-14,2*k,14+d);
 for(let i=0;i<34;i++){if(rf){const u=(t*.8+i*.381)%1,py=mix(y+40,Y0+d-6,u**1.3),px=c+((i*53)%(2*k-16)-k+8)*(1+clamp((Y0-20-py)/90)*1.5);g.globalAlpha=Math.sin(u*Math.PI);g.fillStyle="#fff";g.beginPath();g.arc(px,py,3.4,0,7);g.fill()}
  else{const px=x+((i*173.3+t*34*(1+(i*7%5)*.16))%(w+30))-15,py=y+56+(i*47.7)%82+Math.sin(t*1.5+i*1.9)*6;g.globalAlpha=.8;g.fillStyle=GRAY;g.beginPath();g.arc(px,py,4.4,0,7);g.fill()}}
 g.restore()};
const V3=k=>f4(DATA.v[k]);
// 가스레인지: 가스만 나오는 때(on=0)와 불이 붙은 때(on=1)
const stove=(x,y,on)=>`<rect x="${x}" y="${y+58}" width="96" height="14" rx="5" fill="#3b3f4a"/><rect x="${x+22}" y="${y+46}" width="52" height="12" rx="4" fill="#8b90a0"/>`+(on?[30,48,66].map((c,i)=>{const h=i===1?44:32;return `<path d="M${x+c} ${y+45-h}c9 ${h*.4} 11 ${h*.55} 11 ${h*.72}a11 ${h*.28} 0 0 1-22 0c0-${h*.17} 2-${h*.32} 11-${h*.72}Z" fill="${WARN}"/><path d="M${x+c} ${y+45-h*.5}c4 ${h*.2} 5 ${h*.26} 5 ${h*.34}a5 ${h*.15} 0 0 1-10 0c0-${h*.08} 1-${h*.14} 5-${h*.34}Z" fill="#ffd9a0"/>`}).join(""):[[30,34],[44,22],[56,36],[68,20],[36,10],[60,6]].map(([a,b])=>`<circle cx="${x+a}" cy="${y+b}" r="4" fill="${GRAY}"/>`).join(""));
// 같은 값끼리 옆으로 늘어놓은 점
const swarm=(v,bin,cx,gap,maxw)=>{const c={},n={};v.forEach(x=>{const b=Math.round(x/bin);n[b]=(n[b]||0)+1});return v.map(x=>{const b=Math.round(x/bin),i=c[b]=(c[b]??-1)+1;return cx+(i-(n[b]-1)/2)*Math.min(gap,maxw/n[b])})};
const G2=p=>DATA.w.map((r,k)=>[r,k]).filter(([r])=>r[3]===p),SPY=v=>502-(v-.1)*41600,TMY=v=>355+(431-v)*22.7;
const SPX={},TMX={};[0,1].forEach(p=>{const a=G2(p);swarm(a.map(([,k])=>DATA.w3[k][1]),.0002,[252,492][p],10,180).forEach((x,n)=>SPX[a[n][1]]=x);swarm(a.map(([,k])=>DATA.w3[k][0]),.3,[840,1080][p],9,196).forEach((x,n)=>TMX[a[n][1]]=x)});
const MS=[DATA.v.rate0,DATA.v.rate1],MT=[DATA.v.sec0,DATA.v.sec1];
S.push({name:"원리와 좁히기",part:PT,sec:50,steps:2,wait:[7,9],html:heads([[0,null,q9(1)]],
  [[0,1,[["식각되려면 ",0],["가스와 RF 전력",1],["이 모두 필요합니다",0]]],[1,null,[["21장의 실제 식각 시간은 ",0],[`평균 ${N3("dsec")}초`,1],[" 짧았습니다",0]]]])+jobs([[0,null,1]])+hint(1,null,1)
 // 13-1 식각의 조건과 가스레인지 비유
 +wrap(0,1,`<canvas class="cv c0"></canvas>`+E(0,box(86,216),"SF6 가스만",{c:"cap",d:.3})+E(0,box(552,254),`<small>SF6 가스 +</small>RF 전력`,{c:"cap rf l",d:.6})
  +E(0,box(316,408,166),"식각 안 됨",{c:"vd no2 z",d:1.6})+E(0,box(1048,408,146),"식각됨",{c:"vd ok z",d:2.4})
  +E(0,box(64,476,440,88),`<b><span class="co">식각되지 않습니다</span></b><span>SF6가 실리콘과 거의 반응하지 않음</span>`,{c:"rl pn",d:.8})
  +E(0,box(528,476,688,88),`<b>플라즈마가 만들어져 식각됩니다</b><span>전력이 SF6를 쪼개 실리콘을 깎는 입자를 만듦</span>`,{c:"rl ho",d:1.6})
  +E(0,box(64,574,440,94),"",{c:"pn",d:2.8})+E(0,"inset:0;transform:none;",svg(stove(88,585,0)),{d:2.9})+E(0,box(204,585),`<b>가스레인지</b>도 가스만<br>나와서는 안 되고`,{c:"sv",d:2.9})
  +E(0,box(528,574,688,94),"",{c:"pn",d:3.6})+E(0,"inset:0;transform:none;",svg(stove(552,585,1)),{d:3.7})+E(0,box(672,597),`<b class="c">불이 붙어야</b> 합니다 <i>= 플라즈마 점화</i>`,{c:"sv big",d:3.7}))
 // 13-2 깊이 = 속도 × 시간, 두 무리의 속도와 시간
 +wrap(1,2,[[64,"깊이",`${N3("depth0")} μm`],[472,"속도",`${V3("rate0")} μm/초`],[880,"시간",`${N3("sec0")}초`]].map(([x,a,b],i)=>E(1,box(x,206,336,70),`<b>${a}</b><u>${b}</u>`,{c:"fq pn z",d:.3+i*.3})).join("")+E(1,box(415,212),"=",{c:"op",d:.5})+E(1,box(824,212),"×",{c:"op",d:.8})
  +[["식각 속도","깊이 ÷ 식각 시간",64,"속도 (μm/초)",[.1,.101,.102,.103].map(v=>[SPY(v),v.toFixed(3)])],["식각 시간","실제로 깎은 시간",652,"시간 (초)",[425,427,429,431].map(v=>[TMY(v),v])]].map(([a,b,x,yn,ys],i)=>E(1,box(x,284,564,268),"",{c:"pn",d:1.2+i*.1})+E(1,box(x+24,286),`<b>${a}</b><span>${b}</span>`,{c:"vn",d:1.4+i*.1})+axis(1,x+74,350,x+544,510,[[x+188,"정상 67장"],[x+428,`<span class="co">문제 21장</span>`]],ys,"",yn,1.5+i*.1,"b")).join("")
  +[0,1].map(m=>E(1,"inset:0;transform:none;",svg(DATA.w.map((r,k)=>`<circle cx="${(m?TMX:SPX)[k].toFixed(1)}" cy="${(m?TMY(DATA.w3[k][0]):SPY(DATA.w3[k][1])).toFixed(1)}" r="4" fill="${r[3]?WARN:BLUE}"/>`).join("")),{d:1.8+m*1.4})).join("")
  +svg([0,1].map(p=>path(1,2.5,.4,`M${[150,440][p]} ${SPY(MS[p])}H${[344,544][p]}`,"var(--ink)",'stroke-width="4"')+path(1,3.9,.4,`M${[738,980][p]} ${TMY(MT[p])}H${[942,1184][p]}`,"var(--ink)",'stroke-width="4"')).join("")+path(1,4.3,.4,`M961 ${TMY(MT[0])}V${TMY(MT[1])}`,"var(--warn)")+path(1,4.2,.2,`M942 ${TMY(MT[0])}H980`,"var(--warn)")+path(1,4.6,.2,`M942 ${TMY(MT[1])}H980`,"var(--warn)"))
  +E(1,box(346,SPY(MS[0])-29,84)+"background:#f3f4f7;font-size:2.1rem;line-height:1.3;",`평균<br>${f4(MS[0])}`,{c:"gt",d:2.8})+E(1,box(546,SPY(MS[1])-29,78)+"background:#f3f4f7;font-size:2.1rem;line-height:1.3;",`<span class="co">평균<br>${f4(MS[1])}</span>`,{c:"gt",d:2.9})+E(1,box(740,416,200),`평균 ${f3(MT[0])}초`,{c:"gt",d:4.1})+E(1,box(984,414,196),`<span class="co">평균 ${f3(MT[1])}초</span>`,{c:"gt",d:4.4})+E(1,box(984,370,220),`<span class="co">${N3("dsec")}초 짧음</span>`,{c:"gb z",d:4.7})
  +E(1,box(64,562,564,62),"<b>속도는 거의 같았습니다</b>",{c:"vq pn",d:3.1})+E(1,box(652,562,564,62),`<b>21장은 식각 시간이 짧았습니다</b>`,{c:"vq ho z",d:5.1})
  +E(1,box(64,638),"<b style='margin:0'>유량·압력·전력</b>은 거의 그대로였습니다",{c:"xt ln",d:6})),
 hook(q,t){const c=this.cv??=this.el.querySelector(".c0");c.style.opacity=st?0:1;if(st)return;const g=fit2(c),u=q(0);g.clearRect(0,0,1280,720);g.globalAlpha=clamp(u*2);chamber(g,64,440,0,0,t);chamber(g,528,688,1,eo((u-1)/5),t)},
 step(k,el,jump){hot(1,true);hideDots(true)}});

/* ───────── 14 이유: 점화 2번 이상 실패 → 첫 식각을 놓침 → 99번 ───────── */
const RY=[210,308,418,516],LX=t=>472+t*8.1,CASE=[8,59,18,3],LN=DATA.lanes,CW=242,CH=92;
// 화면 시간(u초) → 센서 시각(초). 둘째 시도가 있는 23~27초를 느리게 보여 준다
const TU=[[0,0],[2.8,22.6],[6.8,27.4],[9.6,64]],tAt=u=>{for(let i=1;i<TU.length;i++)if(u<TU[i][0]){const [a,b]=TU[i-1],[c,d]=TU[i];return b+(clamp(u,0,99)-a)/(c-a)*(d-b)}return 64},uAt=T=>{for(let i=1;i<TU.length;i++)if(T<=TU[i][1]){const [a,b]=TU[i-1],[c,d]=TU[i];return a+(T-b)/(d-b)*(c-a)}return 99};
const ON=LN.map(L=>L.rf.findIndex(v=>v>.4)*.2),TRY=LN.map((L,k)=>{const o=[];L.rf.forEach((v,i)=>{if(i*.2<ON[k]-.1&&v>.03&&!(L.rf[i-1]>.03))o.push(i*.2)});return o});
const etchSec=(L,T)=>L.gas.reduce((a,[s,e,on])=>a+(on?clamp(T-s,0,e-s):0),0),E0=etchSec(LN[0],64);
// 켜지는 순간의 밝기. 형광등처럼 몇 번 깜빡이고 켜진다
const lamp=v=>v<0?0:v<.14?1:v<.24?.15:v<.4?.95:v<.5?.35:1;
// 게이지 상자: 플라즈마가 켜진 식각은 차오르고, 가스만 흐르면 입자만 지나간다
const gauge=(g,x,y,w,h,p,on,t,seed=0)=>{g.save();g.beginPath();g.roundRect(x,y,w,h,Math.min(7,w/3));if(on){g.fillStyle="#fff";g.fill();g.save();g.clip();const z=g.createLinearGradient(x,0,x+Math.max(w,30),0);z.addColorStop(0,BLUE);z.addColorStop(1,"#4a63ff");g.fillStyle=z;g.fillRect(x,y,w*p,h);
   if(p<1){g.fillStyle="#fff";g.globalAlpha=.55+.35*Math.sin(t*30);g.fillRect(x+w*p-4,y,4,h)}g.fillStyle="#fff";for(let n=0;n<Math.max(3,w*h/260);n++){const v=(t*.9+n*.37+seed)%1;const px=x+((n*37.7+seed*11)%w);if(px>x+w*p)continue;g.globalAlpha=Math.sin(v*Math.PI)*.75;g.beginPath();g.arc(px,y+h*v,1.7,0,7);g.fill()}g.restore();g.strokeStyle=BLUE;g.beginPath();g.roundRect(x,y,w,h,Math.min(7,w/3))}
  else{g.fillStyle="#fff4ee";g.fill();g.save();g.clip();g.fillStyle="#e2703f";for(let n=0;n<Math.max(3,w*h/150);n++){const px=x-6+((n*29.3+seed*7+t*34)%(w+12));if(px>x+w*Math.max(p,.02)+3)continue;g.globalAlpha=.9;g.beginPath();g.arc(px,y+5+(n*11.9)%Math.max(1,h-10)+Math.sin(t*3+n)*1.5,2.4,0,7);g.fill()}g.restore();g.setLineDash([5,4]);g.strokeStyle=WARN;g.beginPath();g.roundRect(x,y,w,h,Math.min(7,w/3))}
 g.lineWidth=2;g.stroke();g.restore()};
const pillc=(g,t,x,y,bg,fg)=>{g.font="700 19px Pretendard";const w=g.measureText(t).width+20;RR(g,x,y,w,30,15,bg);TX(g,t,x+w/2,y+22,19,fg)};
// 챔버. T는 센서 시각, u는 화면 시간. 가스만 흐를 때는 어둡고 입자가 옆으로 지나가며, 켜지면 밝아지고 바닥이 깎인다
const mini=(g,k,T,u,t)=>{const L=LN[k],x=178,y=RY[k]-2,w=CW,h=CH,Y0=y+43,c=x+w*.6,I=lamp(u-uAt(ON[k])),rf=I>0,gs=L.gas.find(([a,b])=>T>=a&&T<=b),d=38*etchSec(L,Math.min(T,64))/E0,tr=TRY[k].some(s=>T>=s&&T<s+3.2),gas=!rf&&(tr||gs);
 g.save();g.beginPath();g.roundRect(x,y,w,h,12);g.clip();g.fillStyle="#000";g.fillRect(x,y,w,h);
 if(rf){const z=g.createRadialGradient(c,y+8,4,c,y+8,150);z.addColorStop(0,`rgba(165,180,255,${I})`);z.addColorStop(.5,`rgba(80,100,245,${.75*I})`);z.addColorStop(1,`rgba(20,40,160,${.15*I})`);g.fillStyle=z;g.fillRect(x,y,w,Y0-y)}
 g.fillStyle=BLUE;g.fillRect(x,Y0,w,h);g.fillStyle="#fff";g.fillRect(x,Y0-6,c-27-x,6);g.fillRect(c+27,Y0-6,w,6);g.fillStyle="#000";g.fillRect(c-27,Y0-6,54,6+d);
 if(rf){ // 이온이 곧게 떨어지고, 바닥에서 깎인 조각이 튀어 나온다
  for(let n=0;n<12;n++){const v=(t*1.5+n*.618)%1,py=mix(y+4,Y0+d-4,v),px=c+((n*13.7)%44-22)*(1+clamp((Y0-8-py)/24)*1.6);g.globalAlpha=Math.sin(v*Math.PI)*I;g.strokeStyle="#fff";g.lineWidth=2.2;g.beginPath();g.moveTo(px,py-9);g.lineTo(px,py);g.stroke()}
  for(let n=0;n<7;n++){const v=(t*1.1+n*.41)%1;g.globalAlpha=(1-v)*.95*I;g.fillStyle="#9fd0ff";g.beginPath();g.arc(c+((n*17)%40-20),Y0+d-3-v*(d+4),2,0,7);g.fill()}
  g.globalAlpha=.5*I;const z=g.createLinearGradient(0,Y0+d-12,0,Y0+d);z.addColorStop(0,"rgba(160,180,255,0)");z.addColorStop(1,"rgba(190,205,255,1)");g.fillStyle=z;g.fillRect(c-27,Y0+d-12,54,12)}
 else if(gas){for(let n=0;n<17;n++){g.globalAlpha=.95;g.fillStyle="#ff9a66";g.beginPath();g.arc(x+((n*43.7+t*52)%(w+14))-7,y+7+(n*7.3)%27+Math.sin(t*3+n*2)*1.5,2.7,0,7);g.fill()}if(tr&&Math.sin(t*47)>.75){g.globalAlpha=.35;g.fillStyle="#8fa0ff";g.fillRect(x,y,w,37)}}
 g.globalAlpha=1;const v=u-uAt(ON[k]);if(v>=0&&v<.45){g.globalAlpha=(1-v/.45)*.85;g.fillStyle="#fff";g.fillRect(x,y,w,h);g.globalAlpha=1}
 if(rf&&v>.3)pillc(g,"식각",x+8,y+h-38,"#fff",BLUE);else if(gas)pillc(g,"가스만 흐름",x+6,y+h-38,WARN,"#fff");
 g.restore();if(v>=0&&v<.9){g.save();g.globalAlpha=(1-v/.9)*.8;g.strokeStyle="#5a74ff";g.lineWidth=5;g.beginPath();g.roundRect(x-v*12,y-v*12,w+v*24,h+v*24,14);g.stroke();g.restore()}};
const lane=(g,k,T,u,t)=>{const L=LN[k],y=RY[k],n=Math.min(L.rf.length-1,Math.floor(T/.2));if(n<0)return;
 g.beginPath();g.moveTo(LX(0),y+42);for(let i=0;i<=n;i++)g.lineTo(LX(i*.2),y+42-L.rf[i]*34);g.lineTo(LX(n*.2),y+42);g.closePath();g.fillStyle="#1428a01f";g.fill();g.beginPath();for(let i=0;i<=n;i++)g[i?"lineTo":"moveTo"](LX(i*.2),y+42-L.rf[i]*34);g.strokeStyle=BLUE;g.lineWidth=3;g.lineJoin="round";g.stroke();
 L.gas.forEach(([a,b,on],j)=>{if(T<a||a>=64)return;const e=Math.min(b,64);gauge(g,LX(a),y+52,(e-a)*8.1,34,clamp((T-a)/(e-a)),on,t,j)});
 TRY[k].forEach(s=>{if(T>=s)TX(g,"실패",LX(s+1.4),y+30,20,WARN)});
 const v=u-uAt(ON[k]);if(v>=0){const X=LX(ON[k]),Y=y+8;if(v<.9){const r=8+v*62,z=g.createRadialGradient(X,Y,2,X,Y,r);z.addColorStop(0,`rgba(255,255,255,${1-v/.9})`);z.addColorStop(.4,`rgba(90,116,255,${.8*(1-v/.9)})`);z.addColorStop(1,"rgba(90,116,255,0)");g.fillStyle=z;g.beginPath();g.arc(X,Y,r,0,7);g.fill()}
  g.shadowColor="#5a74ff";g.shadowBlur=14+4*Math.sin(t*5);g.fillStyle="#fff";g.beginPath();g.arc(X,Y,6.5,0,7);g.fill();g.shadowBlur=0;g.strokeStyle=BLUE;g.lineWidth=3;g.stroke();TX(g,"켜짐",X-12,y+21,21,BLUE,"right")}};
// 14-2: 정해진 100칸. 0번 칸이 끝나는 시각과 나머지 칸의 시각(초)
const SL=[262,336,410,484,558,632,778,852],SN=[1,2,3,4,5,6,99,100],SB=[.7,2.6,3,3.4,3.8,4.2,5.9,6.3],SD=[1.7,.38,.38,.38,.38,.38,.38,.38];
const slots=(g,u,t)=>{[[218,0],[358,1]].forEach(([y,bad])=>{SL.forEach((x,i)=>{const p=clamp((u-SB[i])/SD[i]),gasOnly=bad&&!i;TX(g,SN[i],x+31,y+28,22,p>0?(gasOnly?WARN:BLUE):"#8b90a0");if(p>0)gauge(g,x,y+36,62,56,p,!gasOnly,t,i);else{RR(g,x,y+36,62,56,7,"#fff");g.strokeStyle="#c3c8d6";g.lineWidth=2;g.stroke()}if(p>=1&&!gasOnly)TX(g,"✓",x+31,y+72,24,"#fff")});
  for(let n=0;n<3;n++){g.fillStyle=u>4.7+n*.25?BLUE:"#c3c8d6";g.beginPath();g.arc(718+n*18,y+64,4.5,0,7);g.fill()}
  const done=u<4.6?SB.slice(0,6).filter((s,i)=>u>=s+SD[i]).length:u<5.9?6+Math.round(92*clamp((u-4.6)/1.2)):98+(u>=6.28)+(u>=6.68),v=Math.max(0,done-bad);TX(g,`${v}번`,946,y+62,54,bad?WARN:BLUE,"left")});
 const a=clamp((u-2.2)/.5);if(a){g.save();g.globalAlpha=a;g.strokeStyle=WARN;g.lineWidth=3;g.beginPath();g.moveTo(293,466);g.quadraticCurveTo(293,482,330,482);g.stroke();g.restore()}};
const HOLD=26;
S.push({name:"이유: 놓친 첫 식각",part:PT,sec:50,steps:2,wait:[13,9],html:heads([[0,null,q9(1)]],
  [[0,1,[["21장은 ",0],["플라즈마를 켜는 데 2번 이상 실패",1],["했습니다",0]]],[1,null,[["문제 상황: 첫 번째 식각이 진행되지 않아 ",0],["99번",1],["만 깎였습니다",0]]]])+jobs([[0,null,1]])+hint(0,null,2)
 +wrap(0,1,E(0,box(64,204,1152,202),"",{c:"pn",d:.1})+E(0,box(64,412,1152,202),"",{c:"pn co2",d:.25})
  +RY.map((y,k)=>E(0,box(82,y+13),`<b>${k}번 실패</b><span>${CASE[k]}장</span>`,{c:"cs",d:.3+k*.1})+E(0,box(425,y+13,42),"RF",{c:"gt rt",d:.4})+E(0,box(425,y+55,42),"SF6",{c:"gt rt",d:.4})).join("")
  +E(0,box(LX(22.9),205,LX(27.4)-LX(22.9),408),"",{c:"win y z",d:3.2})
  +[[204,"정상 67장","점화 실패 0~1번","",0],[406,"문제 21장","점화 실패 2번 이상","<u>21장을 나눈 기준</u>",1]].map(([y,t,s,x,b])=>E(0,box(1008,y+38,200),`<b class="${b?"co":"c"}">${t}</b><span>${s}</span>${x}`,{c:"gp",d:3.4+b*.6})).join("")
  +[0,10,20,30,40,50,60].map(v=>E(0,box(LX(v)-30,615,60),v,{c:"xt ct",d:.5})).join("")+E(0,box(1008,615),"시간 (초)",{c:"xl",d:.5})
  +end(0,641,`노란 구간의 같은 순간에, 켜진 웨이퍼는 깎이고 <span class="co">꺼진 웨이퍼는 첫 식각을 놓칩니다</span>`,{d:10.6}))
 +wrap(1,2,E(1,box(64,206,1152,136),"",{c:"pn",d:.1})+E(1,box(64,354,1152,150),"",{c:"pn co2",d:.2})+E(1,box(84,231),`<b class="c">정상 67장</b><span>식각할 차례 100번</span>`,{c:"sl",d:.3})+E(1,box(84,379),`<b class="co">문제 21장</b><span>식각할 차례 100번</span>`,{c:"sl",d:.4})
  +E(1,box(340,467),`<span class="co">첫 차례는 가스만 지나감. 되돌아가지 않고 2번째 차례로</span>`,{c:"note",d:2.3})
  +E(1,box(948,296),`<span>식각 시간 ${f3(MT[0])}초</span>`,{c:"rs",d:7})+E(1,box(948,436),`<span>식각 시간 ${f3(MT[1])}초</span>`,{c:"rs",d:7.2})
  +why(1,522,116,[["첫 번째 차례에","플라즈마가 꺼져 있어<br>식각이 진행되지 않았습니다"],["장비 기록을 보면","놓친 차례를 다시 하지 않고<br>다음 차례로 넘어갔습니다"],["그래서",`${N3("dsec")}초 차이만큼<br>깊이가 덜 깎였습니다`]],.9,2.6)
  +E(1,box(64,650),`<b>한 칸 = 한 사이클 6초</b>그중 식각 약 4.3초`,{c:"xt ln",d:.9})+E(1,box(536,650),`정상 웨이퍼도 대부분 첫 식각이 짧아 <b style="margin:0">평균 차이는 ${N3("dsec")}초</b>입니다`,{c:"xt ln",d:5.6})),
 hook(q,t){const cv=this.cv??=(()=>{const c=document.createElement("canvas");c.className="cv";this.el.append(c);return c})(),g=fit2(cv),u=q(st);g.globalAlpha=1;g.clearRect(0,0,1280,720);
  if(st===1){if(u>.3)slots(g,u,t);return}
  if(u<.3)return;// 끝까지 간 뒤, 챔버만 노란 구간의 순간으로 되감아 멈춘다
  const v=u-.8,T=v<0?-1:tAt(v),r=ez((v-10)/.8),M=r?mix(64,HOLD,r):T,m=r?99:v;for(let k=0;k<4;k++){mini(g,k,M,M>=ON[k]?m:-1,t);if(T>=0)lane(g,k,T,v,t)}if(v>4.2){g.globalAlpha=clamp((v-4.2)*3);for(const k of [2,3])TX(g,"가스만",LX(27.9),RY[k]+76,20,WARN,"left")}},
 step(k,el,jump){hot(1,true);hideDots(true)}});

/* ───────── 15 결론과 개선안 ───────── */
const BX=v=>392+v*1700,IX=v=>852+v*640;
// 개선안 1: 실패 두 번 → 알람 → 해당 웨이퍼 확인
const alarm=(g,u,t)=>{const y=372,p=clamp((u-.4)/.4),p2=clamp((u-1.1)/.4),al=clamp((u-1.8)/.4),w=clamp((u-2.6)/.5);
 [[112,p,"1"],[172,p2,"2"]].forEach(([x,a,n])=>{if(!a)return;g.globalAlpha=a;g.fillStyle="#fff4ee";g.strokeStyle=WARN;g.lineWidth=2.5;g.setLineDash([6,5]);g.beginPath();g.roundRect(x-24,y-34,48,68,8);g.fill();g.stroke();g.setLineDash([]);TX(g,"✕",x,y+10,30,WARN)});
 if(al){g.globalAlpha=al;const s=1+.07*Math.sin(t*7);g.save();g.translate(346,y);g.scale(s,s);g.fillStyle=WARN;g.beginPath();g.moveTo(0,-44);g.lineTo(48,38);g.lineTo(-48,38);g.closePath();g.lineJoin="round";g.lineWidth=12;g.strokeStyle=WARN;g.stroke();g.fill();TX(g,"!",0,30,58,"#fff");g.restore();for(let n=0;n<2;n++){const v=(t*.8+n*.5)%1;g.globalAlpha=al*(1-v)*.6;g.strokeStyle=WARN;g.lineWidth=3;g.beginPath();g.arc(346,y+4,58+v*26,0,7);g.stroke()}}
 if(w){g.globalAlpha=w;for(let n=0;n<3;n++){const x=512+n*44,on=n===1;RR(g,x-17,y-44,34,88,17,on?"#ff7a3d":"#a9b3de");if(on){g.strokeStyle=WARN;g.lineWidth=4;g.beginPath();g.roundRect(x-23,y-50,46,100,23);g.stroke()}}}
 g.globalAlpha=1};
S.push({name:"결론: 실제 식각 시간",part:PT,sec:45,steps:2,wait:[10,8],html:heads([[0,null,q9(2)]],
  [[0,1,[["21장의 깊이 차이를 설명하는 변수는 ",0],["실제 식각 시간",1],["입니다",0]]],[1,null,[["개선안: ",0],["실패를 알리고 부족한 만큼만",1],[" 채웁니다",0]]]])+jobs([[0,null,2]])+hint(0,null,3)
 // 15-1 찾아온 과정과 결론, 계산과 실측
 +wrap(0,1,[["1. 문제",`${N3("loss")} μm`,"21장이 기준선보다 더 얕음",0],["2. 좁히기",`${N3("dsec")}초`,"속도는 거의 같고 시간만 짧음",0],["3. 이유","99번","점화 실패로 첫 식각을 놓침",1]].map(([a,b,c,k],i)=>E(0,box([64,462,860][i],206,356,132),`<small>${a}</small><em class="${k?"co":""}">${b}</em><span>${c}</span>`,{c:"stp z pn",d:.3+i*.8})+(i?E(0,box([,428,826][i],259),"",{c:"ar l",d:.2+i*.8}):"")).join("")
  +E(0,box(64,488,1152,164),"",{c:"pn",d:3.4})
  +E(0,box(88,497),`<b>확인</b>부족한 ${N3("dsec")}초 × 정상 속도 ${V3("rate0")} μm/초 = <u>${N3("calc")} μm</u>`,{c:"ck",d:3.6})
  +[["계산한 깊이 손실",DATA.v.calc],["실제로 측정한 깊이 손실",DATA.v.loss]].map(([t,v],i)=>E(0,box(88,550+i*49,290),t,{c:"gb n",d:4.2+i*.5})+E(0,box(BX(0),548+i*49,v*1700,40)+`border-radius:0 .8rem .8rem 0;background:${i?"var(--key)":"#8290cf"};`,"",{c:"fill",d:4.3+i*.6})+E(0,box(BX(v)+16,547+i*49),`<b>${f3(v)} μm</b>`,{c:"big",d:5+i*.6})).join("")
  +E(0,box(64,664),"간단해 보이는 변수지만, 원인을 하나씩 좁혀 판단하고 선정하는 과정은 쉽지 않았습니다",{c:"xt ln",d:6}))
 +E(0,"","<small>우리가 찾은 핵심 공정변수</small><b>실제 식각 시간</b>",{c:"key1 z",d:2.7,o:1})
 // 15-2 개선안
 +E(1,box(1030,144,186),"검증 전 제안",{c:"vd no2 z",d:.5})
 +E(1,box(64,206,564,396),"",{c:"pn",d:.2})+E(1,box(652,206,564,396),"",{c:"pn",d:.3})
 +E(1,box(90,222),`<small>1. 알람</small><b>점화에 2번 이상 실패하면 알립니다</b>`,{c:"im1",d:.4})+E(1,box(678,222),`<small>2. 보충 식각</small><b>웨이퍼별로 부족한 시간을 채웁니다</b>`,{c:"im1",d:.6})
 +`<canvas class="cv cA"></canvas>`+[[64,156,"점화 실패 2번",.9],[262,168,"FDC 알람",1.9],[464,184,"웨이퍼 확인",2.7]].map(([x,w,t,d],i)=>E(1,box(x,448,w),t,{c:"gt",d})+(i?E(1,box([,232,434][i],359),"",{c:"ar l",d:d-.2}):"")).join("")
 +E(1,box(90,506,512),"FDC는 설비 신호의 이상을 알리는 감시 시스템입니다<br>첫 식각을 놓친 웨이퍼를 빨리 찾을 후보 기준입니다",{c:"im2",d:3})
 +axis(1,852,316,1172,450,[0,.1,.2,.3,.4,.5].map(v=>[IX(v),v?v.toFixed(1):"0"]),[],"더 깎이는 깊이 (μm)","",1.2)
 +[[`평균 ${N3("dsec")}초`,DATA.v.calc,BLUE,328],["한 사이클",DATA.v.once,WARN,386]].map(([t,v,c,y],i)=>E(1,box(674,y+7,170),t,{c:"gt rt",d:1.4+i*.5})+E(1,box(852,y,v*640,44)+`background:${c};border-radius:0 .7rem .7rem 0;`,"",{c:"fill",d:1.5+i*.5})+E(1,box(864,y+8),`<span style="color:#fff">${i?"약 ":""}${f3(v)} μm</span>`,{c:"gt",d:2+i*.5})).join("")
 +svg(path(1,2.8,.5,`M${IX(DATA.v.loss)} 312V450`,"var(--ink)",'stroke-width="4"'))+E(1,box(690,284,506)+"text-align:right;",`실제 손실 ${N3("loss")} μm (Lot·순번 영향 제외)`,{c:"gt",d:3})
 +E(1,box(678,506,512),"한 사이클을 통째로 추가하면 실제 손실보다<br>더 깎일 수 있어, 부족한 시간만큼만 채웁니다",{c:"im2",d:3.4})
 +end(1,616,`평균 ${N3("dsec")}초를 채우면, 손실 ${N3("loss")} μm 중 <span class="c">약 ${N3("calc")} μm를 되찾는 계산</span>입니다`,{d:4})
 +E(1,box(64,660),`<b>남은 검증</b>점화 실패의 근본 원인, 보충 식각이 옆벽 모양과 균일도에 주는 영향은 아직 확인하지 못했습니다`,{c:"xt ln",d:4.8}),
 hook(q,t){const c=this.cv??=this.el.querySelector(".cA");c.style.opacity=st===1?1:0;if(st<1)return;const g=fit2(c);g.globalAlpha=1;g.clearRect(0,0,1280,720);alarm(g,q(1),t)},
 step(k,el,jump){hot(1,true);hideDots(true)}});

/* 장면을 잇는 움직임 */
const LINK53={
 "12>13":()=>fly("bl",[130,232,714,310,14],[528,206,688,262,20],{dur:.85,bg:["#eef0f5","#000"]}),
 "13>14":()=>fly("bl",[652,562,564,62,20],[64,412,1152,202,20],{dur:.85,bg:["#1428a0","#eef0f5"]}),
 "14>15":()=>fly("bl",[860,522,356,116,20],[860,206,356,132,20],{dur:.85,bg:["#1428a0","#eef0f5"]})};
