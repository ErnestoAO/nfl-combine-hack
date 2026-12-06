import sys, os, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from paths import INTERIM
os.chdir(INTERIM)  # caches written by prep.py live here
import numpy as np, pandas as pd, duckdb
from scipy.stats import spearmanr, rankdata
rng=np.random.default_rng(1)
c=duckdb.connect()
cr=pd.read_parquet('cr.parquet'); cr=cr.apply(lambda c: pd.to_numeric(c,errors='coerce') if c.name!='combine_position' else c)
wr=cr[cr.combine_position=='WR']
pp=c.sql("""select nfl_id,route_ran,team_coverage_man_zone mz,separation_at_pass_forward sep,cushion from 'pp.parquet' p join 'g.parquet' g using(game_id)
 where g.season_type='REG' and route_ran is not null and separation_at_pass_forward is not null and play_nullified_by_penalty is distinct from 'Y'""").df()
pp['sep']=pd.to_numeric(pp.sep,errors='coerce'); pp=pp[pp.nfl_id.isin(wr.nfl_id)&pp.sep.notna()].copy()
D=pd.get_dummies(pp[['route_ran','mz']].fillna('NA'),drop_first=True).values.astype(float)
X=np.column_stack([np.ones(len(pp)),D]); b=np.linalg.lstsq(X,pp.sep.values,rcond=None)[0]; pp['res']=pp.sep-X@b
S=pp.groupby('nfl_id').agg(sep=('sep','mean'),res=('res','mean'),nplay=('res','size')); S=S[S.nplay>=20]
print('WR with >=20 sep plays',len(S))
cb=pd.read_parquet('breaks_combine.parquet'); nb=pd.read_parquet('breaks_nfl.parquet')
TR=['decel','ret','exr','gain','tr']
C=cb.groupby('nfl_id')[TR].mean(); C['nb']=cb.groupby('nfl_id').size(); C=C[C.nb>=2]
N=nb.groupby('nfl_id')[TR].mean(); N['nb']=nb.groupby('nfl_id').size(); N=N[N.nb>=5]
base=wr.set_index('nfl_id')[['forty','combine_weight','combine_height','ten_yd_split','vertical']]
def pcorr(x,y,Z):
    rx,ry=rankdata(x),rankdata(y); Zr=np.column_stack([np.ones(len(x))]+[rankdata(z) for z in Z.T])
    ex=rx-Zr@np.linalg.lstsq(Zr,rx,rcond=None)[0]; ey=ry-Zr@np.linalg.lstsq(Zr,ry,rcond=None)[0]
    return np.corrcoef(ex,ey)[0,1]
def bootp(x,y,Z,B=1500):
    n=len(x); r=[]
    for _ in range(B):
        i=rng.integers(0,n,n); r.append(pcorr(x[i],y[i],Z[i]))
    return np.nanpercentile(r,[2.5,97.5])
rows=[]
def run(label,T):
    J=S.join(base,how='inner').join(T,how='inner',lsuffix='',rsuffix='_t').dropna(subset=['forty','combine_weight'])
    for t in TR:
        x=J[t].values; y=J.res.values; Z=J[['forty','combine_weight']].values
        r0=spearmanr(x,y)[0]; r1=pcorr(x,y,Z); lo,hi=bootp(x,y,Z)
        rows.append((label,t,len(J),r0,r1,lo,hi))
    for t in ['forty','combine_weight','ten_yd_split','vertical']:
        m=J[t].notna(); rows.append((label,'['+t+']',int(m.sum()),spearmanr(J[t][m],J.res[m])[0],np.nan,np.nan,np.nan))
run('Combine trait',C); run('NFL trait',N)
# baseline all players
J=S.join(base,how='inner')
for t in ['forty','combine_weight','ten_yd_split','vertical','combine_height']:
    m=J[t].notna(); rows.append(('baseline all WR>=20','['+t+']',int(m.sum()),spearmanr(J[t][m],J.res[m])[0],np.nan,np.nan,np.nan))
R=pd.DataFrame(rows,columns=['set','var','n','spearman_vs_sepresid','partial_ctrl_forty_wt','lo','hi']); print(R.round(3).to_string()); R.to_csv('p2.csv')
print('sep resid sd across players',S.res.std(),'; expected noise sd',(pp.groupby('nfl_id').res.std()/np.sqrt(pp.groupby('nfl_id').size())).median())
# reliability of sep resid by odd/even
pp['k']=pp.groupby('nfl_id').cumcount()%2; g=pp.groupby(['nfl_id','k']).res.agg(['mean','size']).unstack(); g=g[(g['size']>=10).all(axis=1)]
r=np.corrcoef(rankdata(g['mean'][0]),rankdata(g['mean'][1]))[0,1]; print('sep resid odd/even r',r,'SB',2*r/(1+r),'n',len(g))
