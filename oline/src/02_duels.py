"""Test A (rookie OL vs rookie DL duels) + reach gap.

Duel rule: on an OL pass-block snap, the closest cohort DL whose mean distance to the OL over
frames 5-15 after the snap (0.5-1.5 s) is < DUEL_YD. One duel per OL per play.
Outcome: the OL's NGS peak pressure probability on that play, as pressure over expected (ppp_oe, from 01).

Gate (go if both hold):
  1. >= 60 OL and >= 60 DL with >= 10 duels each
  2. OL duel rating (ridge OL + DL effects) split-half reliability >= 0.5
Reach gap: effect of (OL arm - DL arm) on ppp_oe, with OL and DL position controls; bootstrap over OL players.
"""
import numpy as np
import pandas as pd
from scipy import stats
from common import CACHE, spearman_brown, save

DUEL_YD = 2.0
pl = pd.read_parquet(CACHE("players.parquet"))
pb = pd.read_parquet(CACHE("pb.parquet")).merge(pl[["nfl_id", "pos"]], on="nfl_id")
fr = pd.read_parquet(CACHE("frames.parquet"), columns=["game_id", "play_id", "nfl_id", "f", "x", "y", "cpos"])

# pressure over expected (same cells as 01)
pb["db_bin"] = pd.cut(pb.dropback_duration, [0, 2, 2.5, 3, 3.5, 99], labels=False).fillna(-1)
pb["rush_bin"] = pb.pass_rushers_encountered.clip(upper=2).fillna(-1)
pb["ppp_oe"] = pb.ppp - pb.groupby(["pos", "rush_bin", "db_bin", "down"]).ppp.transform("mean")

# ---- duel detection
w = fr[(fr.f >= 5) & (fr.f <= 15)]
ol = w[w.cpos == "OL"].merge(pb[["game_id", "play_id", "nfl_id"]], on=["game_id", "play_id", "nfl_id"])
dl = w[w.cpos == "DL"]
m = ol.merge(dl, on=["game_id", "play_id", "f"], suffixes=("_ol", "_dl"))
m["dist"] = np.hypot(m.x_ol - m.x_dl, m.y_ol - m.y_dl)
pair = m.groupby(["game_id", "play_id", "nfl_id_ol", "nfl_id_dl"]).dist.agg(["mean", "size"]).reset_index()
pair = pair[(pair["size"] >= 8) & (pair["mean"] < DUEL_YD)]
pair = pair.sort_values("mean").drop_duplicates(["game_id", "play_id", "nfl_id_ol"])
du = pair.rename(columns={"nfl_id_ol": "ol", "nfl_id_dl": "dl", "mean": "dist"}).merge(
    pb.rename(columns={"nfl_id": "ol"})[["game_id", "play_id", "ol", "pos", "ppp", "ppp_oe", "pressure"]],
    on=["game_id", "play_id", "ol"])
du = du.merge(pl[["nfl_id", "pos", "arm", "weight"]].rename(columns={"nfl_id": "dl", "pos": "dl_pos", "arm": "dl_arm", "weight": "dl_wt"}), on="dl")
du = du.merge(pl[["nfl_id", "arm", "weight"]].rename(columns={"nfl_id": "ol", "arm": "ol_arm", "weight": "ol_wt"}), on="ol")
du = du.dropna(subset=["ppp_oe"]).reset_index(drop=True)
du.to_parquet(CACHE("duels.parquet"))

n_ol, n_dl = du.groupby("ol").size(), du.groupby("dl").size()
gate = pd.DataFrame([dict(rule=f"mean distance < {DUEL_YD} yd over 0.5-1.5 s", duels=len(du), pairs=du[["ol", "dl"]].drop_duplicates().shape[0],
                          ol_players=len(n_ol), dl_players=len(n_dl), ol_ge10=(n_ol >= 10).sum(), dl_ge10=(n_dl >= 10).sum(),
                          pressure_rate=round(du.pressure.mean(), 3), median_dist=round(du.dist.median(), 2))])
save(gate, "02_duel_counts.csv")


# ---- paired rating: ppp_oe = theta_OL + phi_DL + e (ridge), split-half reliability of theta
def ridge_ratings(d, lam=20.0):
    ols, dls = d.ol.astype("category"), d.dl.astype("category")
    no, nd = len(ols.cat.categories), len(dls.cat.categories)
    X = np.zeros((len(d), no + nd))
    X[np.arange(len(d)), ols.cat.codes] = 1
    X[np.arange(len(d)), no + dls.cat.codes] = -1          # a good DL raises pressure -> subtract
    y = d.ppp_oe.values - d.ppp_oe.mean()
    beta = np.linalg.solve(X.T @ X + lam * np.eye(no + nd), X.T @ y)
    return pd.Series(-beta[:no], index=ols.cat.categories)  # higher = better blocker


