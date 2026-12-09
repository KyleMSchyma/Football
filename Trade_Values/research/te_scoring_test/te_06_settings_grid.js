global.window={};const R=process.argv[2]||"../../../../prospect-actuary/";
require(R+"trade-values/data/tv.js");require(R+"trade-values/data/agetab.js");require("./te_03_engine_rbwr_flex.js");
const E=window.PAEngine(window.TV,window.TVAGE);
const base={teams:12,ppr:0.5,tep:0.5,ptd:6,sf:1,rb:2,wr:3,te:1,flex:2,wrf:0,fdQB:0,fdRB:0.25,fdWR:0.5,fdTE:1};
const out=[];
for(const tep of [0,0.5]) for(const fd of [0,0.25,0.5,0.75,1]) for(const [te,flex,wrf] of [[1,2,0],[2,2,0],[1,1,1],[2,1,1]]){
  const S={...base,tep,fdTE:fd,te,flex,wrf}; const C=E.compute(S);
  const pl=C.dynAll.filter(r=>!r.pick); const tot=pl.reduce((a,r)=>a+r.v,0);
  const tes=pl.filter(r=>r.p==="TE").sort((a,b)=>b.v-a.v), wrs=pl.filter(r=>r.p==="WR").sort((a,b)=>b.v-a.v);
  const top50=pl.slice().sort((a,b)=>b.v-a.v).slice(0,50).filter(r=>r.p==="TE").length;
  const top100=pl.slice().sort((a,b)=>b.v-a.v).slice(0,100).filter(r=>r.p==="TE").length;
  // which WR rank equals TE1, TE3, TE6
  const wrEq=v=>wrs.findIndex(w=>w.v<v)+1;
  out.push({tep,fd,te,flex,wrf,share:+(100*tes.reduce((a,r)=>a+r.v,0)/tot).toFixed(1),started:C.RD.n.TE,repTE:C.RD.rep.TE,repWR:C.RD.rep.WR,
    bowers:tes[0].r,te1v:tes[0].v|0,mcb:tes[1].r,te3:tes[2].r,te6:tes[5].r,te12:tes[11].r,wr_eq_te1:wrEq(tes[0].v),wr_eq_te3:wrEq(tes[2].v),wr_eq_te6:wrEq(tes[5].v),wr_eq_te12:wrEq(tes[11].v),top50,top100});
}
require("fs").writeFileSync("grid.json",JSON.stringify(out));
