"""
Prospect master file (Kyle, 2026-11-29): one file with everything we have on every prospect, all classes.

Who: every graded prospect: all rows of the pre-draft board (pd_player_grades.csv: drafted QB/RB/WR/TE 2010-2026 and the
projected 2027 class) plus everyone in Kyle's 2027 mock who is not on that board. One row per prospect. Kyle: "All
prospects"; files live only in the Football repo, CSV with a matching JSON; site default league values.

What (CSV column prefixes; the JSON nests the same groups):
  id_*      name, position, school, class, CFBD athlete id
  rank_*    site rookie rank (mock, by value), pre-draft board rank, position ranks
  val_*     site default league values (12-team SF PPR 2 FLEX) from the site's own engine via pp_values.js:
            2027: mixed (mock) value with best/worst mock-pick values and overall dynasty-board rank, and the pre-draft
            board Value column. Past classes: today's dynasty and redraft value and dynasty rank (players still valued)
  post_*    every column of the post-draft grade row (drafted 2010-2026) + projected PPG
  pre_*     every column of the pre-draft board row + drafted recalibration + P(declare) refit + projected PPG
  mock_*    every column of the mock grading row (post-draft, mixed, best/worst pick) + projected PPG
  postin_*  every post-draft model input used for his mock pick (pd_post_2027_mock_inputs.csv)
  col_*     every college field in the pre-draft pool (2026 season pro-rated to 12 games, careers, recruiting)
  in_<var>_value / _pct / _better / _shap  for every pre-draft model input of his position: raw value, percentile vs
            past prospects at the position (2010-2026), oriented "better than X%" (100 = best for the grade) and
            the SHAP contribution (log-odds of an any-tier season vs an average past prospect). SHAP comes from
            pd_<POS>_shap_prospects.csv (all classes once pd_03 has run with the 11-29 change); until then classes before
            2024 are rebuilt exactly from the linear QB/RB/WR models (shap = a + b x value, fitted on the scored rows)
            and left blank for TE (xgboost TreeSHAP; filled by the next PC run of pd_03)
  hm_*      the six heatmap percentiles used on the top-12 images
  why_*     top drivers up and down, plain-English takeaway lines
  comp1-3_* three closest past prospects (A100): name, class, pick, match %, NFL result (never himself). Drafted
            players use their real pick, 2027 prospects their mock pick; no pick = college profile only.

Outputs: outputs/prospects_master.csv, outputs/prospects_master.json, outputs/prospects_master_columns.csv
(data dictionary). Run after the Tuesday refresh: SITE=<prospect-actuary checkout> python3 pp_02_master_file.py
"""
import json, os
import numpy as np, pandas as pd
import pp_01_top12_posts as B   # shared data, percentiles, comps, labels (its images only draw when run directly)

pdr, norm, OUTD = B.pdr, B.norm, B.OUTD
site = B.site
mixed = {norm(d["name"]) + "|" + d["pos"]: d for d in site["mixed"]}
board_vals = {norm(d["name"]) + "|" + d["pos"]: d for d in site["board"]}
nflv = {norm(d["name"]) + "|" + d["pos"]: d for d in site.get("nfl", [])}

gr = B.gr.copy()                                                        # every class
mk = B.mk.copy()
post = pd.read_csv(pdr("PostDraft_Model", "pd_post_player_grades.csv")); post["key"] = post.name.map(norm)
post_ppg = pd.read_csv(pdr("PostDraft_Model", "pd_post_proj_ppg.csv")); post_ppg["key"] = post_ppg.name.map(norm)
probs_d = pd.read_csv(pdr("PreDraft_Model", "pd_player_probs_drafted.csv")); probs_d["key"] = probs_d.name.map(norm)
pre_ppg = pd.read_csv(pdr("PreDraft_Model", "pd_proj_ppg.csv")); pre_ppg["key"] = pre_ppg.name.map(norm)
decl = pd.read_csv(pdr("PreDraft_Model", "pd_declare_2027.csv"), dtype={"athlete_id": str})
post_in = pd.read_csv(pdr("PostDraft_Model", "pd_post_2027_mock_inputs.csv")); post_in["key"] = post_in.name.map(norm)
ppg = B.ppg
pool = B.pool

