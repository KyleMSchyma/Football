"""
2027 prospect master file (Kyle, 2026-11-29): one file with everything we have on every 2027 prospect.

Who: every 2027 prospect on the pre-draft board (pd_player_grades.csv, class 2027) plus everyone in Kyle's mock
(pd_post_2027_mock_grades.csv) who is not on that board. One row per prospect.

What (CSV column prefixes; the JSON nests the same groups):
  id_*      name, position, school, class, CFBD athlete id
  rank_*    site rookie rank (mock, by value), pre-draft board rank, position ranks
  val_*     site default league values (12-team SF PPR 2 FLEX) from the site's own engine via pp_values.js:
            mixed (mock) value with best/worst mock-pick values and overall dynasty-board rank, and the pre-draft
            board Value column
  pre_*     every column of the pre-draft board row + drafted recalibration + P(declare) refit + projected PPG
  mock_*    every column of the mock grading row (post-draft, mixed, best/worst pick) + projected PPG
  postin_*  every post-draft model input used for his mock pick (pd_post_2027_mock_inputs.csv)
  col_*     every college field in the pre-draft pool (2026 season pro-rated to 12 games, careers, recruiting)
  in_<var>_value / _pct / _better / _shap  for every pre-draft model input of his position: raw value, percentile vs
            past prospects at the position (2010-2026), oriented "better than X%" (100 = best for the grade) and
            the SHAP contribution (log-odds of an any-tier season vs an average past prospect)
  hm_*      the six heatmap percentiles used on the top-12 images
  why_*     top drivers up and down, plain-English takeaway lines
  comp1-3_* three closest past prospects (A100): name, class, pick, match %, NFL result. Prospects not in the mock
            are matched on the college profile only.

Outputs: outputs/prospects_2027_master.csv, outputs/prospects_2027_master.json, outputs/prospects_2027_columns.csv
(data dictionary). Run after the Tuesday refresh: SITE=<prospect-actuary checkout> python3 pp_02_master_file.py
"""
import json, os
import numpy as np, pandas as pd
import pp_01_top12_posts as B   # shared data, percentiles, comps, labels (its images only draw when run directly)

pdr, norm, OUTD = B.pdr, B.norm, B.OUTD
site = B.site
mixed = {norm(d["name"]) + "|" + d["pos"]: d for d in site["mixed"]}
board_vals = {norm(d["name"]) + "|" + d["pos"]: d for d in site["board"]}

gr = B.gr[B.gr["class"] == 2027].copy()
mk = B.mk.copy()
probs_d = pd.read_csv(pdr("PreDraft_Model", "pd_player_probs_drafted.csv")); probs_d = probs_d[probs_d["class"] == 2027]
probs_d["key"] = probs_d.name.map(norm)
pre_ppg = pd.read_csv(pdr("PreDraft_Model", "pd_proj_ppg.csv")); pre_ppg = pre_ppg[pre_ppg["class"] == 2027]; pre_ppg["key"] = pre_ppg.name.map(norm)
decl = pd.read_csv(pdr("PreDraft_Model", "pd_declare_2027.csv"), dtype={"athlete_id": str})
post_in = pd.read_csv(pdr("PostDraft_Model", "pd_post_2027_mock_inputs.csv")); post_in["key"] = post_in.name.map(norm)
ppg = B.ppg
pool27 = B.pool[B.pool["class"] == 2027]

def pick_row(df, key, pos):
    d = df[(df.key == key) & (df.position == pos)]
    return d.iloc[0] if len(d) else None

people = [(k, p) for k, p in zip(gr.key, gr.position)]
people += [(k, p) for k, p in zip(mk.key, mk.position) if (k, p) not in set(people)]

def clean(v):
    if v is None: return None
    if isinstance(v, (np.floating, float)): return None if not np.isfinite(v) else round(float(v), 6)   # Inf (e.g. never broke out) -> null
    if isinstance(v, (np.integer,)): return int(v)
    if isinstance(v, (np.bool_, bool)): return bool(v)
    if pd.isna(v) if not isinstance(v, (list, dict, str)) else False: return None
    return v

