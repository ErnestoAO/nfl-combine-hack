import duckdb
D="/Users/santiagofernandezdelcastillo/Downloads/NFL DATA BOWL/nfl-big-data-bowl-2027/"
c=duckdb.connect()

import pandas as pd
c.sql(f"""copy (select game_id,play_id,nfl_id,time,x,y,s,a,dir,event from (
 select * from read_csv('{D}game_tracking_2023.csv') union all select * from read_csv('{D}game_tracking_2024.csv') union all select * from read_csv('{D}game_tracking_2025.csv'))
 where game_id in (select game_id from read_csv('{D}games.csv') where season_type='REG')) to 'gt.parquet'""")
c.sql(f"copy (select * from read_csv('{D}player_play.csv',sample_size=-1)) to 'pp.parquet'")
c.sql(f"copy (select * from read_csv('{D}players.csv')) to 'pl.parquet'")
c.sql(f"copy (select * from read_csv('{D}combine_results.csv')) to 'cr.parquet'")
c.sql(f"copy (select * from read_csv('{D}games.csv')) to 'g.parquet'")
