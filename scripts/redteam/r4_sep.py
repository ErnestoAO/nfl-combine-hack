# Quick probe for recommendation: WR speed capacity / utilisation vs separation, by route family
import numpy as np, pandas as pd, duckdb
from scipy.stats import spearmanr
import sys, os, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from paths import INTERIM, interim
S=INTERIM.as_posix()+'/'  # caches written by prep.py
R=interim('','redteam')+'/'  # redteam parquet outputs; rng=np.random.default_rng(3)
out=open(pathlib.Path(__file__).with_name('r4_out.txt'),'w')
def P(*a): print(*a); print(*a,file=out)
c=duckdb.connect()
pp=c.sql(f"""select game_id,play_id,nfl_id,route_ran,team_coverage_man_zone mz,try_cast(separation_at_pass_forward as double) sep,lined_up_position lu
 from '{S}pp.parquet' where route_ran is not null and route_ran<>'NA' and play_nullified_by_penalty is distinct from 'Y'
 and game_id in (select game_id from '{S}g.parquet' where season_type='REG')""").df()
pp=pp.dropna(subset=['sep'])
M=pd.read_parquet(R+'M.parquet'); M['forty']=pd.to_numeric(M.forty,errors='coerce'); M['wt']=pd.to_numeric(M.wt,errors='coerce')
W=M[M.cpos=='WR'].copy()
pp=pp[pp.nfl_id.isin(W.nfl_id)]
pp['cell']=pp.route_ran+'_'+pp.mz.fillna('U')
pp['res']=pp.sep-pp.groupby('cell').sep.transform('mean')
fam={'GO':'vert','POST':'vert','CORNER':'vert','WHEEL':'vert','HITCH':'break','OUT':'break','IN':'break','SLANT':'quick','CROSS':'cross','FLAT':'short','SCREEN':'short','ANGLE':'short'}
pp['fam']=pp.route_ran.map(fam)
# play max speed per route play
gk=pd.read_parquet(R+'gk.parquet',columns=['game_id','play_id','nfl_id','v','route'])
gk=gk[gk.route&gk.nfl_id.isin(W.nfl_id)]
vm=gk.groupby(['game_id','play_id','nfl_id']).v.max().rename('vroute').reset_index()
pp=pp.merge(vm,on=['game_id','play_id','nfl_id'],how='left')
agg=pp.groupby('nfl_id').agg(sep=('res','mean'),n=('res','size')).reset_index()
fa=pp.groupby(['nfl_id','fam']).res.agg(['mean','size']).unstack()
v_go=pp[pp.fam=='vert'].groupby('nfl_id').vroute.quantile(.9).rename('v_vert90')
X=W.merge(agg,on='nfl_id').set_index('nfl_id').join(v_go)
X['util']=X.G_vmax_p95/X.C_v40; X['util_vert']=X.v_vert90/X.C_v40
for f in ['vert','break','quick','cross','short']:
    m=fa[('mean',f)].where(fa[('size',f)]>=10); X['sep_'+f]=m
X=X[X.n>=20]
def pc(df,a,b,z):
    d=df[[a,b]+z].dropna().rank(); Xz=np.c_[np.ones(len(d)),d[z].values]
    ra=d[a]-Xz@np.linalg.lstsq(Xz,d[a],rcond=None)[0]; rb=d[b]-Xz@np.linalg.lstsq(Xz,d[b],rcond=None)[0]
    return np.corrcoef(ra,rb)[0,1],len(d)
def ci(df,a,b,z,B=1000):
    d=df[[a,b]+z].dropna(); n=len(d)
    return np.nanpercentile([pc(d.iloc[rng.integers(0,n,n)],a,b,z)[0] for _ in range(B)],[2.5,97.5])
# split-half separation reliability
pp['h']=pp.game_id%2; h=pp.groupby(['nfl_id','h']).res.mean().unstack().dropna(); h=h[h.index.isin(X.index)]
r=np.corrcoef(h[0],h[1])[0,1]; P(f"WR separation residual odd/even r={r:.2f} SB={2*r/(1+r):.2f} n={len(h)}")
P(f"n WR={len(X)}")
for b in ['sep','sep_vert','sep_break','sep_quick','sep_cross','sep_short']:
    for a,z in [('C_v40',[]),('C_v40',['wt']),('C_v40',['forty','wt']),('util',['wt']),('util_vert',['wt']),('C_pk5',['wt'])]:
        r,n=pc(X,a,b,z); lo,hi=ci(X,a,b,z,B=500)
        P(f"  {b:10s} ~ {a:9s} | {'+'.join(z) or '-':8s}: r={r:+.2f} [{lo:+.2f},{hi:+.2f}] n={n}")
P(f"util median {X.util.median():.2f} IQR {X.util.quantile(.25):.2f}-{X.util.quantile(.75):.2f}; util_vert median {X.util_vert.median():.2f}")
# utilisation reliability
pp2=pp[pp.fam=='vert'].copy(); h=pp2.groupby(['nfl_id','h']).vroute.quantile(.9).unstack().dropna(); h=h[h.index.isin(X.index)]
r=np.corrcoef(h[0],h[1])[0,1]; P(f"vertical-route p90 speed odd/even r={r:.2f} SB={2*r/(1+r):.2f} n={len(h)}")
out.close()