# SHAP fallback for classes the SHAP file does not cover yet: QB/RB/WR models are linear, so shap = a + b x value exactly
# (checked: max residual < 1e-6 on every scored row); a missing value gets the constant its imputation gives. TE = xgboost.
LIN = {}
for P, s in B.shap.items():
    if P == "TE": continue
    for v, g in s.groupby("variable"):
        ok = g.dropna(subset=["value"]); na = g[g.value.isna()]
        if ok.value.nunique() > 1: b, a = np.polyfit(ok.value.astype(float), ok.shap, 1)
        else: a, b = (ok.shap.mean() if len(ok) else 0.0), 0.0
        LIN[(P, v)] = (a, b, float(na.shap.median()) if len(na) else np.nan)
VARS = {P: list(dict.fromkeys(s.variable)) for P, s in B.shap.items()}

def first(df, key, pos, cls=None, pick=None):
    d = df[(df.key == key) & (df.position == pos)]
    if cls is not None and "class" in d: d = d[d["class"] == cls]
    if pick is not None and len(d) > 1 and "pick" in d: d = d[d.pick == pick] if (d.pick == pick).any() else d
    return d.iloc[0] if len(d) else None

def clean(v):
    if v is None: return None
    if isinstance(v, (np.floating, float)): return None if not np.isfinite(v) else round(float(v), 6)   # Inf (e.g. never broke out) -> null
    if isinstance(v, (np.integer,)): return int(v)
    if isinstance(v, (np.bool_, bool)): return bool(v)
    if not isinstance(v, (list, dict, str)) and pd.isna(v): return None
    return v

people = [(k, p, int(c)) for k, p, c in zip(gr.key, gr.position, gr["class"])]
seen = set(people)
people += [(k, p, 2027) for k, p in zip(mk.key, mk.position) if (k, p, 2027) not in seen]

