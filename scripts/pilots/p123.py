import sys, os, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from paths import INTERIM
os.chdir(INTERIM)  # caches written by prep.py live here
import numpy as np, pandas as pd, duckdb
from scipy.stats import spearmanr
rng=np.random.default_rng(0)
c=duckdb.connect()
cr=pd.read_parquet('cr.parquet'); pl=pd.read_parquet('pl.parquet')[['nfl_id','nfl_position']]
cr=cr.apply(lambda c: pd.to_numeric(c,errors='coerce') if c.name not in ('combine_position',) else c)
wr=cr[cr.combine_position=='WR'].merge(pl,on='nfl_id')
cb=pd.read_parquet('breaks_combine.parquet'); nb=pd.read_parquet('breaks_nfl.parquet')
cb=cb[cb.nfl_id.isin(wr.nfl_id)].copy(); nb=nb[nb.nfl_id.isin(wr.nfl_id)].copy()
TR=['decel','ret','exr','gain','tr']
def resid(df,cols,cov,fe):
    df=df.copy()
    D=pd.get_dummies(df[fe].fillna('NA'),drop_first=True).values.astype(float)
    X=np.column_stack([np.ones(len(df))]+[df[k] for k in cov]+[D])
    for k in cols:
        b=np.linalg.lstsq(X,df[k].values,rcond=None)[0]; df[k+'_adj']=df[k]-X@b
    return df
cb=resid(cb,TR,['vin','ang'],'drill'); nb=resid(nb,TR,['vin','ang'],'route')
ALL=TR+[t+'_adj' for t in TR]
def agg(df,minn,col='nfl_id'):
    g=df.groupby(col); m=g[ALL].mean(); m['n']=g.size(); return m[m.n>=minn]
def sp(a,b):
    return spearmanr(a,b)[0]
def boot(x,y,B=2000):
    n=len(x); r=[]
    for _ in range(B):
        i=rng.integers(0,n,n); r.append(sp(x[i],y[i]))
    return np.nanpercentile(r,[2.5,97.5])
out=[]
C=agg(cb,2); N=agg(nb,5)
J=C.join(N,lsuffix='_c',rsuffix='_n',how='inner')
print('combine players >=2 breaks',len(C),' NFL WR >=5 breaks',len(N),' joint',len(J))
for t in ALL:
    r=sp(J[t+'_c'].values,J[t+'_n'].values); lo,hi=boot(J[t+'_c'].values,J[t+'_n'].values)
    # permutation null
    perm=[sp(rng.permutation(J[t+'_c'].values),J[t+'_n'].values) for _ in range(1000)]
    out.append((t,len(J),r,lo,hi,np.mean(np.abs(perm)>=abs(r))))
res=pd.DataFrame(out,columns=['trait','n','rho','lo','hi','p_perm']); print(res.round(3).to_string())
# anchor: 40 time vs NFL top speed
ts=pd.read_parquet('topspeed_nfl.parquet').merge(wr[['nfl_id','forty','combine_weight','combine_height','ten_yd_split','vertical','broad_jump']],on='nfl_id'); ts=ts[(ts.n>=30)&ts.forty.notna()]
fm=pd.read_parquet('fortymax.parquet'); ts=ts.merge(fm,on='nfl_id',how='left')
for nm,x,y in [('-forty vs NFL p95 per-play max speed',-ts.forty,ts.p95),('-forty vs NFL max',-ts.forty,ts.mx),('tracked 40 max s vs NFL p95',ts.fmax,ts.p95),('10yd split(neg) vs NFL p95',-ts.ten_yd_split,ts.p95)]:
    m=x.notna()&y.notna(); xx=x[m].values; yy=y[m].values; print(nm,len(xx),round(sp(xx,yy),3),boot(xx,yy).round(3))
# P3 reliability: split-half
def split_rel(df,keycol,minn,B=500):
    rs={t:[] for t in ALL}
    ids=df.nfl_id.unique()
    for b in range(B):
        d=df.copy(); d['h']=d.groupby('nfl_id')[keycol].transform(lambda s: rng.permutation(len(s))%2) if keycol is None else 0
        yield d
def rel(df,minn,mode,B=300):
    res={}
    df=df.sort_values(['nfl_id']+(['game_id','play_id'] if 'game_id' in df else ['drill','event'])).copy()
    for t in ALL:
        rr=[]
        for b in range(B):
            d=df.copy()
            if mode=='random':
                d['h']=d.groupby('nfl_id')[t].transform(lambda s: rng.permutation(len(s))%2)
            elif mode=='oddeven': d['h']=d.groupby('nfl_id').cumcount()%2
            elif mode=='game':
                d['gi']=d.groupby('nfl_id')['game_id'].transform(lambda s: pd.factorize(s)[0]); d['h']=d.gi%2
            g=d.groupby(['nfl_id','h'])[t].mean().unstack()
            cnt=d.groupby(['nfl_id','h']).size().unstack()
            ok=(cnt>=minn).all(axis=1)&g.notna().all(axis=1); g=g[ok]
            if len(g)<10: continue
            r=np.corrcoef(g[0].rank(),g[1].rank())[0,1]; rr.append(r)
            if mode=='oddeven' or mode=='game': break
        r=np.mean(rr) if rr else np.nan; res[t]=(len(g),r,2*r/(1+r) if r==r else np.nan)
    return pd.DataFrame(res,index=['n','r_half','SB']).T
print('\nCOMBINE reliability (breaks alternated, >=1 per half)'); R1=rel(cb,1,'random'); print(R1.round(3))
print('\nNFL reliability random split breaks (>=3 per half)'); R2=rel(nb,3,'random'); print(R2.round(3))
print('\nNFL reliability odd/even games (>=2 per half)'); R3=rel(nb,2,'game'); print(R3.round(3))
# attenuation-corrected
print('\nattenuation ceilings sqrt(SB_c*SB_n)'); 
for t in ALL: print(t, round(float(np.sqrt(max(R1.loc[t,'SB'],0)*max(R2.loc[t,'SB'],0))),3))
J.to_parquet('J.parquet'); res.to_csv('p1_res.csv'); R1.to_csv('rel_c.csv'); R2.to_csv('rel_n.csv'); R3.to_csv('rel_g.csv')
