import numpy as np, pandas as pd, duckdb
from scipy.stats import spearmanr
import sys, os, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from paths import INTERIM, interim
S=INTERIM.as_posix()+'/'  # caches written by prep.py
R=interim('','redteam')+'/'  # redteam parquet outputs
rng=np.random.default_rng(11)
out=open(pathlib.Path(__file__).with_name('r3_out.txt'),'w')
def P(*a): print(*a); print(*a,file=out)
def boot(x,y,B=1000):
    x=np.asarray(x);y=np.asarray(y);n=len(x)
    return np.nanpercentile([spearmanr(x[i],y[i])[0] for i in (rng.integers(0,n,n) for _ in range(B))],[2.5,97.5])
def pcor(df,a,b,z):
    r=df[[a,b]+z].rank()
    X=np.c_[np.ones(len(r)),r[z].values]
    ra=r[a]-X@np.linalg.lstsq(X,r[a],rcond=None)[0]; rb=r[b]-X@np.linalg.lstsq(X,r[b],rcond=None)[0]
    return np.corrcoef(ra,rb)[0,1]
def pboot(df,a,b,z,B=1000):
    n=len(df); return np.nanpercentile([pcor(df.iloc[rng.integers(0,n,n)],a,b,z) for _ in range(B)],[2.5,97.5])
M=pd.read_parquet(R+'M.parquet'); M['forty']=pd.to_numeric(M.forty,errors='coerce'); M['wt']=pd.to_numeric(M.wt,errors='coerce')
ck=pd.read_parquet(R+'ck.parquet',columns=['k','nfl_id','drill_type','drill_name','v','d5'])
att=ck.groupby(['k','nfl_id','drill_type','drill_name']).agg(pk5=('d5','max'),vmax=('v','max')).reset_index()
att['dname']=att.drill_name.str.replace('_LEFT|_RIGHT','',regex=True)
gk=pd.read_parquet(R+'gk.parquet',columns=['nfl_id','gid','game_id','post','d5','clean'])
gk=gk[(gk.post<=8)&gk.clean]
pp=gk.groupby(['nfl_id','gid']).d5.max().dropna().reset_index()

# 1. extreme-value matched: max over k random clean plays, k = # Combine attempts of player (all drills excl 40)
P('== 1. Opportunity-matched maxima: P(max over k random game plays > Combine max), k = n Combine attempts')
natt=att[att.drill_type!='FORTY_YARD_DASH'].groupby('nfl_id').k.nunique()
cmax=att[att.drill_type!='FORTY_YARD_DASH'].groupby('nfl_id').pk5.max()
g=dict(tuple(pp.groupby('nfl_id').d5))
res=[]
for nid in M.nfl_id:
    if nid not in g or nid not in natt.index: continue
    arr=g[nid].values; k=int(natt[nid])
    if len(arr)<k: continue
    sims=[(rng.choice(arr,k,replace=False).max()>cmax[nid]) for _ in range(200)]
    res.append((nid,k,np.mean(sims)))
res=pd.DataFrame(res,columns=['nfl_id','k','p']).merge(M[['nfl_id','cpos']])
P(f"  overall mean prob {res.p.mean():.3f} (n={len(res)}, median k={res.k.median():.0f}); share players with p>0.5: {(res.p>.5).mean():.3f}")
P('  by pos: '+' '.join(f"{a}:{b.p.mean():.2f}(n={len(b)})" for a,b in res.groupby('cpos')))
# same with k = 3 braking-relevant attempts only
# 2. within-position drill-specific & partial on weight
P('\n== 2. Drill-specific braking transfer, within position, raw and partial|weight (Spearman, boot CI)')
for dn in ['SHORT_SHUTTLE','THREE_CONE_DRILL','CURL_ROUTE','COMEBACK_ROUTE','GAUNTLET_DRILL','FRONT_START_WAVE_DRILL_AND_LATERAL_REACTION','TERYL_AUSTIN_DRILL_2','PASS_PRO-MIRROR_DRILL','PASS_PRO_MIRROR_DRILL']:
    a=att[att.dname==dn].groupby('nfl_id').pk5.max().rename('cd')
    X=M.set_index('nfl_id').join(a,how='inner').reset_index()
    for pos,x in [('ALL',X)]+list(X.groupby('cpos')):
        x=x[['cd','G_pk5_p90_cl','wt']].dropna()
        if len(x)<18: continue
        r=spearmanr(x.cd,x.G_pk5_p90_cl)[0]; ci=boot(x.cd,x.G_pk5_p90_cl)
        pr=pcor(x,'cd','G_pk5_p90_cl',['wt']); pci=pboot(x,'cd','G_pk5_p90_cl',['wt'])
        P(f"  {dn[:30]:30s} {pos:3s} n={len(x):3d} rho={r:+.2f} [{ci[0]:+.2f},{ci[1]:+.2f}]  partial|wt={pr:+.2f} [{pci[0]:+.2f},{pci[1]:+.2f}]")
# 3. Pooled braking: how much is weight?
x=M[['C_pk5','G_pk5_p90_cl','wt','cpos']].dropna()
P('\n== 3. Pooled braking transfer (any-drill max d05 -> game p90 clean): raw %.2f; partial|wt %.2f; partial|wt+pos dummies %.2f'%(
  spearmanr(x.C_pk5,x.G_pk5_p90_cl)[0], pcor(x,'C_pk5','G_pk5_p90_cl',['wt']),
  pcor(pd.concat([x,pd.get_dummies(x.cpos,drop_first=True).astype(float)],axis=1),'C_pk5','G_pk5_p90_cl',['wt']+list(pd.get_dummies(x.cpos,drop_first=True).columns))))
P('   weight vs game braking rho %.2f ; weight vs combine braking rho %.2f'%(spearmanr(x.wt,x.G_pk5_p90_cl)[0],spearmanr(x.wt,x.C_pk5)[0]))
# 4. Top speed partial: tracked 40 max vs forty time & weight, within WR/DL/DB
P('\n== 4. Top speed: tracked 40 max (SG7) vs game p95, partial | forty + weight')
for pos in ['WR','DB','DL','OL','TE']:
    x=M[M.cpos==pos][['C_v40','G_vmax_p95','forty','wt']].dropna()
    if len(x)<18: continue
    r1=spearmanr(-x.forty,x.G_vmax_p95)[0]; r2=pcor(x,'C_v40','G_vmax_p95',['forty','wt']); ci=pboot(x,'C_v40','G_vmax_p95',['forty','wt'])
    P(f"  {pos} n={len(x)}: -forty rho {r1:.2f}; tracked-max partial|forty+wt {r2:.2f} [{ci[0]:.2f},{ci[1]:.2f}]")
# 5. Game braking as role demand: how much variance is between-position?
P('\n== 5. Game braking metric by position (median G p90 clean d05): '+' '.join(f"{a}:{b.G_pk5_p90_cl.median():.2f}" for a,b in M.groupby('cpos')))
P('   Combine any-drill max d05 by position: '+' '.join(f"{a}:{b.C_pk5.median():.2f}" for a,b in M.groupby('cpos')))
out.close()