recs, nested = [], []
for key, P, cls in people:
    g = first(gr, key, P, cls); m = first(mk, key, P) if cls == 2027 else None
    pk_real = g["pick"] if g is not None and pd.notna(g["pick"]) else None
    me = first(pool, key, P, cls, pk_real)
    name = g["name"] if g is not None else m["name"]
    school = m.school if m is not None else g.college
    r = {"id_name": name, "id_position": P, "id_school": school, "id_class": cls,
         "id_athlete_id": me.athlete_id if me is not None else None, "id_status": g.status if g is not None else "mock only",
         "id_on_predraft_board": g is not None, "id_in_mock": m is not None}
    J = {"name": name, "position": P, "class": cls, "school": school, "athlete_id": r["id_athlete_id"], "status": r["id_status"],
         "on_predraft_board": g is not None, "in_mock": m is not None}
    # values (site default league)
    vals = {"league": site["league"], "asof": site["asof"]}
    if cls == 2027:
        mv = mixed.get(key + "|" + P); bv = board_vals.get(key + "|" + P)
        vals.update({"mixed_value": mv and mv["v"], "mixed_value_best_pick": mv and mv["vb"], "mixed_value_worst_pick": mv and mv["vw"],
                     "rookie_rank": mv and mv["rookie_rank"], "overall_dynasty_rank": mv and mv["ovr"],
                     "board_value": bv and bv["v"], "board_value_source": bv and bv["source"], "board_value_rank": bv and bv["board_rank"],
                     "board_overall_dynasty_rank": bv and bv["ovr"]})
    else:
        nv = nflv.get(key + "|" + P)
        vals.update({"dynasty_value": nv and nv["dyn"], "dynasty_rank": nv and nv["dyn_rank"], "redraft_value": nv and nv["red"],
                     "nfl_team": nv and nv["team"], "age": nv and nv["age"], "credible_ppg": nv and nv["cppg"]})
    r.update({f"val_{k}": v for k, v in vals.items()}); J["values"] = vals
    # pre-draft
    pre = {}
    if g is not None: pre.update({k: g[k] for k in gr.columns if k != "key"})
    d = first(probs_d, key, P, cls)
    if d is not None: pre.update({"p_top_drafted": d.p_top_d, "p_top2_drafted": d.p_top2_d, "p_any_drafted": d.p_any_d})
    if me is not None and cls == 2027:
        dc = decl[decl.athlete_id == me.athlete_id]
        if len(dc): pre["p_declare_refit"] = dc.iloc[0].p_declare_refit
    pp = first(pre_ppg, key, P, cls)
    if pp is not None: pre.update({"proj_ppg3": pp.proj_ppg3, "actual_ppg3": pp.actual_ppg3, "games_3yr": pp.games_3yr})
    pre = {k: clean(v) for k, v in pre.items()}
    r.update({f"pre_{k}": v for k, v in pre.items()}); J["predraft"] = pre
    # post-draft (drafted classes)
    po = {}
    q = first(post, key, P, cls)
    if q is not None: po.update({k: q[k] for k in post.columns if k != "key"})
    q = first(post_ppg, key, P, cls)
    if q is not None: po.update({"proj_ppg3_post": q.proj_ppg3_post, "proj_ppg3_mixed": q.proj_ppg3_mixed})
    po = {k: clean(v) for k, v in po.items()}
    r.update({f"post_{k}": v for k, v in po.items()}); J["postdraft"] = po
    # mock / post-draft / mixed (2027)
    mo = {}
    if m is not None:
        mo.update({k: m[k] for k in mk.columns if k != "key"})
        q = ppg[(ppg.key == key) & (ppg.position == P)]
        if len(q): mo.update({"proj_ppg3_post": q.iloc[0].proj_ppg3_post, "proj_ppg3_mixed": q.iloc[0].proj_ppg3_mixed})
    mo = {k: clean(v) for k, v in mo.items()}
    r.update({f"mock_{k}": v for k, v in mo.items()}); J["mock_postdraft_mixed"] = mo
    pin = {}
    if m is not None:
        pi = post_in[(post_in.key == key) & (post_in.position == P)]
        pin = {row.input: clean(row.value) for row in pi.itertuples()}
    r.update({f"postin_{k}": v for k, v in pin.items()}); J["postdraft_inputs_mock"] = pin
    # college pool row
    col = {}
    if me is not None:
        skip = {"athlete_id", "key", "name", "player", "position", "class", "round", "pick", "gsis_id", "nfl_college", "nfl_pos"}
        col = {k: clean(me[k]) for k in pool.columns if k not in skip}
    r.update({f"col_{k}": v for k, v in col.items()}); J["college"] = col
    # inputs: value, percentile, better-than, SHAP
    inputs, shap_src = [], None
    if me is not None:
        s = B.shap[P]; s = s[(s.athlete_id == me.athlete_id) & (s["class"] == cls)]
        if len(s): rows = [(x.variable, x.shap) for x in s.itertuples()]; shap_src = "SHAP file"
        elif P != "TE":
            rows = []
            for v in VARS[P]:
                a, b, nac = LIN[(P, v)]; x = me[v] if v in me.index else np.nan
                rows.append((v, (a + b * float(x)) if pd.notna(x) else nac))
            shap_src = "rebuilt from the linear model"
        else: rows = [(v, np.nan) for v in VARS[P]]; shap_src = "pending (TE xgboost; next PC pd_03 run)"
        for v, sh in rows:
            x = me[v] if v in me.index else np.nan
            x = float(x) if pd.notna(x) else np.nan
            pc = B.pctile(P, v, x) if v not in B.BINARY else np.nan
            better = B.good_pct(P, v, x) if v not in B.BINARY and B.DIR[P].get(v, 0) != 0 else np.nan
            it = {"var": v, "label": B.LABEL.get(v, v), "value": clean(x), "display": B.fmt_val(v, x) if cls == 2027 else B.fmt_val(v, x).replace(" (12-game pace)", ""),
                  "percentile": clean(pc), "better_than_pct": clean(better), "shap": clean(sh), "weight": clean(B.W[P].get(v, 0.0))}
            inputs.append(it)
            r.update({f"in_{v}_value": it["value"], f"in_{v}_pct": it["percentile"], f"in_{v}_better": it["better_than_pct"], f"in_{v}_shap": it["shap"]})
    inputs.sort(key=lambda d: -abs(d["shap"] or 0)); J["model_inputs"] = inputs; J["shap_source"] = shap_src; r["shap_source"] = shap_src
    r["shap_total"] = clean(sum(d["shap"] or 0 for d in inputs)) if inputs and shap_src and not shap_src.startswith("pending") else None
    # heatmap percentiles
    pk = m.pick if m is not None else pk_real
    hm = {}
    if me is not None:
        for lab, mp in B.COLS:
            v = mp[P]; x = float(me[v]) if pd.notna(me[v]) else np.nan
            hm[lab.replace("\n", " ").lower().replace(" ", "_")] = clean(B.good_pct(P, v, x, d=-1 if v == "yrs_since_hs" else 1))
    hm["draft_slot"] = clean(B.pick_pct(P, pk)) if pk is not None else None
    r.update({f"hm_{k}": v for k, v in hm.items()}); J["heatmap_percentiles"] = hm
    # drivers and comps
    ups = [d for d in inputs if (d["shap"] or 0) > 0][:3]; dns = [d for d in inputs if (d["shap"] or 0) < 0][:3]
    why = {"top_up": "; ".join(f"{d['label']} {d['display']} ({d['shap']:+.2f})" for d in ups),
           "top_down": "; ".join(f"{d['label']} {d['display']} ({d['shap']:+.2f})" for d in dns)}
    r.update({f"why_{k}": v for k, v in why.items()}); J["why"] = why
    cps = []
    if me is not None:
        cps = [c for c in B.comps({"pos": P, "me": me, "pick": pk}, n=4) if not (c["name"] == me["name"] and c["cls"] == cls)][:3]
        for i, c in enumerate(cps, 1):
            r.update({f"comp{i}_name": c["name"], f"comp{i}_class": c["cls"], f"comp{i}_pick": c["pick"],
                      f"comp{i}_match_pct": round(c["sim"], 1), f"comp{i}_result": f"{c['res']}, {c['hit']}"})
    J["comps"] = [{**c, "sim": round(c["sim"], 1)} for c in cps]
    J["comp_basis"] = ("college profile + " + ("mock" if m is not None else "real") + " draft slot (50/50)") if pk is not None else "college profile only (no pick)"
    r["comp_basis"] = J["comp_basis"]
    recs.append(r); nested.append(J)

