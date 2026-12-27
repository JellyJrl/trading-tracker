process.chdir(__dirname);
const B=require('./base.js'),{live}=require('./live25.js'),{sim,stat,dayNo,end,basket,FINE,rd,mk,coins,gold,many}=B,fs=require('fs');
const M15=rd('basket_margin15.json'),RP='/home/claude/trading-tracker/research/',J=n=>new Map(Object.entries(JSON.parse(fs.readFileSync(RP+n))).map(([k,v])=>[+k,v]));
const T=J('leg_tv16.json'),BD=J('month_end_bonds.json'),SP=J('month_end_sp500.json'),WD=J('month_end_days.json'),G={...mk(['kr','tw','th','za'],4,{za:1.5}),L:[...coins(),...gold()]};
const re=f=>{let b=null,l=1e9;return(d,E)=>{if(d<l)b=f();l=d;return b(d,E);};},me=d=>.0125*((BD.get(d)||0)+(SP.get(d)||0)),mar=d=>M15(d)+(WD.has(d)?.1875:0);
const V={A_topped_up:()=>({...G,extra:d=>(T.get(d)||0)+me(d),marg:mar}),B_fixed_any:()=>{const b=re(()=>basket({tgt:.15,fine:FINE,whole:false}));return{...G,extra:(d,E)=>b(d,E)+me(d),marg:mar};},D_live:()=>live()};
const starts=[];for(let y=2018;y<2026;y++)for(let m=0;m<12;m++)starts.push(dayNo(y,m));
const out={};for(const[n,f]of Object.entries(V)){out[n]=starts.map(a=>{const P=sim({a,to:a+365,...f()}).P;return Math.log(P[P.length-1]);});const s=[...out[n]].sort((x,y)=>x-y);console.log(n,'12 months from $98K,',starts.length,'monthly starts: average log growth',(s.reduce((p,q)=>p+q,0)/s.length).toFixed(3),'= ',(100*(Math.exp(s.reduce((p,q)=>p+q,0)/s.length)-1)).toFixed(0)+'%','median',(100*(Math.exp(s[s.length>>1])-1)).toFixed(0)+'%');}
// basket trading costs
for(const c of [.01,.05,.1]){const b=re(()=>basket({tgt:.15,fine:FINE,cost:c})),lv=live();const o=live();const base=re(()=>basket({tgt:.15,fine:FINE}));const e=o.extra;const r=many({from:2018,...o,extra:(d,E)=>e(d,E)-base(d,E)+b(d,E)},2018,end,30);console.log('basket cost',c,'of a usual day per change:',(100*r.c).toFixed(0)+'%',(100*r.d).toFixed(0)+'%');}
