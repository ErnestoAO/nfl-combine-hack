"""Step 0: build the O-line caches (run once, ~minutes; reads the large tracking CSVs).

Writes to data/interim/oline/:
  players.parquet   cohort OL + DL: position, measurables, draft pick, age, career starts
  pb.parquet        OL pass-block snaps (REG) with NGS pressure fields and play context
  rush.parquet      DL pass-rush snaps (REG) with get-off and time to pressure
  frames.parquet    game tracking of cohort OL + DL on pass plays, snap-0.5 s to snap+4 s,
                    offense always moving toward +x, recomputed kinematics, f = frames since snap
  drills.parquet    Combine OL/DL drill features per player, drill and attempt (recomputed kinematics)
"""
import time
import duckdb
import numpy as np
import pandas as pd
from common import csv, CACHE, sg_kinematics, SEASONS

t0 = time.time()
c = duckdb.connect()
c.sql(f"create table games as select * from {csv('games.csv')} where season_type = 'REG'")

# ---------------------------------------------------------------- players
pl = c.sql(f"""
select r.nfl_id, r.combine_position cpos, p.nfl_position pos, r.draft_year,
       coalesce(p.draft_overall_pick, 260) pick, p.draft_overall_pick is null undrafted,
       date_diff('day', p.birth_date::date, make_date(r.draft_year, 3, 1)) / 365.25 age,
       r.combine_height height, r.combine_weight weight, r.arm_length arm, r.hand_size hand, r.wing_span wingspan,
       r.ten_yd_split, r.forty, r.vertical, r.broad_jump, r.three_cone, r.short_shuttle, r.bench_reps,
       r.ngs_athleticism_score, r.ngs_final_score,
       s.career_games_started starts, s.career_offensive_snaps off_snaps, s.career_defensive_snaps def_snaps
from {csv('combine_results.csv')} r
join {csv('players.csv')} p using (nfl_id)
left join {csv('player_career_successes.csv')} s using (nfl_id)
where r.combine_position in ('OL', 'DL')""").df()
pl.to_parquet(CACHE("players.parquet"))
print("players", pl.cpos.value_counts().to_dict())

# ---------------------------------------------------------------- play-level rows
c.sql(f"create table pp as select * from {csv('player_play.csv')} where game_id in (select game_id from games)")
c.register("pl", pl)
pb = c.sql("""
select pp.game_id, pp.play_id, pp.nfl_id, pp.team_abbr, pp.lined_up_position, pp.play_direction,
       pp.down, pp.yards_to_go, pp.offense_formation, pp.pass_result, pp.dropback_duration,
       pp.pass_rushers_encountered, pp.pressure_allowed::int pressure, pp.sack_allowed::int sack,
       pp.peak_pressure_probability_allowed ppp, pp.time_to_pressure_allowed ttp, g.season, g.week
from pp join pl using (nfl_id) join games g using (game_id)
where pl.cpos = 'OL' and pp.pressure_allowed is not null""").df()
pb.to_parquet(CACHE("pb.parquet"))
print("OL pass-block snaps", len(pb), "players", pb.nfl_id.nunique())

rush = c.sql("""
select pp.game_id, pp.play_id, pp.nfl_id, pp.team_abbr, pp.lined_up_position, pp.player_get_off get_off,
       pp.time_to_pressure ttp, pp.quick_pressure::int quick_pressure, pp.unblocked_pressure::int unblocked,
       pp.sack::int sack, g.season, g.week
from pp join pl using (nfl_id) join games g using (game_id)
where pl.cpos = 'DL' and pp.player_get_off is not null""").df()
rush.to_parquet(CACHE("rush.parquet"))
print("DL pass-rush snaps", len(rush), "players", rush.nfl_id.nunique())

# ---------------------------------------------------------------- tracking windows on pass plays
plays = pd.concat([pb[["game_id", "play_id", "play_direction"]],
                   c.sql("select distinct game_id, play_id, play_direction from pp where game_id in (select game_id from rush)").df()
                   .merge(rush[["game_id", "play_id"]].drop_duplicates())]).drop_duplicates(["game_id", "play_id"])
