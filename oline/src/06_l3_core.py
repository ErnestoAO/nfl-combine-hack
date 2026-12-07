"""L3 'La Bandada' core: does one rookie lineman lag his neighbour, does it open the seam, and does it spread?

Pairs: two cohort OL, same team and pass-block play, lateral gap at the snap < 2.5 yd (loose) and depth gap < 1.5 yd.
'strict' flag = lateral gap 0.8-2.5 yd (the rule used in 04).

Per pair-play (frames 0-30 = first 3 s):
  heading lag   Nagy et al. 2010 (pigeons): C(tau) = mean over t of u_a(t) . u_b(t + tau), u = unit velocity
                (frames where both speeds > 0.5 yd/s), tau in -1..+1 s; parabolic sub-frame peak.
                tau* > 0  ->  b copies a with delay tau* (b follows a).
  onset gap     first frame each player exceeds 1 yd/s; |onset_a - onset_b| in s
  seam widening distance between the two at 2.0 s minus at the snap (yd)

Tests
  T1 how often is there a clear leader (peak C >= 0.5, |tau*| >= 0.1 s), lag distribution
  T2 player 'follow score' = mean lag he takes vs his neighbours; split-half reliability (game parity)
  T3 play level: onset gap / seam widening / |lag| vs pressure on the pair (any of the two allowed pressure)
  T4 player level: follow score and onset delay vs pressure over expected, within position
  T5 traffic wave: chains of >= 3 adjacent cohort OL; onset delay vs order along the line from the first mover
  T6 Combine link: follow score / onset delay vs OL drill features, within position, weight-controlled
"""
import numpy as np
import pandas as pd
from scipy import stats
from common import CACHE, partial_spearman, boot_ci, bh, spearman_brown, save

FR = (0, 30)
MAXLAG = 10
pl = pd.read_parquet(CACHE("players.parquet"))
pb = pd.read_parquet(CACHE("pb.parquet")).merge(pl[["nfl_id", "pos"]], on="nfl_id")
pb["db_bin"] = pd.cut(pb.dropback_duration, [0, 2, 2.5, 3, 3.5, 99], labels=False).fillna(-1)
pb["rush_bin"] = pb.pass_rushers_encountered.clip(upper=2).fillna(-1)
pb["ppp_oe"] = pb.ppp - pb.groupby(["pos", "rush_bin", "db_bin", "down"]).ppp.transform("mean")
key = ["game_id", "play_id", "nfl_id"]

fr = pd.read_parquet(CACHE("frames.parquet"), columns=key + ["f", "x", "y", "vx", "vy", "v", "cpos"])
fr = fr[(fr.cpos == "OL") & fr.f.between(*FR)].merge(pb[key + ["team_abbr"]], on=key)

# ---------------------------------------------------------------- pairs at the snap
s0 = fr[fr.f == 0]
p = s0.merge(s0, on=["game_id", "play_id", "team_abbr"], suffixes=("_a", "_b"))
p = p[p.nfl_id_a != p.nfl_id_b]
p = p[(p.y_a < p.y_b)]                                    # a = lower y, b = higher y (one row per pair)
p["lat_gap"], p["dep_gap"] = p.y_b - p.y_a, (p.x_a - p.x_b).abs()
p = p[(p.lat_gap < 2.5) & (p.dep_gap < 1.5)]
p["strict"] = p.lat_gap >= 0.8
p = p[["game_id", "play_id", "nfl_id_a", "nfl_id_b", "lat_gap", "strict"]]

# arrays per player-play
n_f = FR[1] - FR[0] + 1
idx = fr.set_index(key).sort_values("f")
arr = {}
for k, g in fr.sort_values("f").groupby(key, sort=False):
    if len(g) != n_f:
        continue
    arr[k] = (g.vx.values, g.vy.values, g.v.values, g.x.values, g.y.values)


