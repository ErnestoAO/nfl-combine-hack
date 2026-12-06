"""Test C: do OL Combine drill movements show up in the first second of NFL pass sets?

Game side (per OL, median over pass-block snaps, first 1 s after the snap):
  set_depth   backward displacement at f=10 (yd; offense moves toward +x, so depth = -dx)
  set_lat     |lateral displacement| at f=10
  set_speed   peak speed in f 0-10
Drill side (per OL, best attempt): peak_v, peak_acc, peak_dec, disp_1s for the OL drills.
Within position (T/G/C), partial Spearman controlling for weight. Go if any |rho| >= 0.3 with CI excluding 0.
Also: split-half reliability of the game features (game parity) - a feature that is not stable cannot transfer.
"""
import numpy as np
import pandas as pd
from scipy import stats
from common import CACHE, partial_spearman, boot_ci, bh, spearman_brown, save

MIN_SNAPS = 50
pl = pd.read_parquet(CACHE("players.parquet"))
pb = pd.read_parquet(CACHE("pb.parquet"))[["game_id", "play_id", "nfl_id"]]
fr = pd.read_parquet(CACHE("frames.parquet"), columns=["game_id", "play_id", "nfl_id", "f", "dx", "dy", "v", "cpos"])
fr = fr[(fr.cpos == "OL") & (fr.f.between(0, 10))].merge(pb, on=["game_id", "play_id", "nfl_id"])

snap = fr.groupby(["game_id", "play_id", "nfl_id"]).agg(set_speed=("v", "max")).reset_index()
f10 = fr[fr.f == 10][["game_id", "play_id", "nfl_id", "dx", "dy"]]
snap = snap.merge(f10, on=["game_id", "play_id", "nfl_id"])
snap["set_depth"], snap["set_lat"] = -snap.dx, snap.dy.abs()
feats = ["set_depth", "set_lat", "set_speed"]

# reliability of game features
snap["half"] = snap.game_id % 2
h = snap.groupby(["nfl_id", "half"])[feats].median().unstack()
n = snap.groupby(["nfl_id", "half"]).size().unstack()
h = h[(n[0] >= MIN_SNAPS / 2) & (n[1] >= MIN_SNAPS / 2)]
save(pd.DataFrame([dict(feature=f, n_players=len(h), split_half=round(stats.spearmanr(h[f][0], h[f][1])[0], 2),
                        sb=round(spearman_brown(stats.spearmanr(h[f][0], h[f][1])[0]), 2)) for f in feats]),
     "03_game_feature_reliability.csv")

game = snap.groupby("nfl_id").agg(**{f: (f, "median") for f in feats}, snaps=("set_depth", "size")).reset_index()
game = game[game.snaps >= MIN_SNAPS].merge(pl[["nfl_id", "pos", "weight"]], on="nfl_id")

# drill side: best attempt per player and drill
dr = pd.read_parquet(CACHE("drills.parquet")).merge(pl[pl.cpos == "OL"][["nfl_id"]], on="nfl_id")
dfeat = ["peak_v", "peak_acc", "peak_dec", "disp_1s"]
best = dr.groupby(["nfl_id", "drill"])[dfeat].max().reset_index()
print("OL drills:", best.drill.value_counts().to_dict())

rows = []
for drill, d in best.groupby("drill"):
    m = game.merge(d, on="nfl_id")
    if len(m) < 25:
        continue
    for df_ in dfeat:
        for gf in feats:
            s = m[["pos", "weight", df_, gf]].dropna()
            s = s[s.groupby("pos")[gf].transform("size") >= 5]
            for c in ["weight", df_, gf]:
                s[c] = s[c] - s.groupby("pos")[c].transform("mean")
            x, y, z = s[df_].values, s[gf].values, s.weight.values
            rho = partial_spearman(x, y, z)
            ci = boot_ci(lambda i: partial_spearman(x[i], y[i], z[i]), len(s), B=1000)
            t = rho * np.sqrt((len(s) - 3) / max(1e-9, 1 - rho ** 2))
            rows.append(dict(drill=drill, drill_feature=df_, game_feature=gf, n=len(s), rho=round(rho, 2),
                             ci_lo=round(ci[0], 2), ci_hi=round(ci[1], 2), p=2 * stats.t.sf(abs(t), len(s) - 3)))
out = pd.DataFrame(rows)
out["q_bh"] = bh(out.p).round(3)
out["p"] = out.p.round(4)
save(out.sort_values("p"), "03_drill_transfer.csv")
print(f"tests {len(out)}, p<0.05: {(out.p < 0.05).sum()} (expected by chance {0.05 * len(out):.0f})")

# do the (very stable) pass-set features themselves relate to pressure over expected?
pbo = pd.read_parquet(CACHE("pb.parquet")).merge(pl[["nfl_id", "pos"]], on="nfl_id")
pbo["db_bin"] = pd.cut(pbo.dropback_duration, [0, 2, 2.5, 3, 3.5, 99], labels=False).fillna(-1)
pbo["rush_bin"] = pbo.pass_rushers_encountered.clip(upper=2).fillna(-1)
pbo["ppp_oe"] = pbo.ppp - pbo.groupby(["pos", "rush_bin", "db_bin", "down"]).ppp.transform("mean")
g2 = game.merge(pbo.groupby("nfl_id").ppp_oe.mean().reset_index(), on="nfl_id")
rows = []
for gf in feats:
    s = g2[["pos", "weight", gf, "ppp_oe"]].dropna().copy()
    for c in ["weight", gf, "ppp_oe"]:
        s[c] = s[c] - s.groupby("pos")[c].transform("mean")
    x, y, z = s[gf].values, s.ppp_oe.values, s.weight.values
    rho = partial_spearman(x, y, z)
    ci = boot_ci(lambda i: partial_spearman(x[i], y[i], z[i]), len(s))
    rows.append(dict(game_feature=gf, outcome="ppp_oe (lower = better)", n=len(s), rho=round(rho, 2), ci_lo=round(ci[0], 2), ci_hi=round(ci[1], 2)))
save(pd.DataFrame(rows), "03_set_vs_pressure.csv")
