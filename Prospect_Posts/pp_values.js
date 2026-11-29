// Site default league values for every 2027 prospect, from the site's own engine (shared/engine.js) on the committed
// site data. Never invents numbers. Same method as the weekly X tools (x_posts/weekly/tools/extract.js).
// usage: node pp_values.js <site-repo-dir> [league-code]  -> JSON on stdout
//   mixed: prospects in Kyle's mock (post-draft/index.html window.MOCK27, mixed model odds + age), ranked by value =
//          the site's /rookie-rankings/ order; ovr = where the value would rank on the full dynasty board (picks excluded)
//   board: every 2027 prospect on the pre-draft board's Value column (pre-draft/data/rookie_board_values.csv, board "pre":
//          mock-pick pricing where the prospect is in the mock, pre-draft odds otherwise; its "source" column says which)
const fs = require("fs"), vm = require("vm"), path = require("path");
const [repo, code = "12_1_0_4_1_2_3_1_2_0_0_0_0"] = process.argv.slice(2);   // site default league (Kyle 2026-11-15)
const rd = p => fs.readFileSync(path.join(repo, p), "utf8");
const ctx = {window:{}, location:{search:"", href:"http://x/", hash:""}, localStorage:{getItem:()=>null, setItem:()=>{}},
  URLSearchParams, URL, history:{replaceState(){}}, console, Math, JSON, Object, Array, String, Number, Infinity};
vm.createContext(ctx);
["trade-values/data/tv.js", "trade-values/data/agetab.js", "shared/league.js", "shared/engine.js"].forEach(n => vm.runInContext(rd(n), ctx, {filename:n}));
const w = ctx.window, S = w.PALeague.parse(code), E = w.PAEngine(w.TV, w.TVAGE), C = E.compute(S);
const board = C.dynAll.filter(r => !r.pick && r.v > 0).map(r => r.v);
const ovr = v => board.filter(x => x > v).length + 1;
const M = JSON.parse(rd("post-draft/index.html").match(/window\.MOCK27=(\[.*?\]);?\s*\n/s)[1]);
const mixed = M.map(d => ({name:d.name, pos:d.pos, pick:d.pick, v:E.prospectValue(S, d.pos, d.vq, d.ag),
  vb: d.rg && d.rg.b ? E.prospectValue(S, d.pos, d.rg.b, d.ag) : null, vw: d.rg && d.rg.w ? E.prospectValue(S, d.pos, d.rg.w, d.ag) : null}))
  .filter(d => d.v != null).sort((a, b) => b.v - a.v)
  .map((d, i) => ({...d, rookie_rank:i + 1, ovr:ovr(d.v), v:Math.round(d.v), vb:d.vb==null?null:Math.round(d.vb), vw:d.vw==null?null:Math.round(d.vw)}));
const lines = rd("pre-draft/data/rookie_board_values.csv").trim().split(/\r?\n/), h = JSON.parse("[" + lines[0] + "]");
const pre = lines.slice(1).map(l => JSON.parse("[" + l.replace(/(^|,)(NA)?(?=,|$)/g, "$1null") + "]"))
  .map(a => Object.fromEntries(h.map((k, i) => [k, a[i]]))).filter(r => r.board === "pre" && +r.class === 2027)
  .map(r => { const v = E.prospectValue(S, r.position, [+r.p_top, +r.p_top2, +r.p_any], +r.age); return {name:r.name, pos:r.position, source:r.source, v:v==null?null:Math.round(v)}; })
  .sort((a, b) => (b.v||0) - (a.v||0)).map((d, i) => ({...d, board_rank:i + 1, ovr:d.v==null?null:ovr(d.v)}));
// NFL players (past classes): dynasty and redraft value now, same league; rank among players (picks excluded)
const red = new Map(C.red.map(r => [r.n + "|" + r.p, r]));
const nfl = C.dynAll.filter(r => !r.pick).map(r => ({name:r.n, pos:r.p, team:r.tm, age:r.a, dyn:Math.round(r.v), red:red.has(r.n + "|" + r.p) ? Math.round(red.get(r.n + "|" + r.p).v) : null, cppg:r.cppg}))
  .sort((a, b) => b.dyn - a.dyn).map((d, i) => ({...d, dyn_rank:i + 1}));
console.log(JSON.stringify({league_code:code, league:w.PALeague.label(S), asof:w.TV.asof, mixed, board:pre, nfl}, null, 1));
