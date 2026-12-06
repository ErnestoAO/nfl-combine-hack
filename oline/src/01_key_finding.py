"""Test D (key finding, with uncertainty): do standard Combine numbers predict OL success within position?

Outcomes per lineman (REG season, >= MIN_SNAPS pass blocks):
  ppp       mean NGS peak pressure probability allowed   (lower = better)
  ppp_oe    same, minus the expected value given context (pressure over expected, see below)
  starts_py career games started per season since the draft

Within-position Spearman (T / G / C), bootstrap 95% CI over players, Benjamini-Hochberg q-values.
For starts we also report the partial correlation controlling for draft pick.
"""
import numpy as np
import pandas as pd
from scipy import stats
from common import CACHE, partial_spearman, boot_ci, bh, spearman_brown, save

MIN_SNAPS = 100
pl = pd.read_parquet(CACHE("players.parquet"))
pb = pd.read_parquet(CACHE("pb.parquet"))

# ---- pressure over expected: expected ppp from context cells (position x rushers x dropback bucket x down)
pb = pb.merge(pl[["nfl_id", "pos"]], on="nfl_id")
pb["db_bin"] = pd.cut(pb.dropback_duration, [0, 2, 2.5, 3, 3.5, 99], labels=False).fillna(-1)
pb["rush_bin"] = pb.pass_rushers_encountered.clip(upper=2).fillna(-1)
cell = ["pos", "rush_bin", "db_bin", "down"]
pb["ppp_exp"] = pb.groupby(cell).ppp.transform("mean")
pb["ppp_oe"] = pb.ppp - pb.ppp_exp

# ---- reliability of the outcomes (split by game parity)
pb["half"] = pb.game_id % 2
h = pb.groupby(["nfl_id", "half"]).agg(ppp=("ppp", "mean"), ppp_oe=("ppp_oe", "mean"), pr=("pressure", "mean"), n=("ppp", "size")).unstack()
h = h[(h["n"][0] >= MIN_SNAPS / 2) & (h["n"][1] >= MIN_SNAPS / 2)]
rel = []
for m in ["ppp", "ppp_oe", "pr"]:
    r = stats.spearmanr(h[m][0], h[m][1])[0]
    rel.append(dict(outcome=m, n_players=len(h), split_half_r=round(r, 2), spearman_brown=round(spearman_brown(r), 2)))
save(pd.DataFrame(rel), "01_outcome_reliability.csv")

# ---- player table
agg = pb.groupby("nfl_id").agg(snaps=("ppp", "size"), ppp=("ppp", "mean"), ppp_oe=("ppp_oe", "mean"), press_rate=("pressure", "mean")).reset_index()
d = pl[pl.cpos == "OL"].merge(agg, on="nfl_id", how="left")
d["seasons"] = 2026 - d.draft_year
d["starts_py"] = d.starts.fillna(0) / d.seasons
print("positions:", d.pos.value_counts().to_dict(), "| median ppp by pos:", d.groupby("pos").ppp.median().round(3).to_dict())

preds = ["age", "weight", "arm", "hand", "wingspan", "ten_yd_split", "forty", "vertical", "broad_jump",
         "three_cone", "short_shuttle", "bench_reps", "ngs_athleticism_score", "pick"]


def run(outcome, sub, control_pick):
    rows = []
    for p in preds:
        if control_pick and p == "pick":
            continue
        cols = list(dict.fromkeys([p, outcome, "pick"]))
        s = sub[cols + ["pos"]].dropna().copy()
        s = s[s.groupby("pos")[outcome].transform("size") >= 8]
        for col in cols:
            s[col + "_w"] = s[col] - s.groupby("pos")[col].transform("mean")
        x, y, z = s[p + "_w"].values, s[outcome + "_w"].values, s["pick_w"].values
        Z = z if control_pick else None
        rho = partial_spearman(x, y, Z)
        ci = boot_ci(lambda i: partial_spearman(x[i], y[i], None if Z is None else Z[i]), len(s))
        n = len(s)
        t = rho * np.sqrt((n - 2 - control_pick) / max(1e-9, 1 - rho ** 2))
        pval = 2 * stats.t.sf(abs(t), n - 2 - control_pick)
        rows.append(dict(outcome=outcome, control="pick" if control_pick else "none", predictor=p, n=n,
                         rho=round(rho, 2), ci_lo=round(ci[0], 2), ci_hi=round(ci[1], 2), p=pval))
    out = pd.DataFrame(rows)
    out["q_bh"] = bh(out.p).round(3)
    out["p"] = out.p.round(4)
    return out


pres = d[d.snaps >= MIN_SNAPS]
res = pd.concat([run("ppp", pres, False), run("ppp_oe", pres, False),
                 run("starts_py", d, False), run("starts_py", d, True)])
save(res, "01_key_finding.csv")