recs, nested = [], []
for key, P in people:
    g = pick_row(gr, key, P); m = pick_row(mk, key, P)
    me = pool27[(pool27.key == key) & (pool27.position == P)]
    me = me.iloc[0] if len(me) else None
    name = g["name"] if g is not None else m["name"]
    r = {"id_name": name, "id_position": P, "id_school": (m.school if m is not None else g.college), "id_class": 2027,
         "id_athlete_id": me.athlete_id if me is not None else None, "id_on_predraft_board": g is not None, "id_in_mock": m is not None}
    J = {"name": name, "position": P, "school": r["id_school"], "athlete_id": r["id_athlete_id"],
         "on_predraft_board": g is not None, "in_mock": m is not None}
    # values (site default league)
    mv = mixed.get(key + "|" + P); bv = board_vals.get(key + "|" + P)
    vals = {"league": site["league"], "asof": site["asof"],
            "mixed_value": mv and mv["v"], "mixed_value_best_pick": mv and mv["vb"], "mixed_value_worst_pick": mv and mv["vw"],
            "rookie_rank": mv and mv["rookie_rank"], "overall_dynasty_rank": mv and mv["ovr"],
            "board_value": bv and bv["v"], "board_value_source": bv and bv["source"], "board_value_rank": bv and bv["board_rank"],
            "board_overall_dynasty_rank": bv and bv["ovr"]}
    r.update({f"val_{k}": v for k, v in vals.items()}); J["values"] = vals
    # pre-draft
    pre = {}
    if g is not None: pre.update({k: g[k] for k in gr.columns if k != "key"})
    d = pick_row(probs_d, key, P)
    if d is not None: pre.update({"p_top_drafted": d.p_top_d, "p_top2_drafted": d.p_top2_d, "p_any_drafted": d.p_any_d})
    if me is not None:
        dc = decl[decl.athlete_id == me.athlete_id]
        if len(dc): pre["p_declare_refit"] = dc.iloc[0].p_declare_refit
    pp = pick_row(pre_ppg, key, P)
    if pp is not None: pre["proj_ppg3"] = pp.proj_ppg3
    pre = {k: clean(v) for k, v in pre.items()}
    r.update({f"pre_{k}": v for k, v in pre.items()}); J["predraft"] = pre
    # mock / post-draft / mixed
    mo = {}
    if m is not None:
        mo.update({k: m[k] for k in mk.columns if k != "key"})
        q = ppg[(ppg.key == key) & (ppg.position == P)]
        if len(q): mo.update({"proj_ppg3_post": q.iloc[0].proj_ppg3_post, "proj_ppg3_mixed": q.iloc[0].proj_ppg3_mixed})
    mo = {k: clean(v) for k, v in mo.items()}
    r.update({f"mock_{k}": v for k, v in mo.items()}); J["mock_postdraft_mixed"] = mo
    pi = post_in[(post_in.key == key) & (post_in.position == P)]
    pin = {row.input: clean(row.value) for row in pi.itertuples()}
    r.update({f"postin_{k}": v for k, v in pin.items()}); J["postdraft_inputs"] = pin
    # college pool row
    col = {}
    if me is not None:
        skip = {"athlete_id", "key", "name", "player", "position", "class", "round", "pick", "gsis_id", "best_finish_3yr",
                "total_pts_3yr", "drafted", "nfl_linked", "outcome_known", "best", "tier", "nfl_college", "nfl_pos"}
        col = {k: clean(me[k]) for k in B.pool.columns if k not in skip}
    r.update({f"col_{k}": v for k, v in col.items()}); J["college"] = col
    # inputs: value, percentile, better-than, SHAP
    inputs = []
    if me is not None:
        s = B.shap[P]; s = s[(s.athlete_id == me.athlete_id) & (s["class"] == 2027)]
        for row in s.itertuples():
            v = row.variable; x = me[v] if v in me.index else row.value
            x = float(x) if pd.notna(x) else np.nan
            pc = B.pctile(P, v, x) if v not in B.BINARY else np.nan
            better = B.good_pct(P, v, x) if v not in B.BINARY and B.DIR[P].get(v, 0) != 0 else np.nan
            it = {"var": v, "label": B.LABEL.get(v, v), "value": clean(x), "display": B.fmt_val(v, x),
                  "percentile": clean(pc), "better_than_pct": clean(better), "shap": clean(row.shap),
                  "weight": clean(B.W[P].get(v, 0.0))}
            inputs.append(it)
            r.update({f"in_{v}_value": it["value"], f"in_{v}_pct": it["percentile"], f"in_{v}_better": it["better_than_pct"], f"in_{v}_shap": it["shap"]})
    inputs.sort(key=lambda d: -abs(d["shap"] or 0)); J["model_inputs"] = inputs
    r["shap_total"] = clean(sum(d["shap"] or 0 for d in inputs)) if inputs else None
    # heatmap percentiles
    hm = {}
    if me is not None:
        for lab, mp in B.COLS:
            v = mp[P]; x = float(me[v]) if pd.notna(me[v]) else np.nan
            hm[lab.replace("\n", " ").lower().replace(" ", "_")] = clean(B.good_pct(P, v, x, d=-1 if v == "yrs_since_hs" else 1))
    pk = m.pick if m is not None else None
    hm["draft_slot"] = clean(B.pick_pct(P, pk)) if pk is not None else None
    r.update({f"hm_{k}": v for k, v in hm.items()}); J["heatmap_percentiles"] = hm
    # drivers and comps
    ups = [d for d in inputs if (d["shap"] or 0) > 0][:3]; dns = [d for d in inputs if (d["shap"] or 0) < 0][:3]
    why = {"top_up": "; ".join(f"{d['label']} {d['display']} ({d['shap']:+.2f})" for d in ups),
           "top_down": "; ".join(f"{d['label']} {d['display']} ({d['shap']:+.2f})" for d in dns)}
    r.update({f"why_{k}": v for k, v in why.items()}); J["why"] = why
    cps = []
    if me is not None:
        cps = B.comps({"pos": P, "me": me, "pick": pk})
        for i, c in enumerate(cps, 1):
            r.update({f"comp{i}_name": c["name"], f"comp{i}_class": c["cls"], f"comp{i}_pick": c["pick"],
                      f"comp{i}_match_pct": round(c["sim"], 1), f"comp{i}_result": f"{c['res']}, {c['hit']}"})
    J["comps"] = [{**c, "sim": round(c["sim"], 1)} for c in cps]
    J["comp_basis"] = "college profile + mock draft slot (50/50)" if pk is not None else "college profile only (not in the mock)"
    r["comp_basis"] = J["comp_basis"]
    recs.append(r); nested.append(J)

