# Step 1: convert the Kaggle CSVs into Parquet caches in data/interim/ (run once).
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from paths import raw, interim
import duckdb

c = duckdb.connect()
g = raw('games.csv')
gt_files = [raw(f'game_tracking_{y}.csv') for y in (2023, 2024, 2025)]

# game tracking, regular season only (dis included for redteam/r0_sensor.py)
union = " union all ".join(f"select * from read_csv('{f}')" for f in gt_files)
c.sql(f"""copy (select game_id,play_id,nfl_id,time,x,y,s,a,dis,dir,event from ({union})
 where game_id in (select game_id from read_csv('{g}') where season_type='REG')) to '{interim('gt.parquet')}'""")
# combine tracking, all columns (PLAYER and BALL rows; scripts filter entity_type)
c.sql(f"copy (select * from read_csv('{raw('combine_tracking.csv')}', types={{'event_id':'VARCHAR'}})) to '{interim('ct.parquet')}'")
c.sql(f"copy (select * from read_csv('{raw('player_play.csv')}',sample_size=-1)) to '{interim('pp.parquet')}'")
c.sql(f"copy (select * from read_csv('{raw('players.csv')}')) to '{interim('pl.parquet')}'")
c.sql(f"copy (select * from read_csv('{raw('combine_results.csv')}')) to '{interim('cr.parquet')}'")
c.sql(f"copy (select * from read_csv('{g}')) to '{interim('g.parquet')}'")
print('wrote caches to', interim(''))
