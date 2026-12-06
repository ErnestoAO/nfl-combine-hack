import duckdb, numpy as np
import sys, os, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from paths import raw, interim
con=duckdb.connect()
con.sql(f"create table cr as select * from '{raw('combine_results.csv')}'")
# combine derived kinematics
con.sql(f"""create table ck as
with t as (select nfl_id, combine_position cpos, drill_type, drill_name, event_id, attempt, time, s, dir from read_csv_auto('{raw('combine_tracking.csv')}', types={{'event_id':'VARCHAR'}}) join cr using(nfl_id) where entity_type='PLAYER'),
d as (select *, (lead(s) over w - lag(s) over w)/0.2 as alon,
  ((( (lead(dir) over w - lag(dir) over w) + 540) % 360) - 180)*pi()/180/0.2 as yaw
  from t window w as (partition by event_id, nfl_id, attempt order by time))
select *, s*yaw as alat from d where alon is not null""")
print(con.sql("select drill_type, count(*), quantile_cont(abs(alat),0.99) alat99, quantile_cont(alon,0.99) acc99, quantile_cont(-alon,0.99) dec99, max(s) from ck group by 1 order by 1").df())
con.sql(f"""create table gk as
with g as (select game_id from '{raw('games.csv')}' where season_type='REG'),
p as (select nfl_id, combine_position cpos from cr where combine_position in ('WR','DB')),
t as (select x.game_id, play_id, nfl_id, cpos, time, s, dir, event from read_csv_auto(['{raw('game_tracking_2024.csv')}','{raw('game_tracking_2025.csv')}'], nullstr='NA', union_by_name=true) x join p using(nfl_id) where x.game_id in (select game_id from g)),
sn as (select game_id, play_id, nfl_id, min(time) ts from t where event='ball_snap' group by all),
d as (select t.*, (lead(s) over w - lag(s) over w)/0.2 as alon,
  ((( (lead(dir) over w - lag(dir) over w) + 540) % 360) - 180)*pi()/180/0.2 as yaw
  from t window w as (partition by game_id, play_id, nfl_id order by time))
select d.*, s*yaw alat from d join sn using(game_id, play_id, nfl_id) where d.time>=sn.ts and d.time <= sn.ts + interval 4 second and alon is not null""")
print(con.sql("select cpos, count(*), count(distinct nfl_id), quantile_cont(abs(alat),0.99), quantile_cont(alon,0.99), quantile_cont(-alon,0.99), quantile_cont(s,0.99) from gk group by 1").df())
# per player envelope features, speed band s>=6 lateral
pc = con.sql("""select nfl_id, cpos,
 max(case when drill_type='FORTY_YARD_DASH' then s end) c_vmax,
 quantile_cont(abs(alat),0.95) filter (where s between 3 and 6) c_lat_mid,
 quantile_cont(abs(alat),0.95) filter (where s>=6) c_lat_hi,
 quantile_cont(-alon,0.95) filter (where s>=3) c_dec,
 quantile_cont(alon,0.95) filter (where drill_type='FORTY_YARD_DASH') c_acc,
 count(*) filter (where s>=6 and abs(alat)>=4) c_n_hilat
 from ck group by all""").df()
pg = con.sql("""select nfl_id, count(distinct game_id||'-'||play_id) nplays,
 quantile_cont(s,0.995) g_vmax,
 quantile_cont(abs(alat),0.95) filter (where s between 3 and 6) g_lat_mid,
 quantile_cont(abs(alat),0.95) filter (where s>=6) g_lat_hi,
 quantile_cont(-alon,0.95) filter (where s>=3) g_dec,
 quantile_cont(alon,0.95) filter (where s<4) g_acc,
 avg(case when s>=6 and abs(alat)>=4 then 1.0 else 0 end) g_share_hilat
 from gk group by all""").df()
m = pc.merge(pg, on='nfl_id'); m=m[m.nplays>=50]
for pos in ['WR','DB']:
  mm=m[m.cpos==pos]; print(pos, len(mm))
  for a,b in [('c_vmax','g_vmax'),('c_lat_mid','g_lat_mid'),('c_lat_hi','g_lat_hi'),('c_dec','g_dec'),('c_acc','g_acc')]:
    x=mm[[a,b]].dropna(); print(f"  {a}->{b}: n={len(x)} r={x.corr().iloc[0,1]:.2f}  medC={x[a].median():.2f} medG={x[b].median():.2f} share G>C={np.mean(x[b]>x[a]):.2f}")
  print("  combine frames with s>=6&|alat|>=4 median per player:", mm.c_n_hilat.median(), " game share:", mm.g_share_hilat.median())
m.to_csv(interim('env_firstlook.csv'), index=False)