df = pd.DataFrame(recs)
df = df.sort_values(["val_rookie_rank", "val_board_value_rank"], na_position="last").reset_index(drop=True)
order = {(j["name"], j["position"]): i for i, j in enumerate(nested)}
nested.sort(key=lambda j: df.index[(df.id_name == j["name"]) & (df.id_position == j["position"])][0])
df.to_csv(os.path.join(OUTD, "prospects_2027_master.csv"), index=False)
meta = {"title": "Prospect Actuary 2027 prospect master file", "built_from": "Football repo model outputs + site engine values",
        "league": site["league"], "asof": site["asof"], "n": len(nested),
        "license": "CC BY 4.0. Source: Prospect Actuary (kylemschyma.github.io/prospect-actuary)",
        "notes": ["2026 college counting stats are pro-rated to a 12-game pace until the season is complete.",
                  "SHAP = contribution to the log-odds of an any-tier season in NFL years 1-3 vs an average past prospect (pre-draft model).",
                  "Percentiles are within position vs past prospects 2010-2026; better_than_pct is oriented so 100 = best for the grade.",
                  "Comps are a profile match, not a prediction (method A100 in the Football RESEARCH_HANDOFF)."]}
json.dump({"meta": meta, "prospects": nested}, open(os.path.join(OUTD, "prospects_2027_master.json"), "w"), indent=1, default=lambda o: clean(o), allow_nan=False)
# data dictionary
def describe(c):
    for pre, txt in [("id_", "identity"), ("val_", "site default league value (site engine)"), ("pre_", "pre-draft board / college-only model"),
                     ("mock_", "mock grading: post-draft, mixed, best/worst mock pick"), ("postin_", "post-draft model input at his mock pick"),
                     ("col_", "college pool field (2026 season pro-rated to 12 games)"), ("hm_", "heatmap percentile (100 = best)"),
                     ("why_", "top drivers (SHAP)"), ("comp", "closest past prospect (A100)")]:
        if c.startswith(pre): return txt
    if c.startswith("in_"):
        for suf, txt in [("_value", "model input raw value"), ("_pct", "percentile vs past prospects at the position"),
                         ("_better", "percentile oriented 100 = best for the grade"), ("_shap", "SHAP, log-odds of any-tier season")]:
            if c.endswith(suf): return txt + ": " + B.LABEL.get(c[3:-len(suf)], c[3:-len(suf)])
    return "summary"
pd.DataFrame({"column": df.columns, "meaning": [describe(c) for c in df.columns]}).to_csv(os.path.join(OUTD, "prospects_2027_columns.csv"), index=False)
print(f"master file: {len(df)} prospects, {len(df.columns)} columns")
