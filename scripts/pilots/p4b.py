import sys, os, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from paths import INTERIM
os.chdir(INTERIM)  # caches written by prep.py live here
import numpy as np, pandas as pd, duckdb
from scipy.stats import spearmanr, rankdata
rng=np.random.default_rng(2); c=duckdb.connect()
cr=pd.read_parquet('cr.parquet'); cr=cr.apply(lambda c: pd.to_numeric(c,errors='coerce') if c.name!='combine_position' else c).set_index('nfl_id')
def boot(x,y,B=2000):
    n=len(x); r=[]
    for _ in range(B):
        i=rng.integers(0,n,n); r.append(spearmanr(x[i],y[i])[0])
    return np.nanpercentile(r,[2.5,97.5])
def rep(lab,x,y):
    m=x.notna()&y.notna(); x=x[m].values; y=y[m].values; r=spearmanr(x,y)[0]; lo,hi=boot(x,y); print(f'{lab}: n={len(x)} rho={r:.3f} [{lo:.3f},{hi:.3f}]'); return r,len(x)
def launch(df):  # df ordered frames of one attempt: features from first 1s
    s=df.s.values; x=df.x.values; y=df.y.values
    if len(s)<12: return None
    return dict(s5=s[5],s10=s[10],d10=np.hypot(x[10]-x[0],y[10]-y[0]),amax=np.max(np.diff(s[:12]))*10)
# combine launch metrics: 40 dash and DL pass-rush / WR routes' first second
def comb(dtype,dname=None,pos=None):
    q=f"select nfl_id,event_id,time,x,y,s from 'ct.parquet' where entity_type='PLAYER' and drill_type='{dtype}'"+(f" and drill_name='{dname}'" if dname else '')+" order by nfl_id,event_id,time"
    d=c.sql(q).df(); rows=[]
    for (nid,ev),g in d.groupby(['nfl_id','event_id'],sort=False):
        r=launch(g)
        if r: r['nfl_id']=nid; r['ev']=ev; rows.append(r)
    return pd.DataFrame(rows)
f40=comb('FORTY_YARD_DASH'); prd=comb('SKILL_DRILLS_DL','PASS_RUSH_DRILL'); print(len(f40),len(prd))
def pl(df): return df.groupby('nfl_id')[['s5','s10','d10','amax']].mean()
F=pl(f40); P=pl(prd)
# ----- DL
pp=c.sql("""select nfl_id,player_get_off gof from 'pp.parquet' p join 'g.parquet' g using(game_id) where g.season_type='REG' and player_get_off is not null and player_get_off<>'NA'""").df()
pp['gof']=pd.to_numeric(pp.gof); dl=cr[cr.combine_position=='DL']; pp=pp[pp.nfl_id.isin(dl.index)]
G=pp.groupby('nfl_id').gof.agg(['mean','median','size']); G=G[G['size']>=50]; print('DL >=50 get_off plays',len(G))
# NFL tracking-derived burst for DL rush plays
q="""select g.game_id,g.play_id,g.nfl_id,g.x,g.y,g.s,g.event from 'gt.parquet' g join (select game_id,play_id,nfl_id from 'pp.parquet' where player_get_off<>'NA') p using(game_id,play_id,nfl_id) order by 1,2,3,g.time"""
t=c.sql(q).df(); t=t[t.nfl_id.isin(dl.index)]; rows=[]
for (gid,pid,nid),g in t.groupby(['game_id','play_id','nfl_id'],sort=False):
    ev=g.event.values; k=np.where(ev=='ball_snap')[0]
    if len(k)==0 or len(g)<k[0]+12: continue
    a=k[0]; s=g.s.values; x=g.x.values; y=g.y.values
    rows.append((nid,s[a+5],s[a+10],np.hypot(x[a+10]-x[a],y[a+10]-y[a])))
T=pd.DataFrame(rows,columns=['nfl_id','s5','s10','d10']).groupby('nfl_id').agg(['mean','size']); 
T.columns=['_'.join(c) for c in T.columns]; T=T[T.s5_size>=30]; print('DL tracked burst players',len(T))
print('--- P4 DL')
J=G.join(dl[['ten_yd_split','forty','combine_weight']]).join(F.add_prefix('f40_')).join(P.add_prefix('pr_')).join(T[['s10_mean','d10_mean']].add_prefix('nfl_'))
for cmb in ['ten_yd_split','forty','f40_s5','f40_s10','f40_d10','f40_amax','pr_s5','pr_s10','pr_d10','pr_amax','combine_weight']:
    rep(f'DL combine {cmb} vs NFL player_get_off(mean)',J[cmb],J['mean'])
for cmb in ['ten_yd_split','f40_d10','pr_d10','pr_s10']:
    rep(f'DL combine {cmb} vs NFL tracked d10 (get-off distance first 1s)',J[cmb],J['nfl_d10_mean'])
