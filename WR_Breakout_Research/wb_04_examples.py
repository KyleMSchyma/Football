"""WR breakout research, step 1d: example-player tables (markdown) for STEP1.md. Run after wb_02_labels.py.
-> out/wb_examples.md"""
import pandas as pd
d = pd.read_csv("out/wb_labels.csv", low_memory=False); e = d[d.season <= 2024]
COLS = {"name": "WR", "yr": "Outcome yr", "age_next": "Age", "ppg": "PPG yr before", "expected": "Expected", "ppg1": "Actual",
        "h1_ppg1": "1st half", "h2_ppg1": "2nd half", "z": "z", "rank_t": "Rank before", "rank_t1": "Rank after", "ppg2": "PPG yr after"}
out = []
def show(title, x, n=12, note=""):
    x = x.assign(yr=x.season + 1)[list(COLS)].head(n).rename(columns=COLS)
    for c in ["Rank before", "Rank after"]: x[c] = x[c].map(lambda v: "" if pd.isna(v) else int(v))
    out.append(f"### {title}\n\n{note}\n\n" + x.round(1).to_markdown(index=False) + "\n")
show("Biggest breakouts (proposed rule), 2013-2025", e[e.bo_R2G].sort_values("z", ascending=False), 15)
show("Biggest declines (proposed rule), 2013-2025", e[e.de_R2G].sort_values("z"), 15)
show("2025 breakouts", e[e.bo_R2G & (e.season == 2024)].sort_values("z", ascending=False), 20)
show("2025 declines", e[e.de_R2G & (e.season == 2024)].sort_values("z"), 20)
show("Cut by the both-halves rule (a hot stretch, not a new level)", e[e.bo_R1 & ~e.bo_R2].sort_values("z", ascending=False), 8)
show("Cut by the real-move guard (under +2 PPG on his own last season)", e[e.bo_R2 & ~e.bo_R2G].sort_values("z", ascending=False), 10,
     "Players who already broke out the year before and held the level (credibility still lags behind them), or who only aged slower than the curve.")
show("Second straight tagged season (kept, flagged as a repeat)", e[e.bo_repeat].sort_values("z", ascending=False), 10)
show("Breakouts that did NOT hold the following season (pass proposed, fail two-season)", e[e.bo_R2G & ~e.bo_R3G & (e.g2 >= 4)].sort_values("z", ascending=False), 10)
f = d[d.season == 2025]
show("2026 so far (weeks 1-13, provisional)", f[f.bo_R2G].sort_values("z", ascending=False), 12, "Breakouts")
show("2026 so far, declines (weeks 1-13, provisional)", f[f.de_R2G].sort_values("z"), 12)
open("out/wb_examples.md", "w").write("\n".join(out)); print("\n".join(out))