def heading_lag(va, vb):
    """Nagy-style lag. va, vb: (vx, vy, v). Returns (tau* in s, peak C)."""
    ok = (va[2] > 0.5) & (vb[2] > 0.5)
    ua = np.column_stack([va[0], va[1]]) / np.maximum(va[2], 1e-9)[:, None]
    ub = np.column_stack([vb[0], vb[1]]) / np.maximum(vb[2], 1e-9)[:, None]
    C = np.full(2 * MAXLAG + 1, np.nan)
    for i, tau in enumerate(range(-MAXLAG, MAXLAG + 1)):
        a_idx = np.arange(max(0, -tau), min(n_f, n_f - tau))
        b_idx = a_idx + tau
        m = ok[a_idx] & ok[b_idx]
        if m.sum() >= 8:
            C[i] = np.mean(np.sum(ua[a_idx[m]] * ub[b_idx[m]], axis=1))
    if np.all(np.isnan(C)):
        return np.nan, np.nan
    j = int(np.nanargmax(C))
    tau = j - MAXLAG
    if 0 < j < len(C) - 1 and not np.isnan(C[j - 1]) and not np.isnan(C[j + 1]):
        den = C[j - 1] - 2 * C[j] + C[j + 1]
        if den < 0:
            tau += 0.5 * (C[j - 1] - C[j + 1]) / den
    return tau * 0.1, C[j]


def lat_lag(va, vb):
    """Lag on demeaned lateral velocity (vy). Valid only if the peak is interior and r >= 0.5.
    tau* > 0 -> b copies a with delay. Heading lag (Nagy) is degenerate for OL: headings barely change."""
    a, b = va[1] - va[1].mean(), vb[1] - vb[1].mean()
    if a.std() < 0.2 or b.std() < 0.2:
        return np.nan, np.nan
    r = np.full(2 * MAXLAG + 1, np.nan)
    for i, tau in enumerate(range(-MAXLAG, MAXLAG + 1)):
        ia = np.arange(max(0, -tau), min(n_f, n_f - tau))
        if len(ia) >= 15:
            r[i] = np.corrcoef(a[ia], b[ia + tau])[0, 1]
    j = int(np.nanargmax(r))
    if j in (0, len(r) - 1) or r[j] < 0.5:
        return np.nan, r[j]
    tau = j - MAXLAG
    den = r[j - 1] - 2 * r[j] + r[j + 1]
    if den < 0:
        tau += 0.5 * (r[j - 1] - r[j + 1]) / den
    return tau * 0.1, r[j]


def onset(v):
    i = np.flatnonzero(v > 1.0)
    return i[0] * 0.1 if len(i) else np.nan


rows = []
for r in p.itertuples(index=False):
    A, B = arr.get((r.game_id, r.play_id, r.nfl_id_a)), arr.get((r.game_id, r.play_id, r.nfl_id_b))
    if A is None or B is None:
        continue
    htau, hpk = heading_lag(A, B)
    tau, cpk = lat_lag(A, B)
    d0 = np.hypot(A[3][0] - B[3][0], A[4][0] - B[4][0])
    d20 = np.hypot(A[3][20] - B[3][20], A[4][20] - B[4][20])
    rows.append(dict(game_id=r.game_id, play_id=r.play_id, a=r.nfl_id_a, b=r.nfl_id_b, strict=r.strict,
                     tau=tau, cpk=cpk, htau=htau, hedge=abs(htau) >= 0.95 if htau == htau else np.nan, on_a=onset(A[2]), on_b=onset(B[2]), seam=d20 - d0))
pp = pd.DataFrame(rows)
pr = pb.set_index(key)
for s in ["a", "b"]:
    kk = list(zip(pp.game_id, pp.play_id, pp[s]))
    pp[f"pres_{s}"] = pr.pressure.reindex(kk).values
    pp[f"oe_{s}"] = pr.ppp_oe.reindex(kk).values
pp["pres_pair"] = pp[["pres_a", "pres_b"]].max(axis=1)
pp["oe_pair"] = pp[["oe_a", "oe_b"]].mean(axis=1)
pp["onset_gap"] = (pp.on_a - pp.on_b).abs()
pp["clear"] = pp.tau.abs() >= 0.1
pp["pair"] = [f"{min(x, y)}_{max(x, y)}" for x, y in zip(pp.a, pp.b)]
pp.to_parquet(CACHE("l3_pairplays.parquet"))

