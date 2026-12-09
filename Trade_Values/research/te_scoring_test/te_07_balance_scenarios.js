global.window={};const R=process.argv[2]||"../../../../prospect-actuary/";
require(R+"trade-values/data/tv.js");require(R+"trade-values/data/agetab.js");require("./te_03_engine_rbwr_flex.js");
const E=window.PAEngine(window.TV,window.TVAGE);
const base={teams:12,ppr:0.5,tep:0.5,ptd:6,sf:1,rb:2,wr:3,te:1,flex:2,wrf:0,fdQB:0,fdRB:0.25,fdWR:0.5,fdTE:1};
const SC={current:base,fd05:{...base,fdTE:0.5},fd025:{...base,fdTE:0.25},tep0fd1:{...base,tep:0},proposed:{...base,tep:0,fdTE:0.5,te:2}};
const out={};for(const [k,S] of Object.entries(SC)){const C=E.compute(S);out[k]={dyn:C.dynAll.map(r=>({n:r.n,p:r.p,v:Math.round(r.v),r:r.r,rp:r.rp,cppg:r.cppg}))};}
require("fs").writeFileSync("res3.json",JSON.stringify(out));
