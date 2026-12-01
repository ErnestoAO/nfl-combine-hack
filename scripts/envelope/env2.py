exec(open('/private/tmp/claude-501/-Users-santiagofernandezdelcastillo-Downloads-NFL-DATA-BOWL/ace459c2-8773-4865-8a24-483610d2eef2/scratchpad/env.py').read().split("# per player")[0].replace("print(","(lambda *a,**k:None)("))
import pandas as pd
pc = con.sql("""select nfl_id, cpos,
 quantile_cont(-alon,0.99) filter (where s>=2) c_dec99,
 quantile_cont(abs(alat),0.99) filter (where s>=5) c_lat99,
 quantile_cont(-alon,0.99) filter (where drill_type like 'SKILL%' and s>=2) c_dec_skill99
 from ck group by all""").df()
pg = con.sql("""select nfl_id, (hash(game_id, play_id) % 2) half, count(distinct play_id) n,
 quantile_cont(s,0.995) g_vmax,
 quantile_cont(-alon,0.95) filter (where s>=3) g_dec,
 quantile_cont(abs(alat),0.95) filter (where s>=5) g_lat
 from gk group by all""").df()
w = pg.pivot(index='nfl_id', columns='half', values=['g_vmax','g_dec','g_lat','n'])
w=w[(w[('n',0)]>=25)&(w[('n',1)]>=25)]
for f in ['g_vmax','g_dec','g_lat']:
  r=w[[(f,0),(f,1)]].corr().iloc[0,1]; print(f, 'split-half r', round(r,2), 'SB', round(2*r/(1+r),2), 'n', len(w))
pa = con.sql("""select nfl_id, quantile_cont(-alon,0.95) filter (where s>=3) g_dec, quantile_cont(abs(alat),0.95) filter (where s>=5) g_lat from gk group by 1""").df()
m=pc.merge(pa,on='nfl_id').merge(pd.read_csv('/private/tmp/claude-501/-Users-santiagofernandezdelcastillo-Downloads-NFL-DATA-BOWL/ace459c2-8773-4865-8a24-483610d2eef2/scratchpad/env_firstlook.csv')[['nfl_id','nplays']],on='nfl_id'); m=m[m.nplays>=50]
for pos in ['WR','DB']:
  mm=m[m.cpos==pos]
  for a,b in [('c_dec99','g_dec'),('c_dec_skill99','g_dec'),('c_lat99','g_lat')]:
    x=mm[[a,b]].dropna(); print(pos,a,b,len(x),'r=%.2f'%x.corr().iloc[0,1],'medC=%.2f medG=%.2f'%(x[a].median(),x[b].median()))