rep('DL NFL tracked d10 vs player_get_off',J['nfl_d10_mean'],J['mean'])
# reliability get_off
pp['k']=pp.groupby('nfl_id').cumcount()%2; h=pp.groupby(['nfl_id','k']).gof.agg(['mean','size']).unstack(); h=h[(h['size']>=25).all(axis=1)]
r=np.corrcoef(rankdata(h['mean'][0]),rankdata(h['mean'][1]))[0,1]; print('DL get_off split-half r',round(r,3),'SB',round(2*r/(1+r),3),'n',len(h))
# combine PASS_RUSH reliability: attempts
ev=prd.sort_values(['nfl_id']).copy(); ev['k']=ev.groupby('nfl_id').cumcount(); two=ev.groupby('nfl_id').filter(lambda g:len(g)>=2)
for col in ['s5','s10','d10']:
    w=two[two.k<2].pivot(index='nfl_id',columns='k',values=col); r=np.corrcoef(w[0].rank(),w[1].rank())[0,1]; print('PASS_RUSH attempt1 vs 2',col,'r',round(r,3),'n',len(w))
# ----- WR burst
print('--- P1b WR launch')
wr=cr[cr.combine_position=='WR']
q="""select g.game_id,g.play_id,g.nfl_id,g.x,g.y,g.s,g.event from 'gt.parquet' g join (select game_id,play_id,nfl_id from 'pp.parquet' where route_ran is not null and in_motion_at_ball_snap is distinct from TRUE) p using(game_id,play_id,nfl_id) order by 1,2,3,g.time"""
t=c.sql(q).df(); t=t[t.nfl_id.isin(wr.index)]; rows=[]
for (gid,pid,nid),g in t.groupby(['game_id','play_id','nfl_id'],sort=False):
    ev=g.event.values; k=np.where(ev=='ball_snap')[0]
    if len(k)==0 or len(g)<k[0]+30: continue
    a=k[0]; s=g.s.values; x=g.x.values; y=g.y.values
    rows.append((nid,gid,s[a+5],s[a+10],np.hypot(x[a+10]-x[a],y[a+10]-y[a]),np.hypot(x[a+25]-x[a],y[a+25]-y[a])))
W=pd.DataFrame(rows,columns=['nfl_id','gid','s5','s10','d10','d25'])
Wg=W.groupby('nfl_id').agg(s10=('s10','mean'),d10=('d10','mean'),d25=('d25','mean'),n=('s5','size')); Wg=Wg[Wg.n>=40]; print('WR with >=40 launches',len(Wg))
W['k']=W.groupby('nfl_id').cumcount()%2; h=W.groupby(['nfl_id','k']).d10.agg(['mean','size']).unstack(); h=h[(h['size']>=20).all(axis=1)]
r=np.corrcoef(rankdata(h['mean'][0]),rankdata(h['mean'][1]))[0,1]; print('WR NFL d10 split-half r',round(r,3),'SB',round(2*r/(1+r),3),'n',len(h))
J=Wg.join(wr[['ten_yd_split','forty','combine_weight']]).join(F.add_prefix('f40_'))
for cmb in ['ten_yd_split','forty','f40_s5','f40_s10','f40_d10','f40_amax','combine_weight']:
    for nf in ['d10','d25']: rep(f'WR combine {cmb} vs NFL {nf}',J[cmb],J[nf])

print('--- PARTIALS (rank, control weight)')
def pcorr(x,y,Z):
    rx,ry=rankdata(x),rankdata(y); Zr=np.column_stack([np.ones(len(x))]+[rankdata(z) for z in Z.T])
    ex=rx-Zr@np.linalg.lstsq(Zr,rx,rcond=None)[0]; ey=ry-Zr@np.linalg.lstsq(Zr,ry,rcond=None)[0]; return np.corrcoef(ex,ey)[0,1]
def part(lab,J,x,y,ctrl):
    d=J[[x,y]+ctrl].dropna(); X=d[x].values;Y=d[y].values;Z=d[ctrl].values; r=pcorr(X,Y,Z); bs=[]
    for _ in range(1500):
        i=rng.integers(0,len(d),len(d)); bs.append(pcorr(X[i],Y[i],Z[i]))
    print(f'{lab}: n={len(d)} partial={r:.3f} [{np.percentile(bs,2.5):.3f},{np.percentile(bs,97.5):.3f}]')
Jd=G.join(dl[['ten_yd_split','forty','combine_weight']]).join(F.add_prefix('f40_')).join(P.add_prefix('pr_'))
for cmb in ['ten_yd_split','forty','f40_s10','f40_amax','pr_amax','pr_s10']: part(f'DL {cmb} -> get_off | weight',Jd,cmb,'mean',['combine_weight'])
part('DL f40_s10 -> get_off | weight, 10yd',Jd,'f40_s10','mean',['combine_weight','ten_yd_split'])
part('DL pr_amax -> get_off | weight, 10yd',Jd,'pr_amax','mean',['combine_weight','ten_yd_split'])
Jw=Wg.join(wr[['ten_yd_split','forty','combine_weight']]).join(F.add_prefix('f40_'))
for cmb in ['ten_yd_split','forty','f40_s10']: part(f'WR {cmb} -> NFL d10 | weight',Jw,cmb,'d10',['combine_weight'])