# ---------------------------------------------------------------- T1
n_pairs = pp.groupby("pair").size()
save(pd.DataFrame([dict(rule=rule, pair_plays=len(d), pairs=d.pair.nunique(),
                        pairs_ge30=(d.groupby("pair").size() >= 30).sum(),
                        heading_lag_at_window_edge=round(d.hedge.mean(), 2),
                        lat_lag_valid_share=round(d.tau.notna().mean(), 2), median_peak_r=round(d.cpk.median(), 2),
                        share_clear_leader=round(d.clear.mean(), 2), median_abs_lag_s=round(d.tau.abs().median(), 2),
                        p90_abs_lag_s=round(d.tau.abs().quantile(.9), 2), median_onset_gap_s=round(d.onset_gap.median(), 2),
                        median_seam_widening_yd=round(d.seam.median(), 2), pressure_rate=round(d.pres_pair.mean(), 3))
                   for rule, d in [("lateral gap 0.8-2.5 yd (all pairs qualify)", pp)]]), "06_T1_descriptives.csv")

# ---------------------------------------------------------------- per-player follow score (long format)
L = pd.concat([pp.assign(pid=pp.b, lag=pp.tau, my_on=pp.on_b, nb_on=pp.on_a, my_oe=pp.oe_b),
               pp.assign(pid=pp.a, lag=-pp.tau, my_on=pp.on_a, nb_on=pp.on_b, my_oe=pp.oe_a)])
L["on_delay"] = L.my_on - L.nb_on                       # > 0: he starts after his neighbour
L["half"] = L.game_id % 2
rel = []
for m in ["lag", "on_delay"]:
    h = L.dropna(subset=[m]).groupby(["pid", "half"])[m].agg(["mean", "size"]).unstack()
    h = h[(h["size"][0] >= 15) & (h["size"][1] >= 15)]
    r = stats.spearmanr(h["mean"][0], h["mean"][1])[0] if len(h) > 5 else np.nan
    rel.append(dict(metric=m, n_players=len(h), split_half=round(r, 2), sb=round(spearman_brown(r), 2)))
save(pd.DataFrame(rel), "06_T2_player_reliability.csv")


# ---------------------------------------------------------------- T3 play level
def rho_ci(x, y, B=1000):
    m = ~(np.isnan(x) | np.isnan(y))
    x, y = x[m], y[m]
    r, p_ = stats.spearmanr(x, y)
    return len(x), round(r, 3), round(p_, 4)


t3 = []
for xcol in ["onset_gap", "seam", "tau"]:
    for ycol in ["pres_pair", "oe_pair"]:
        x = pp[xcol].abs().values if xcol == "tau" else pp[xcol].values
        n, r, p_ = rho_ci(x.astype(float), pp[ycol].values.astype(float))
        t3.append(dict(x="|lag|" if xcol == "tau" else xcol, y=ycol, n=n, rho=r, p=p_))
# pressure rate by onset-gap bucket (easy to read)
pp["gap_bin"] = pd.cut(pp.onset_gap, [-0.01, 0.1, 0.2, 0.3, 0.5, 9], labels=["0-0.1", "0.1-0.2", "0.2-0.3", "0.3-0.5", ">0.5"])
t3b = pp.groupby("gap_bin", observed=True).agg(pair_plays=("pres_pair", "size"), pressure_rate=("pres_pair", "mean"),
                                               mean_seam_yd=("seam", "mean")).round(3).reset_index()
save(pd.DataFrame(t3), "06_T3_play_level.csv")
save(t3b, "06_T3_pressure_by_onset_gap.csv")

# within-pair check: is the seam/onset link a team or pair artefact? demean within pair
for c in ["onset_gap", "seam", "pres_pair"]:
    pp[c + "_wp"] = pp[c] - pp.groupby("pair")[c].transform("mean")
n, r1, p1 = rho_ci(pp.onset_gap_wp.values, pp.pres_pair_wp.values.astype(float))
n2, r2, p2 = rho_ci(pp.seam_wp.values, pp.pres_pair_wp.values.astype(float))
save(pd.DataFrame([dict(check="within pair", x="onset_gap", n=n, rho=r1, p=p1),
                   dict(check="within pair", x="seam", n=n2, rho=r2, p=p2)]), "06_T3_within_pair.csv")

