# Identical kinematic pipeline for Combine and game: x,y -> SG filter -> speed, a_lon, sustained decel.
import duckdb, numpy as np, pandas as pd
from scipy.signal import savgol_filter
import sys, os, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from paths import INTERIM, interim
S=INTERIM.as_posix()+'/'  # caches written by prep.py
R=interim('','redteam')+'/'  # redteam parquet outputs
c=duckdb.connect()
DT=0.1

def kin(d, w, tag):
    """d sorted by group 'gid' and time; adds speed/a_lon for SG window w (poly 2). Frames within w//2 of a group edge -> NaN."""
    g=d.gid.values; n=len(g)
    start=np.r_[True,g[1:]!=g[:-1]]
    pos=np.arange(n)-np.maximum.accumulate(np.where(start,np.arange(n),0))
    end=np.r_[g[1:]!=g[:-1],True]
    idx_end=np.where(end)[0]; grp_end=np.repeat(idx_end, np.diff(np.r_[-1,idx_end]))
    rem=grp_end-np.arange(n)
    hw=w//2; ok=(pos>=hw)&(rem>=hw)
    x=d.x.values; y=d.y.values
    vx=savgol_filter(x,w,2,deriv=1,delta=DT); vy=savgol_filter(y,w,2,deriv=1,delta=DT)
    ax=savgol_filter(x,w,2,deriv=2,delta=DT); ay=savgol_filter(y,w,2,deriv=2,delta=DT)
    v=np.hypot(vx,vy)
    alon=(vx*ax+vy*ay)/np.where(v>0.5,v,np.nan)
    v[~ok]=np.nan; alon[~ok]=np.nan
    d['v'+tag]=v; d['al'+tag]=alon
    # sustained decel over 0.5 s: v(t)-v(t+5) within group
    v5=np.r_[v[5:],[np.nan]*5]; same5=np.r_[g[5:]==g[:-5],[False]*5]
    d5=(v-v5)/0.5; d5[~same5]=np.nan
    d['d5'+tag]=d5
    return d

# ---------- Combine
ct=c.sql(f"""select t.nfl_id, r.combine_position cpos, r.combine_weight wt, drill_type, drill_name, event_id||'-'||attempt k, time, x, y, s
 from '{S}ct.parquet' t join '{S}cr.parquet' r using(nfl_id) where entity_type='PLAYER' order by k, time""").df()
ct['gid']=pd.factorize(ct.k)[0]
for w,tag in [(7,''),(11,'h')]: ct=kin(ct,w,tag)
# vendor-based (as in env.py)
g=ct.gid.values; same=np.r_[False,g[1:]==g[:-1]]; nxt=np.r_[g[1:]==g[:-1],False]
ct['alv']=(np.r_[ct.s.values[1:],np.nan]-np.r_[np.nan,ct.s.values[:-1]])/0.2
ct.loc[~(same&nxt),'alv']=np.nan
ct.to_parquet(R+'ck.parquet')
print('combine frames',len(ct))

# ---------- Game (REG only), with events/windows
gt=c.sql(f"""select t.game_id, t.play_id, t.nfl_id, t.time, t.x, t.y, t.s, t.event from '{S}gt.parquet' t
 order by game_id, play_id, nfl_id, time""").df()
gt['gid']=pd.factorize(pd.MultiIndex.from_arrays([gt.game_id.values,gt.play_id.values,gt.nfl_id.values]))[0] if False else \
    (gt[['game_id','play_id','nfl_id']].ne(gt[['game_id','play_id','nfl_id']].shift()).any(axis=1)).cumsum().values-1
for w,tag in [(7,''),(11,'h')]: gt=kin(gt,w,tag)
g=gt.gid.values; same=np.r_[False,g[1:]==g[:-1]]; nxt=np.r_[g[1:]==g[:-1],False]
gt['alv']=(np.r_[gt.s.values[1:],np.nan]-np.r_[np.nan,gt.s.values[:-1]])/0.2
gt.loc[~(same&nxt),'alv']=np.nan
# frame index within group
n=len(gt); st=np.r_[True,g[1:]!=g[:-1]]
gt['fi']=np.arange(n)-np.maximum.accumulate(np.where(st,np.arange(n),0))
ev=gt.loc[gt.event.notna(),['gid','event','fi']]
def first(e): return ev[ev.event.isin(e)].groupby('gid').fi.min()
snap=first(['ball_snap']); pf=first(['pass_forward'])
contact=first(['first_contact','tackle','qb_sack','qb_strip_sack','fumble','out_of_bounds','pass_arrived','pass_outcome_caught','pass_outcome_incomplete','pass_outcome_interception','touchdown','dropped_pass','pass_tipped'])
W=pd.DataFrame({'snap':snap,'pf':pf,'contact':contact})
gt=gt.drop(columns=['event']).join(W,on='gid')
gt=gt[gt.snap.notna()&(gt.fi>=gt.snap)]
gt['post']=(gt.fi-gt.snap)*0.1
# clean = before first contact-type event minus 1.0 s (10 frames) and before pass_arrived etc.
gt['clean']=gt.contact.isna()|(gt.fi<=gt.contact-10)
gt['route']=gt.pf.notna()&(gt.fi<=gt.pf)
cols=['game_id','play_id','nfl_id','gid','post','v','al','d5','vh','alh','d5h','alv','s','clean','route','x','y']
gt[cols].to_parquet(R+'gk.parquet')
print('game frames post-snap',len(gt), 'clean share',gt.clean.mean())
