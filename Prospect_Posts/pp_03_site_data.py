"""
Compact site data for the player-profile section "Why the model rates him this way" (2027 prospects; Kyle 2026-11-29
"save these values for each prospect on the site"). The full master file stays in the Football repo only (Kyle 11-29).

Writes <SITE>/pre-draft/data/prospects_2027.json
Run after pp_02_master_file.py:  SITE=<prospect-actuary checkout> python3 pp_03_site_data.py
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); OUTD = os.path.join(HERE, "outputs")
dst = os.path.join(os.environ["SITE"], "pre-draft", "data")
M = json.load(open(os.path.join(OUTD, "prospects_master.json")))
out = []
for p in M["prospects"]:
    if p["class"] != 2027: continue
    pre, mo, v = p["predraft"], p["mock_postdraft_mixed"], p["values"]
    out.append({"n": pre.get("name") or mo.get("name"), "mn": mo.get("name"), "p": p["position"],
                "inp": [[d["var"], d["label"], d["display"], d["better_than_pct"] if d["better_than_pct"] is None else round(d["better_than_pct"]),
                         round(d["shap"], 3)] for d in p["model_inputs"] if d["shap"]],
                "hm": {k: (None if x is None else round(x)) for k, x in p["heatmap_percentiles"].items()},
                "cmp": [[c["name"], c["cls"], c["pick"], round(c["sim"]), c["res"], c["hit"], c["tier"]] for c in p["comps"]],
                "cb": p["comp_basis"], "rk": v["rookie_rank"], "v": v["mixed_value"] if v["mixed_value"] is not None else v["board_value"]})
meta = {k: M["meta"][k] for k in ("league", "asof", "license")}
json.dump({"meta": meta, "fields": {"inp": ["var", "label", "display", "better_than_pct", "shap"],
                                    "cmp": ["name", "class", "pick", "match_pct", "result", "tier_hit", "tier"]},
           "prospects": out}, open(os.path.join(dst, "prospects_2027.json"), "w"), separators=(",", ":"), allow_nan=False)
print("site data:", len(out), "prospects ->", dst)