# ---------------------------------------------------------------- T4 player level vs pressure OE
P = L.groupby("pid").agg(n=("lag", "size"), lag=("lag", "mean"), on_delay=("on_delay", "mean")).reset_index()
oe = pb.groupby("nfl_id").agg(ppp_oe=("ppp_oe", "mean"), snaps=("ppp_oe", "size")).reset_index()
P = P.rename(columns={"pid": "nfl_id"}).merge(oe, on="nfl_id").merge(pl, on="nfl_id")
P = P[(P.n >= 30) & (P.snaps >= 100)]


def wtest(df, x, y, z=(), label=""):
    s = df[["pos", x, y, *z]].dropna().copy()
    for c in [x, y, *z]:
        s[c] = s[c] - s.groupby("pos")[c].transform("mean")
    Z = s[list(z)].values if z else None
    xv, yv = s[x].values, s[y].values
    rho = partial_spearman(xv, yv, Z)
    ci = boot_ci(lambda i: partial_spearman(xv[i], yv[i], None if Z is None else Z[i]), len(s))
    t = rho * np.sqrt((len(s) - 2 - len(z)) / max(1e-9, 1 - rho ** 2))
    return dict(test=label, x=x, y=y, control=",".join(z) or "none", n=len(s), rho=round(rho, 2),
                ci_lo=round(ci[0], 2), ci_hi=round(ci[1], 2), p=round(2 * stats.t.sf(abs(t), max(1, len(s) - 2 - len(z))), 4))


t4 = [wtest(P, m, "ppp_oe", label="T4") for m in ["lag", "on_delay"]]
t4 += [wtest(P, m, "ppp_oe", z=("pick",), label="T4 | pick") for m in ["lag", "on_delay"]]
save(pd.DataFrame(t4), "06_T4_player_vs_pressure.csv")

# ---------------------------------------------------------------- T5 traffic wave in chains of >= 3
ch = s0.sort_values("y").copy()
ch["gap_prev"] = ch.groupby(["game_id", "play_id", "team_abbr"]).y.diff()
ch["dep_prev"] = ch.groupby(["game_id", "play_id", "team_abbr"]).x.diff().abs()
ch["new"] = ~((ch.gap_prev < 2.5) & (ch.dep_prev < 1.5))
ch["chain"] = ch.groupby(["game_id", "play_id", "team_abbr"]).new.cumsum()
ch["clen"] = ch.groupby(["game_id", "play_id", "team_abbr", "chain"]).nfl_id.transform("size")
ch = ch[ch.clen >= 3].copy()
ch["on"] = [onset(arr[k][2]) if k in arr else np.nan for k in zip(ch.game_id, ch.play_id, ch.nfl_id)]
ch["slot"] = ch.groupby(["game_id", "play_id", "team_abbr", "chain"]).cumcount()
w = []
for _, g in ch.dropna(subset=["on"]).groupby(["game_id", "play_id", "team_abbr", "chain"]):
    if len(g) < 3:
        continue
    first = g.slot.values[g.on.values.argmin()]
    dist = np.abs(g.slot.values - first)
    w.append(dict(n=len(g), spread=g.on.max() - g.on.min(), rho_dist_onset=stats.spearmanr(dist, g.on.values)[0]
                  if np.ptp(g.on.values) > 0 else np.nan))
W = pd.DataFrame(w)
rng = np.random.default_rng(0)
null = []
for _, g in ch.dropna(subset=["on"]).groupby(["game_id", "play_id", "team_abbr", "chain"]):
    if len(g) < 3 or np.ptp(g.on.values) == 0:
        continue
    vals = []
    for _ in range(50):
        on = rng.permutation(g.on.values)
        first = g.slot.values[on.argmin()]
        vals.append(stats.spearmanr(np.abs(g.slot.values - first), on)[0])
    null.append(np.nanmean(vals))
null_mean = float(np.nanmean(null))
save(pd.DataFrame([dict(chains=len(W), chain_size_median=W.n.median() if len(W) else np.nan,
                        median_onset_spread_s=round(W.spread.median(), 2) if len(W) else np.nan,
                        mean_rho_distance_vs_onset=round(W.rho_dist_onset.mean(), 2) if len(W) else np.nan,
                        share_positive=round((W.rho_dist_onset > 0).mean(), 2) if len(W) else np.nan,
                        null_mean_rho_shuffled=round(null_mean, 2),
                        excess_over_null=round(W.rho_dist_onset.mean() - null_mean, 2))]),
     "06_T5_traffic_wave.csv")