c.register("plays", plays)
union = " union all ".join(
    f"select game_id, play_id, nfl_id, time::timestamp t, x, y, o, event from {csv(f'game_tracking_{y}.csv')}" for y in SEASONS)
c.sql(f"""create table tr as select tr.* from ({union}) tr
          join plays using (game_id, play_id) where nfl_id in (select nfl_id from pl)""")
fr = c.sql("""
with snap as (select game_id, play_id, min(t) ts from tr where event = 'ball_snap' group by 1, 2)
select tr.game_id, tr.play_id, tr.nfl_id,
       cast(round(epoch(tr.t) * 10 - epoch(snap.ts) * 10) as int) f,
       case when p.play_direction = 'left' then 120 - tr.x else tr.x end x,
       case when p.play_direction = 'left' then 53.3 - tr.y else tr.y end y,
       tr.o, tr.event
from tr join snap using (game_id, play_id) join plays p using (game_id, play_id)
where tr.t between snap.ts - interval 500 millisecond and snap.ts + interval 4000 millisecond""").df()
fr["time"] = fr.f * 0.1
fr = sg_kinematics(fr, ["game_id", "play_id", "nfl_id"])
# position relative to the player's own spot at the snap
s0 = fr[fr.f == 0].set_index(["game_id", "play_id", "nfl_id"])[["x", "y"]].rename(columns={"x": "x0", "y": "y0"})
fr = fr.join(s0, on=["game_id", "play_id", "nfl_id"])
fr["dx"], fr["dy"] = fr.x - fr.x0, fr.y - fr.y0
fr = fr.merge(pl[["nfl_id", "cpos"]], on="nfl_id")
fr.drop(columns=["time"]).to_parquet(CACHE("frames.parquet"))
print("frames", len(fr), "plays", fr[["game_id", "play_id"]].drop_duplicates().shape[0])

# ---------------------------------------------------------------- Combine drill features
ct = c.sql(f"""select t.nfl_id, t.drill_name, t.event_id || '-' || t.attempt k, t.time::timestamp ts, t.x, t.y
               from {csv('combine_tracking.csv')} t join pl using (nfl_id) where t.entity_type = 'PLAYER'""").df()
ct["drill"] = ct.drill_name.str.replace("PASS_PRO_MIRROR_DRILL", "PASS_PRO-MIRROR_DRILL")
ct["time"] = (ct.ts - ct.groupby("k").ts.transform("min")).dt.total_seconds()
ct = sg_kinematics(ct, ["k"])
ct["a_lon"] = (ct.vx * ct.ax + ct.vy * ct.ay) / ct.v.where(ct.v > 0.5)
rows = []
for (pid, drill, k), g in ct.groupby(["nfl_id", "drill", "k"], sort=False):
    g = g.dropna(subset=["v"])
    if len(g) < 10:
        continue
    moving = np.flatnonzero(g.v.values > 0.5)
    if not len(moving):
        continue
    i0 = moving[0]
    x0, y0, t0_ = g.x.values[i0], g.y.values[i0], g.time.values[i0]
    w1 = g[(g.time >= t0_) & (g.time <= t0_ + 1.0)]
    rows.append(dict(
        nfl_id=pid, drill=drill, k=k,
        peak_v=g.v.max(), peak_acc=g.a_lon.max(), peak_dec=-g.a_lon.min(),
        disp_1s=np.hypot(w1.x.values[-1] - x0, w1.y.values[-1] - y0),     # distance covered in 1 s after first movement
        path_1s=np.hypot(np.diff(w1.x.values), np.diff(w1.y.values)).sum(),
        t_to_peak=g.time.values[g.v.values.argmax()] - t0_,
        dur=g.time.values[-1] - t0_))
dr = pd.DataFrame(rows)
dr.to_parquet(CACHE("drills.parquet"))
print("drill attempts", len(dr), "players", dr.nfl_id.nunique(), f"| done in {time.time() - t0:.0f}s")
