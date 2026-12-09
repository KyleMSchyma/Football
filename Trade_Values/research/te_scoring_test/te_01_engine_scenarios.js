global.window={};
const R=process.argv[2] || "../../../../prospect-actuary/";   // path to a prospect-actuary checkout
require(R+"trade-values/data/tv.js");require(R+"trade-values/data/agetab.js");require(R+"shared/engine.js");
const E=window.PAEngine(window.TV,window.TVAGE);
const base={teams:12,ppr:0.5,tep:0.5,ptd:6,sf:1,rb:2,wr:3,te:1,flex:2,fdQB:0,fdRB:0.25,fdWR:0.5,fdTE:1};
const SC={current:base, tep0:{...base,tep:0}, fd05:{...base,fdTE:0.5}, scoring:{...base,tep:0,fdTE:0.5}, te2:{...base,te:2}, proposed:{...base,tep:0,fdTE:0.5,te:2}, alt1flex:{...base,tep:0,fdTE:0.5,te:2,flex:1}};
const fs=require("fs"); const out={};
for(const [k,S] of Object.entries(SC)){ const C=E.compute(JSON.parse(JSON.stringify(S)));
  out[k]={rep:C.RD.rep, n:C.RD.n, repR:C.RR.rep, topD:C.topD, anchor:E.anchorC(S,"d"),
    dyn:C.dynAll.map(r=>({n:r.n,p:r.p,tm:r.tm||"",a:r.a||null,v:Math.round(r.v),r:r.r,rp:r.rp,cppg:r.cppg,raw:r.raw})),
    red:C.red.map(r=>({n:r.n,p:r.p,v:Math.round(r.v),r:r.r,rp:r.rp,cppg:r.cppg}))};
  console.log(k, JSON.stringify(C.RD.rep), JSON.stringify(C.RD.n), "anchor",E.anchorC(S,"d").toFixed(3));
}
fs.writeFileSync(process.argv[3]||"res.json",JSON.stringify(out));