du["half"] = du.game_id % 2
a, b = ridge_ratings(du[du.half == 0]), ridge_ratings(du[du.half == 1])
cnt = du.groupby(["ol", "half"]).size().unstack(fill_value=0)
keep = cnt[(cnt[0] >= 5) & (cnt[1] >= 5)].index
ab = pd.concat([a, b], axis=1).loc[lambda x: x.index.isin(keep)].dropna()
r = stats.spearmanr(ab[0], ab[1])[0] if len(ab) > 5 else np.nan
# comparison: plain mean ppp_oe on duels, same players
mm = du.groupby(["ol", "half"]).ppp_oe.mean().unstack().loc[ab.index]
r_raw = stats.spearmanr(mm[0], mm[1])[0] if len(ab) > 5 else np.nan
save(pd.DataFrame([dict(ol_players=len(ab), rating_split_half=round(r, 2), rating_sb=round(spearman_brown(r), 2),
                        raw_mean_split_half=round(r_raw, 2))]), "02_duel_reliability.csv")

# ---- reach gap
rg = du.dropna(subset=["ol_arm", "dl_arm"]).copy()
rg["arm_gap"] = rg.ol_arm - rg.dl_arm
rg["wt_gap"] = rg.ol_wt - rg.dl_wt
X_cols = ["arm_gap", "wt_gap"]
D = pd.get_dummies(rg[["pos", "dl_pos"]].astype(str), drop_first=True).astype(float)
X = np.column_stack([np.ones(len(rg)), rg[X_cols].values, D.values])
y = rg.ppp_oe.values


def coefs(idx):
    return np.linalg.lstsq(X[idx], y[idx], rcond=None)[0][1:3]


est = coefs(np.arange(len(rg)))
players = rg.ol.unique()
rows_by = rg.groupby("ol").indices
rng = np.random.default_rng(0)
boot = np.array([coefs(np.concatenate([rows_by[p] for p in rng.choice(players, len(players))])) for _ in range(1000)])
lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
save(pd.DataFrame(dict(term=X_cols, per_unit=["1 inch arm", "1 lb weight"], effect_on_ppp_oe=est.round(4),
                       ci_lo=lo.round(4), ci_hi=hi.round(4), duels=len(rg), ol_players=len(players))), "02_reach_gap.csv")

# ---- geometric duel outcome (per duel, not per play): how deep the DL got past the OL's snap spot at 2.5 s
# penetration = OL snap x - DL x at f=25 (offense moves toward +x, so a DL moving into the backfield lowers x)
f25 = fr[fr.f == 25][["game_id", "play_id", "nfl_id", "x"]]
s0 = fr[fr.f == 0][["game_id", "play_id", "nfl_id", "x"]]
g = du.merge(s0.rename(columns={"nfl_id": "ol", "x": "ol_x0"}), on=["game_id", "play_id", "ol"]) \
      .merge(f25.rename(columns={"nfl_id": "dl", "x": "dl_x25"}), on=["game_id", "play_id", "dl"])
g["pen"] = g.ol_x0 - g.dl_x25
g["pen_oe"] = g.pen - g.groupby(["pos", "dl_pos"]).pen.transform("mean")
g["ppp_oe_keep"] = g.ppp_oe
g["ppp_oe"] = -g.pen_oe          # reuse ridge_ratings: higher = better blocker
a, b = ridge_ratings(g[g.half == 0]), ridge_ratings(g[g.half == 1])
ab = pd.concat([a, b], axis=1).loc[lambda x: x.index.isin(keep)].dropna()
r_pen = stats.spearmanr(ab[0], ab[1])[0]
r_link = stats.spearmanr(g.pen, g.ppp_oe_keep)[0]
save(pd.DataFrame([dict(outcome="DL penetration past OL snap spot at 2.5 s", duels=len(g), ol_players=len(ab),
                        rating_split_half=round(r_pen, 2), rating_sb=round(spearman_brown(r_pen), 2),
                        median_pen_yd=round(g.pen.median(), 2), rho_pen_vs_ppp_oe_per_duel=round(r_link, 2))]),
     "02_duel_geometric.csv")
