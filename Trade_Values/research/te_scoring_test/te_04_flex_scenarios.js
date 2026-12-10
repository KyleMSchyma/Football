global.window={};
const R=process.argv[2]||"../../../../prospect-actuary/";   // path to a prospect-actuary checkout
require(R+"trade-values/data/tv.js");require(R+"trade-values/data/agetab.js");require(process.argv[3]||"./te_03_engine_rbwr_flex.js");
const E=window.PAEngine(window.TV,window.TVAGE);
const base={teams:12,ppr:0.5,tep:0.5,ptd:6,sf:1,rb:2,wr:3,te:1,flex:2,wrf:0,fdQB:0,fdRB:0.25,fdWR:0.5,fdTE:1};
const SC={current:base, s1_1flex_1wrf:{...base,flex:1,wrf:1}, s2_1flex_2wrf:{...base,flex:1,wrf:2}, s3_2flex_1wrf:{...base,flex:2,wrf:1}};
const out={};
for(const [k,S] of Object.entries(SC)){ const C=E.compute(JSON.parse(JSON.stringify(S)));
  out[k]={rep:C.RD.rep,n:C.RD.n,anchor:E.anchorC(S,"d"),dyn:C.dynAll.map(r=>({n:r.n,p:r.p,tm:r.tm||"",a:r.a||null,v:Math.round(r.v),r:r.r,rp:r.rp,cppg:r.cppg}))};
  console.log(k,JSON.stringify(C.RD.rep),JSON.stringify(C.RD.n));}
require("fs").writeFileSync(process.argv[4]||"res2.json",JSON.stringify(out));
