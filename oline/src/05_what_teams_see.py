"""Ideas 1 + 2: what does draft slot capture, and is pass-set depth a style or a symptom?

Set features per play (offense -> +x): depth = -dx and |lateral| at 0.5 s (f=5, before most contact) and 1.0 s (f=10).
"Over expected": minus the mean of the play's cell (position x lined-up side x dropback bucket x rushers x down),
so a long QB drop or an extra rusher does not count as the lineman's style.

Tests
 S1  reliability of set-depth-over-expected (split-half by game parity)
 S2  player-level: set depth OE (0.5 s and 1 s) vs pressure OE, within position; also demeaned by team (scheme proxy)
 S3  pick vs pressure OE, before and after controlling for set style (does pick's effect shrink?)
 S4  play-level, within player: on plays where he sets deeper than his own norm, is pressure higher? (symptom check)
 S5  is set style itself predicted by pick or measurables? (what teams see vs what the Combine sees)
"""
import numpy as np
import pandas as pd
from scipy import stats
from common import CACHE, partial_spearman, boot_ci, bh, spearman_brown, save

MIN_SNAPS = 100
pl = pd.read_parquet(CACHE("players.parquet"))
pb = pd.read_parquet(CACHE("pb.parquet")).merge(pl[["nfl_id", "pos"]], on="nfl_id")
pb["db_bin"] = pd.cut(pb.dropback_duration, [0, 2, 2.5, 3, 3.5, 99], labels=False).fillna(-1)
pb["rush_bin"] = pb.pass_rushers_encountered.clip(upper=2).fillna(-1)
pb["side"] = pb.lined_up_position.fillna("NA")
pb["ppp_oe"] = pb.ppp - pb.groupby(["pos", "rush_bin", "db_bin", "down"]).ppp.transform("mean")

fr = pd.read_parquet(CACHE("frames.parquet"), columns=["game_id", "play_id", "nfl_id", "f", "dx", "dy", "cpos"])
fr = fr[(fr.cpos == "OL") & fr.f.isin([5, 10])]
w = fr.pivot_table(index=["game_id", "play_id", "nfl_id"], columns="f", values=["dx", "dy"])
w.columns = [f"{a}{b}" for a, b in w.columns]
w = w.reset_index()
w["depth05"], w["depth10"], w["lat10"] = -w.dx5, -w.dx10, w.dy10.abs()
d = pb.merge(w[["game_id", "play_id", "nfl_id", "depth05", "depth10", "lat10"]], on=["game_id", "play_id", "nfl_id"])
d = d.dropna(subset=["ppp_oe", "depth05", "depth10"])
cell = ["pos", "side", "db_bin", "rush_bin", "down"]
for c in ["depth05", "depth10", "lat10"]:
    d[c + "_oe"] = d[c] - d.groupby(cell)[c].transform("mean")
print("plays", len(d), "| side values:", d.side.value_counts().head(8).to_dict())

# ---- S1 reliability
d["half"] = d.game_id % 2
h = d.groupby(["nfl_id", "half"])[["depth05_oe", "depth10_oe", "lat10_oe"]].mean().unstack()
n = d.groupby(["nfl_id", "half"]).size().unstack()
h = h[(n[0] >= MIN_SNAPS / 2) & (n[1] >= MIN_SNAPS / 2)]
save(pd.DataFrame([dict(feature=c, n_players=len(h), split_half=round(stats.spearmanr(h[c][0], h[c][1])[0], 2),
                        sb=round(spearman_brown(stats.spearmanr(h[c][0], h[c][1])[0]), 2))
                   for c in ["depth05_oe", "depth10_oe", "lat10_oe"]]), "05_S1_set_reliability.csv")

# ---- player table
team = d.groupby("nfl_id").team_abbr.agg(lambda s: s.mode().iat[0])
P = d.groupby("nfl_id").agg(snaps=("ppp", "size"), ppp_oe=("ppp_oe", "mean"), depth05_oe=("depth05_oe", "mean"),
                            depth10_oe=("depth10_oe", "mean"), lat10_oe=("lat10_oe", "mean")).reset_index()
P = P[P.snaps >= MIN_SNAPS].merge(pl, on="nfl_id")
P["team"] = P.nfl_id.map(team)
print("players", len(P), P.pos.value_counts().to_dict())


def wpos(df, cols, by="pos"):
    df = df.copy()
    for c in cols:
        df[c] = df[c] - df.groupby(by)[c].transform("mean")
    return df


