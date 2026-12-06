import sys, os, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from paths import INTERIM
os.chdir(INTERIM)  # caches written by prep.py live here
import duckdb, numpy as np, pandas as pd
c=duckdb.connect()
def wrap(a): return (a+180)%360-180
def breaks(s,d,start=0,end=None):
    n=len(s); end=n if end is None else end
    out=[]; i=max(start,10)
    while i<end-14:
        dl=abs(wrap(d[i+4]-d[i]))
        if dl>45 and s[i]>=2.0:
            vin=s[max(0,i-10):i+1].max()
            if vin>=4.0:
                seg=s[i-2:i+9]; k=int(np.argmin(seg)); vmin=seg[k]
                kin=int(np.argmax(s[max(0,i-10):i+1]))+max(0,i-10)
                dt=max((i-2+k-kin)*0.1,0.1)
                vout=s[i+4:i+15].max()
                # max turn rate
                tr=np.abs(wrap(np.diff(d[i-1:i+8]))).max()*10
                ang=abs(wrap(d[min(i+9,n-1)]-d[max(i-2,0)]))
                out.append(dict(vin=vin,vmin=vmin,vout=vout,decel=(vin-vmin)/dt,ret=vmin/vin,exr=vout/vin,gain=vout-vmin,tr=tr,ang=ang,frame=i))
            i+=15
        else: i+=1
    return out
# ---- combine
ct=c.sql("select nfl_id,drill_name,event_id,attempt,time,s,dir from 'ct.parquet' where entity_type='PLAYER' and drill_type='SKILL_DRILLS_WR' order by nfl_id,drill_name,event_id,time").df()
rows=[]
for (nid,dn,ev),g in ct.groupby(['nfl_id','drill_name','event_id'],sort=False):
    for b in breaks(g.s.values,g.dir.values): b.update(nfl_id=nid,drill=dn,event=ev); rows.append(b)
cb=pd.DataFrame(rows); cb.to_parquet('breaks_combine.parquet'); print('combine breaks',len(cb),cb.nfl_id.nunique())
# ---- NFL
q="""select g.game_id,g.play_id,g.nfl_id,g.time,g.s,g.dir,g.event,p.route_ran from 'gt.parquet' g
join 'pp.parquet' p using(game_id,play_id,nfl_id)
where p.route_ran is not null and p.play_nullified_by_penalty is distinct from 'Y' order by g.game_id,g.play_id,g.nfl_id,g.time"""
gt=c.sql(q).df(); print(len(gt))
rows=[]; spd=[]
for (gid,pid,nid),g in gt.groupby(['game_id','play_id','nfl_id'],sort=False):
    ev=g.event.values; idx=np.where(ev=='ball_snap')[0]
    if len(idx)==0: continue
    a=idx[0]; pf=np.where(ev=='pass_forward')[0]
    if len(pf)==0: continue
    e=min(pf[0]+1,a+60,len(g))
    if e-a<25: continue
    s=g.s.values; d=g.dir.values
    spd.append((nid,gid,pid,s[a:e].max()))
    for b in breaks(s[:e],d[:e],start=a+10,end=e): b.update(nfl_id=nid,game_id=gid,play_id=pid,route=g.route_ran.iloc[0],t_since_snap=(b['frame']-a)*0.1); rows.append(b)
nb=pd.DataFrame(rows); nb.to_parquet('breaks_nfl.parquet'); print('nfl breaks',len(nb),nb.nfl_id.nunique())
pd.DataFrame(spd,columns=['nfl_id','game_id','play_id','maxs']).to_parquet('playmax_nfl.parquet')
# all-play top speed
ts=c.sql("select nfl_id,quantile_cont(m,0.95) p95,max(m) mx,count(*) n from (select nfl_id,game_id,play_id,max(s) m from 'gt.parquet' group by all) group by 1").df(); ts.to_parquet('topspeed_nfl.parquet')
# combine 40 max
f=c.sql("select nfl_id,max(s) fmax from 'ct.parquet' where entity_type='PLAYER' and drill_type='FORTY_YARD_DASH' group by 1").df(); f.to_parquet('fortymax.parquet')