df = pd.DataFrame(recs)
df["_v"] = df.val_rookie_rank.fillna(9999) if "val_rookie_rank" in df else 9999
df = df.sort_values(["id_class", "val_rookie_rank", "val_board_value_rank", "pre_score"], ascending=[False, True, True, False],
                    na_position="last").drop(columns="_v").reset_index(drop=True)
idx = {(a, b, c): i for i, (a, b, c) in enumerate(zip(df.id_name, df.id_position, df.id_class))}
nested.sort(key=lambda j: idx[(j["name"], j["position"], j["class"])])
df.to_csv(os.path.join(OUTD, "prospects_master.csv"), index=False)
meta = {"title": "Prospect Actuary prospect master file (all classes)", "built_from": "Football repo model outputs + site engine values",
        "league": site["league"], "asof": site["asof"], "n": len(nested), "classes": sorted({int(c) for c in df.id_class}),
        "license": "CC BY 4.0. Source: Prospect Actuary (kylemschyma.github.io/prospect-actuary)",
        "notes": ["2026 college counting stats are pro-rated to a 12-game pace until the season is complete.",
                  "SHAP = contribution to the log-odds of an any-tier season in NFL years 1-3 vs an average past prospect (pre-draft model).",
                  "Percentiles are within position vs past prospects 2010-2026; better_than_pct is oriented so 100 = best for the grade.",
                  "Comps are a profile match, not a prediction (method A100 in the Football RESEARCH_HANDOFF); never the player himself.",
                  "Values: 2027 = projected rookie value; earlier classes = today's dynasty/redraft value if still valued."]}
json.dump({"meta": meta, "prospects": nested}, open(os.path.join(OUTD, "prospects_master.json"), "w"), separators=(",", ":"),
          default=lambda o: clean(o), allow_nan=False)
# data dictionary
def describe(c):
    for pre, txt in [("id_", "identity"), ("val_", "site default league value (site engine)"), ("pre_", "pre-draft board / college-only model"), ("post_", "post-draft grade (drafted classes)"),
                     ("mock_", "mock grading: post-draft, mixed, best/worst mock pick"), ("postin_", "post-draft model input at his mock pick"),
                     ("col_", "college pool field (2026 season pro-rated to 12 games)"), ("hm_", "heatmap percentile (100 = best)"),
                     ("why_", "top drivers (SHAP)"), ("comp", "closest past prospect (A100)")]:
        if c.startswith(pre): return txt
    if c.startswith("in_"):
        for suf, txt in [("_value", "model input raw value"), ("_pct", "percentile vs past prospects at the position"),
                         ("_better", "percentile oriented 100 = best for the grade"), ("_shap", "SHAP, log-odds of any-tier season")]:
            if c.endswith(suf): return txt + ": " + B.LABEL.get(c[3:-len(suf)], c[3:-len(suf)])
    return "summary"
pd.DataFrame({"column": df.columns, "meaning": [describe(c) for c in df.columns]}).to_csv(os.path.join(OUTD, "prospects_master_columns.csv"), index=False)
print(f"master file: {len(df)} prospects, {len(df.columns)} columns")
