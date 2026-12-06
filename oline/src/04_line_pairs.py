"""Test B (L3 'La Bandada' gate): are there enough adjacent cohort OL pairs, and is their coordination a stable trait?

Adjacent pair: two cohort OL on the same team and play, lateral gap at the snap 0.8-2.5 yd, depth gap < 1.5 yd.
Coordination per play (frames 0-20): correlation of the two players' lateral velocities (vy), and the lag (frames)
that maximizes the cross-correlation (who follows whom).
Gate: >= 30 pairs with >= 30 shared snaps, and split-half reliability of pair coordination >= 0.4.
Also: does pair coordination relate to the pair's mean pressure over expected?
"""
import numpy as np
import pandas as pd
from scipy import stats
from common import CACHE, spearman_brown, save

pl = pd.read_parquet(CACHE("players.parquet"))
pb = pd.read_parquet(CACHE("pb.parquet")).merge(pl[["nfl_id", "pos"]], on="nfl_id")
pb["db_bin"] = pd.cut(pb.dropback_duration, [0, 2, 2.5, 3, 3.5, 99], labels=False).fillna(-1)
pb["rush_bin"] = pb.pass_rushers_encountered.clip(upper=2).fillna(-1)
pb["ppp_oe"] = pb.ppp - pb.groupby(["pos", "rush_bin", "db_bin", "down"]).ppp.transform("mean")

fr = pd.read_parquet(CACHE("frames.parquet"), columns=["game_id", "play_id", "nfl_id", "f", "x", "y", "vy", "cpos"])
fr = fr[(fr.cpos == "OL") & fr.f.between(0, 20)].merge(pb[["game_id", "play_id", "nfl_id", "team_abbr"]],
                                                        on=["game_id", "play_id", "nfl_id"])
s0 = fr[fr.f == 0]
p = s0.merge(s0, on=["game_id", "play_id", "team_abbr"], suffixes=("_a", "_b"))
p = p[(p.nfl_id_a < p.nfl_id_b)]
p = p[(abs(p.y_a - p.y_b).between(0.8, 2.5)) & (abs(p.x_a - p.x_b) < 1.5)][["game_id", "play_id", "nfl_id_a", "nfl_id_b"]]

V = fr.pivot_table(index=["game_id", "play_id", "nfl_id"], columns="f", values="vy")
rows = []
for r in p.itertuples(index=False):
    try:
        a, b = V.loc[(r.game_id, r.play_id, r.nfl_id_a)].values, V.loc[(r.game_id, r.play_id, r.nfl_id_b)].values
    except KeyError:
        continue
    ok = ~(np.isnan(a) | np.isnan(b))
    if ok.sum() < 15 or a[ok].std() < 1e-3 or b[ok].std() < 1e-3:
        continue
    a, b = a[ok], b[ok]
    cc = {lag: np.corrcoef(a[max(0, lag):len(a) + min(0, lag)], b[max(0, -lag):len(b) - max(0, lag)])[0, 1] for lag in range(-3, 4)}
    best = max(cc, key=cc.get)
    rows.append(dict(game_id=r.game_id, play_id=r.play_id, a=r.nfl_id_a, b=r.nfl_id_b, sync=cc[0], lag=best))
pp = pd.DataFrame(rows)
po = pb.set_index(["game_id", "play_id", "nfl_id"]).ppp_oe
pp["ppp_oe"] = (po.reindex(list(zip(pp.game_id, pp.play_id, pp.a))).values + po.reindex(list(zip(pp.game_id, pp.play_id, pp.b))).values) / 2

n = pp.groupby(["a", "b"]).size()
pp["half"] = pp.game_id % 2
h = pp.groupby(["a", "b", "half"]).sync.mean().unstack()
hn = pp.groupby(["a", "b", "half"]).size().unstack(fill_value=0)
h = h[(hn[0] >= 15) & (hn[1] >= 15)].dropna()
r = stats.spearmanr(h[0], h[1])[0] if len(h) > 5 else np.nan
pair = pp.groupby(["a", "b"]).agg(snaps=("sync", "size"), sync=("sync", "mean"), ppp_oe=("ppp_oe", "mean")).reset_index()
big = pair[pair.snaps >= 30]
rho = stats.spearmanr(big.sync, big.ppp_oe, nan_policy="omit")
save(pd.DataFrame([dict(pair_snaps=len(pp), pairs=len(n), pairs_ge30=(n >= 30).sum(), pairs_ge100=(n >= 100).sum(),
                        median_sync=round(pp.sync.median(), 2), sync_split_half=round(r, 2), sync_sb=round(spearman_brown(r), 2),
                        n_pairs_reliability=len(h), sync_vs_ppp_oe_rho=round(rho[0], 2), sync_vs_ppp_oe_p=round(rho[1], 3))]),
     "04_line_pairs.csv")
