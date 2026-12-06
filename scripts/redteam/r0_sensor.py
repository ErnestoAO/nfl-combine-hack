# Sensor/smoothing invariance check: vendor s vs position-derived speed, both domains
import duckdb, numpy as np, pandas as pd
import sys, os, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from paths import INTERIM, interim
S=INTERIM.as_posix()+'/'  # caches written by prep.py
c=duckdb.connect()
ct=c.sql(f"select event_id||'-'||attempt k, drill_type, time, x,y,s,a,dis from '{S}ct.parquet' where entity_type='PLAYER' order by k,time").df()
gt=c.sql(f"select game_id||'-'||play_id||'-'||nfl_id k, time,x,y,s,a,dis from '{S}gt.parquet' where game_id % 7 = 0 order by k,time").df()
def prep(d):
    k=d.k.values; same=np.r_[False,k[1:]==k[:-1]]
    dx=np.r_[np.nan,np.diff(d.x.values)]; dy=np.r_[np.nan,np.diff(d.y.values)]
    step=np.hypot(dx,dy); step[~same]=np.nan
    d['step']=step
    # central diff speed from positions
    nxt=np.r_[k[1:]==k[:-1],False]
    xp=np.r_[d.x.values[2:],np.nan,np.nan]; xm=d.x.values
    cx=(np.r_[d.x.values[1:],np.nan]-np.r_[np.nan,d.x.values[:-1]])/0.2
    cy=(np.r_[d.y.values[1:],np.nan]-np.r_[np.nan,d.y.values[:-1]])/0.2
    v=np.hypot(cx,cy); v[~(same&nxt)]=np.nan; d['vpos']=v
    # second difference of position (noise proxy)
    ddx=np.r_[np.nan,np.diff(d.x.values,2),np.nan]; ddy=np.r_[np.nan,np.diff(d.y.values,2),np.nan]
    dd=np.hypot(ddx,ddy)/0.01; dd[~(same&nxt)]=np.nan; d['acc_raw']=dd
    # vendor s first difference
    ds=np.r_[np.nan,np.diff(d.s.values)]/0.1; ds[~same]=np.nan; d['ds']=ds
    return d
for name,d in [('combine',ct),('game',gt)]:
    d=prep(d); m=d.dropna(subset=['vpos','step'])
    print(f"== {name}: frames {len(m)}")
    print(" dis vs step(pos) median abs diff %.4f ; s vs vpos corr %.4f ; median(s/vpos | vpos>3) %.3f ; median |s-vpos| %.3f"%(
        np.median(np.abs(m.dis-m.step)), np.corrcoef(m.s,m.vpos)[0,1], np.median((m.s/m.vpos)[m.vpos>3]), np.median(np.abs(m.s-m.vpos))))
    # lag: corr of s with vpos shifted
    for L in [-3,-2,-1,0,1,2,3]:
        sh=d.groupby('k').vpos.shift(L)
        mm=pd.DataFrame({'s':d.s,'v':sh}).dropna()
        print(f"   lag {L:+d}: corr {np.corrcoef(mm.s,mm.v)[0,1]:.4f}", end='')
    print()
    print(" raw 2nd-diff accel |a| from positions: p50 %.2f p95 %.2f p99 %.2f p99.9 %.2f"%tuple(np.nanpercentile(m.acc_raw,[50,95,99,99.9])))
    print(" vendor a: p50 %.2f p95 %.2f p99 %.2f p99.9 %.2f max %.2f"%tuple(list(np.nanpercentile(d.a,[50,95,99,99.9]))+[d.a.max()]))
    print(" |ds/dt| vendor s: p50 %.2f p95 %.2f p99 %.2f p99.9 %.2f"%tuple(np.nanpercentile(np.abs(d.ds.dropna()),[50,95,99,99.9])))
    # high-frequency roughness: std of 2nd diff of s
    d2=d.groupby('k').s.diff().groupby(d.k).diff().dropna()
    print(" std 2nd diff vendor s %.4f ; std 2nd diff vpos %.4f"%(d2.std(), d.groupby('k').vpos.diff().groupby(d.k).diff().dropna().std()))
    # decimals: fraction of s values that are multiples of 1/3 * 0.01 patterns
    frac=np.round(d.s.values*100)%1
    print(" fraction s with >2 decimals:", np.mean(np.abs(d.s.values*100-np.round(d.s.values*100))>1e-6))