# ---------------------------------------------------------------- T6 Combine link
dr = pd.read_parquet(CACHE("drills.parquet"))
dr = dr[dr.drill.isin(["PASS_PRO-MIRROR_DRILL", "FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE", "PASS_RUSH_DROP"])]
best = dr.groupby(["nfl_id", "drill"])[["peak_acc", "t_to_peak", "disp_1s"]].agg(
    {"peak_acc": "max", "t_to_peak": "min", "disp_1s": "max"}).reset_index()
P2 = L.groupby("pid").agg(n=("lag", "size"), lag=("lag", "mean"), on_delay=("on_delay", "mean")).reset_index() \
      .rename(columns={"pid": "nfl_id"}).merge(pl, on="nfl_id")
P2 = P2[P2.n >= 30]
t6 = []
for drill, d in best.groupby("drill"):
    m = P2.merge(d, on="nfl_id")
    for f in ["peak_acc", "t_to_peak", "disp_1s"]:
        for y in ["lag", "on_delay"]:
            t6.append(wtest(m, f, y, z=("weight",), label=drill))
        for y in ["on_delay"]:
            t6.append({**wtest(m[m.pos != "C"], f, y, z=("weight",), label=drill), "test": drill + " | no C"})
            t6.append({**wtest(m, f, y, z=("weight", "pick"), label=drill), "test": drill + " | +pick"})
t6 = pd.DataFrame(t6)
t6["q_bh"] = bh(t6.p).round(3)
save(t6.sort_values("p"), "06_T6_combine_link.csv")

# ---------------------------------------------------------------- T7 follow-up: absolute get-off (all pass-block plays, no neighbour needed)
# onset from the snap for every OL pass-block play; context-adjusted; n ~ all OL instead of only those with a rookie neighbour
on = pd.DataFrame([(k[0], k[1], k[2], onset(v[2])) for k, v in arr.items()], columns=key + ["on_snap"])
on = on.merge(pb[key + ["pos", "lined_up_position", "db_bin", "rush_bin", "down", "ppp_oe", "team_abbr"]], on=key).dropna(subset=["on_snap"])
on["on_oe"] = on.on_snap - on.groupby(["pos", "db_bin", "rush_bin", "down"]).on_snap.transform("mean")
on["half"] = on.game_id % 2
h = on.groupby(["nfl_id", "half"]).on_oe.agg(["mean", "size"]).unstack()
h = h[(h["size"][0] >= 50) & (h["size"][1] >= 50)]
r7 = stats.spearmanr(h["mean"][0], h["mean"][1])[0]
G = on.groupby("nfl_id").agg(n=("on_oe", "size"), on_oe=("on_oe", "mean"), ppp_oe=("ppp_oe", "mean"),
                             team=("team_abbr", lambda s: s.mode().iat[0])).reset_index()
G = G[G.n >= 100].merge(pl, on="nfl_id")
slide = best[best.drill == "FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE"][["nfl_id", "disp_1s", "peak_acc"]]
GS = G.merge(slide, on="nfl_id")
t7 = [dict(test="reliability on_oe", n=len(h), rho=round(r7, 2), ci_lo=np.nan, ci_hi=np.nan, p=np.nan),
      wtest(G, "on_oe", "ppp_oe", label="get-off vs pressure"),
      wtest(G, "on_oe", "ppp_oe", z=("pick",), label="get-off vs pressure | pick"),
      wtest(GS, "disp_1s", "on_oe", z=("weight",), label="slide disp_1s -> get-off"),
      wtest(GS, "disp_1s", "on_oe", z=("weight", "pick"), label="slide disp_1s -> get-off | pick"),
      wtest(GS[GS.pos != "C"], "disp_1s", "on_oe", z=("weight",), label="slide disp_1s -> get-off, no C"),
      wtest(GS, "peak_acc", "on_oe", z=("weight",), label="slide peak_acc -> get-off"),
      wtest(GS, "disp_1s", "ppp_oe", z=("weight",), label="slide disp_1s -> pressure")]
save(pd.DataFrame(t7), "06_T7_getoff_all_plays.csv")