def test(df, x, y, z=(), label="", by="pos"):
    s = wpos(df[[by, x, y, *z]].dropna(), [x, y, *z], by)
    Z = s[list(z)].values if z else None
    xv, yv = s[x].values, s[y].values
    rho = partial_spearman(xv, yv, Z)
    ci = boot_ci(lambda i: partial_spearman(xv[i], yv[i], None if Z is None else Z[i]), len(s))
    k = len(z)
    t = rho * np.sqrt((len(s) - 2 - k) / max(1e-9, 1 - rho ** 2))
    return dict(test=label, x=x, y=y, control=",".join(z) or "none", within=by, n=len(s), rho=round(rho, 2),
                ci_lo=round(ci[0], 2), ci_hi=round(ci[1], 2), p=round(2 * stats.t.sf(abs(t), len(s) - 2 - k), 4))


# ---- S2 set style vs pressure
rows = [test(P, f, "ppp_oe", label="S2") for f in ["depth05_oe", "depth10_oe", "lat10_oe"]]
P["pos_team"] = P.pos + "_" + P.team
multi = P.groupby("team").nfl_id.transform("size") >= 2
rows += [test(P[multi].assign(team_=P.team), f, "ppp_oe", label="S2 within team", by="team") for f in ["depth05_oe", "depth10_oe"]]
rows += [test(P, f, "ppp_oe", z=("weight",), label="S2 +weight") for f in ["depth05_oe", "depth10_oe"]]
# ---- S3 pick before / after style
rows += [test(P, "pick", "ppp_oe", label="S3 pick alone"),
         test(P, "pick", "ppp_oe", z=("depth10_oe",), label="S3 pick | depth10"),
         test(P, "pick", "ppp_oe", z=("depth05_oe", "depth10_oe", "lat10_oe"), label="S3 pick | all set style"),
         test(P, "depth10_oe", "ppp_oe", z=("pick",), label="S3 depth10 | pick")]
# ---- S5 is style predicted by pick / Combine?
for x in ["pick", "weight", "arm", "forty", "ten_yd_split", "short_shuttle", "three_cone", "ngs_athleticism_score", "age"]:
    rows.append(test(P, x, "depth10_oe", label="S5 -> depth10"))
out = pd.DataFrame(rows)
out["q_bh_S5"] = np.where(out.test.str.startswith("S5"), np.nan, np.nan)
s5 = out.test.str.startswith("S5")
out.loc[s5, "q_bh_S5"] = bh(out.loc[s5, "p"]).round(3)
save(out, "05_S2_S3_S5_player_tests.csv")

# ---- S4 within-player, play level: deviation from own mean depth vs own pressure deviation
d = d[d.nfl_id.isin(P.nfl_id)]
for c in ["depth05_oe", "depth10_oe", "ppp_oe"]:
    d[c + "_wp"] = d[c] - d.groupby("nfl_id")[c].transform("mean")
r_wp = {c: stats.spearmanr(d[c + "_wp"], d.ppp_oe_wp)[0] for c in ["depth05_oe", "depth10_oe"]}
# per-player slopes -> share of players with positive slope (robust to pooling)
sl = d.groupby("nfl_id").apply(lambda g: stats.spearmanr(g.depth05_oe, g.ppp_oe)[0], include_groups=False)
save(pd.DataFrame([dict(plays=len(d), players=d.nfl_id.nunique(), rho_within_player_depth05=round(r_wp["depth05_oe"], 3),
                        rho_within_player_depth10=round(r_wp["depth10_oe"], 3),
                        median_player_rho_depth05=round(sl.median(), 3), share_players_positive=round((sl > 0).mean(), 2))]),
     "05_S4_within_player.csv")

# ---- R robustness of the pick finding
R = [test(P, "pick", "ppp_oe", label="R pick, all"),
     test(P[~P.undrafted], "pick", "ppp_oe", label="R pick, drafted only"),
     test(P[multi], "pick", "ppp_oe", label="R pick, within team", by="team"),
     test(P.assign(lpick=np.log(P.pick)), "lpick", "ppp_oe", label="R log pick"),
     test(P, "pick", "ppp_oe", z=("snaps",), label="R pick | snaps")]
for pos in ["T", "G"]:
    s = P[P.pos == pos]
    r_, p_ = stats.spearmanr(s.pick, s.ppp_oe)
    R.append(dict(test=f"R pick, {pos} only", x="pick", y="ppp_oe", control="none", within=pos, n=len(s), rho=round(r_, 2), p=round(p_, 4)))
# team-level share of variance in set depth and pressure (how much is scheme?)
for c in ["depth10_oe", "ppp_oe"]:
    s = P[multi]
    between = s.groupby("team")[c].transform("mean")
    R.append(dict(test=f"R team share of variance: {c}", x="team", y=c, n=len(s), rho=round(between.var() / s[c].var(), 2)))
save(pd.DataFrame(R), "05_R_robustness.csv")
