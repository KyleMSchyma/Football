"""pd_22_value_rank.py: top 48 per class (2010-2027) by rookie Value in the site default league, for pd_22 --top48.
Value = the site's own engine (shared/engine.js prospectValue, mixed model, 12 tm SF PPR 2 FLEX) via
Pick_Pocket_Research pp_01_build.py + pp_02_values.js, 'mixed' lens, column v_sf. 2010-26 = draft-day value at the real
pick; 2027 = Kyle's mock (share-drafted weighted), mocked prospects only (unmocked ones have no post-draft card).
usage (in an empty work dir):
  python3 <Football>/Pick_Pocket_Research/pp_01_build.py && node <Football>/Pick_Pocket_Research/pp_02_values.js <prospect-actuary>/
  python3 <Football>/PostDraft_Model/pd_22_value_rank.py            -> hex_value_rank.csv
  HEX_RANK=hex_value_rank.csv HEX_OUT=<dir> Rscript pd_22_stat_hexagons.R --top48   (run from PostDraft_Model)"""
import pandas as pd
P = pd.read_csv('outputs/pp_prospects.csv'); V = pd.read_csv('outputs/pp_values.csv')
D = P.merge(V, on='id'); D = D[D.lens == 'mixed']
D = pd.concat([D[D.cls <= 2026], D[(D.cls == 2027) & D.share_drafted.gt(0)]])
D = D.sort_values(['cls', 'v_sf'], ascending=[True, False]); D['rank'] = D.groupby('cls').cumcount() + 1
T = D[D['rank'] <= 48][['cls', 'pos', 'name', 'pick', 'v_sf', 'rank']].rename(columns={'cls': 'class', 'pos': 'position', 'v_sf': 'value'})
T.to_csv('hex_value_rank.csv', index=False); print(T.groupby('class').size().to_string())
