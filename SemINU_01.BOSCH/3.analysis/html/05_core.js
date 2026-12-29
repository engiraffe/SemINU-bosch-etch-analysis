const mean=a=>a.reduce((s,v)=>s+v,0)/a.length,median=a=>{const b=[...a].sort((x,y)=>x-y),n=b.length>>1;return b.length%2?b[n]:(b[n-1]+b[n])/2};
const nu=a=>100*(Math.max(...a)-Math.min(...a))/(2*mean(a)),rmse=(a,b)=>Math.sqrt(mean(a.map((v,i)=>(v-b[i])**2)));
// Lot 하나를 뺀 학습 모델 (Python의 model과 같은 계산)
function fit(rows){const n=rows.length,mu=[],Z=rows.map(r=>r.slice());
 for(let j=0;j<N;j++){const c=rows.map(r=>r[j]),m=median(c),s=1.4826*median(c.map(v=>Math.abs(v-m)))*D.clip;let t=0;for(let i=0;i<n;i++){Z[i][j]=Math.min(m+s,Math.max(m-s,c[i]));t+=Z[i][j]}mu.push(t/n)}
 const C=Array.from({length:N},()=>new Float64Array(N));
 for(let a=0;a<N;a++)for(let b=a;b<N;b++){let t=0;for(let i=0;i<n;i++)t+=(Z[i][a]-mu[a])*(Z[i][b]-mu[b]);C[a][b]=C[b][a]=t/(n-1)}
 let tr=0;for(let a=0;a<N;a++)tr+=C[a][a];for(let a=0;a<N;a++)C[a][a]+=D.lam*tr/N;return{mu,C}}
const FOLD=Object.fromEntries(LOTS.map(L=>[L,fit(D.Y.filter((_,i)=>D.lot[i]!==L))]));
// (C_ii + 잡음²I)의 역행렬을 촐레스키 분해로 구한다
function inverse(C,idx,s){const k=idx.length,L=Array.from({length:k},()=>new Float64Array(k));
 for(let i=0;i<k;i++)for(let j=0;j<=i;j++){let t=C[idx[i]][idx[j]]+(i===j?s*s:0);for(let q=0;q<j;q++)t-=L[i][q]*L[j][q];L[i][j]=i===j?Math.sqrt(t):t/L[j][j]}
 const X=idx.map((_,i)=>{const r=new Float64Array(k);r[i]=1;return r});
 for(let c=0;c<k;c++){for(let i=0;i<k;i++){let t=X[i][c];for(let q=0;q<i;q++)t-=L[i][q]*X[q][c];X[i][c]=t/L[i][i]}for(let i=k-1;i>=0;i--){let t=X[i][c];for(let q=i+1;q<k;q++)t-=L[q][i]*X[q][c];X[i][c]=t/L[i][i]}}return X}
function run(idx,s,hand){const use=[...Array(W).keys()].filter(i=>!hand||D.hand.z[i]),w={},out={};if(idx.length)for(const L of LOTS)w[L]=inverse(FOLD[L].C,idx,s);
 for(const i of use){const{mu,C}=FOLD[D.lot[i]],z=hand?D.hand.z[i]:idx.map(p=>D.Y[i][p]+s*D.noise[i][p]);
  // 나머지 측정점으로 예상한 값과 D.local µm 넘게 다른 점은 국부 이상으로 보고 다른 위치의 복원에서 뺀다
  let on=idx.map((_,k)=>k),off=[],Ki=w[D.lot[i]],a=[],d=[];
  while(on.length){d=on.map(k=>z[k]-mu[idx[k]]);a=Ki.map(r=>{let t=0;for(let q=0;q<d.length;q++)t+=r[q]*d[q];return t});let j=0,b=-1,e=0;a.forEach((v,q)=>{const r=v/Ki[q][q];if(Math.abs(r)>b){b=Math.abs(r);j=q;e=r}});
   if(b<=D.local)break;off.push({p:idx[on[j]],z:z[on[j]],e});on.splice(j,1);a=[];d=[];if(on.length)Ki=inverse(C,on.map(k=>idx[k]),s)}
  const m=d.length?mean(d):0,rec=mu.map((v,j)=>{for(let k=0;k<a.length;k++)v+=a[k]*C[idx[on[k]]][j];return v});for(const o of off)rec[o.p]=o.z;
  out[i]={z,off,map:mu,shift:mu.map(v=>v+m),rec}}return{use,out}}
function score(r,k){const e=r.use.map(i=>({p:r.out[i][k],y:D.Y[i]})),w=e.map(o=>rmse(o.p,o.y));return{rmse:Math.sqrt(mean(w.map(v=>v*v))),mean:mean(e.map(o=>Math.abs(mean(o.p)-mean(o.y)))),nu:median(e.map(o=>Math.abs(nu(o.p)-nu(o.y)))),med:median(w),w}}
