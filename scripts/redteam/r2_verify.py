import duckdb, numpy as np, pandas as pd
from scipy.stats import spearmanr
import sys, os, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from paths import INTERIM, interim
S=INTERIM.as_posix()+'/'  # caches written by prep.py
R=interim('','redteam')+'/'  # redteam parquet outputs
rng=np.random.default_rng(7)
ck=pd.read_parquet(R+'ck.parquet')
c=duckdb.connect()
cr=c.sql(f"select nfl_id, combine_position cpos, combine_weight wt, forty from '{S}cr.parquet'").df()
out=open(pathlib.Path(__file__).with_name('r2_out.txt'),'w')
def P(*a):
    print(*a); print(*a,file=out)

def boot_ci(x,y,B=2000,f=lambda a,b: spearmanr(a,b)[0]):
    x=np.asarray(x); y=np.asarray(y); n=len(x); bs=[]
    for _ in range(B):
        i=rng.integers(0,n,n); bs.append(f(x[i],y[i]))
    return np.nanpercentile(bs,[2.5,97.5])
def prop_ci(k,n):
    p=k/n; z=1.96; d=1+z*z/n; cen=(p+z*z/(2*n))/d; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return p,cen-h,cen+h

# ---------- A. drill audit (per attempt)
ck['dec']=-ck.al; ck['dech']=-ck.alh; ck['decv']=-ck.alv
att=ck.groupby(['k','nfl_id','cpos','drill_type','drill_name']).agg(
    vmax=('v','max'), pk=('dec','max'), pkh=('dech','max'), pk5=('d5','max'), pk5h=('d5h','max'), pkv=('decv','max')).reset_index()
att['dname']=att.drill_name.str.replace('_LEFT|_RIGHT','',regex=True).str.replace('PASS_PRO_MIRROR','PASS_PRO-MIRROR').str.replace('SPEED_OUT_ROUTE','SPEED_OUT')
da=att.groupby(['drill_type','dname']).agg(n=('nfl_id','nunique'),vmax=('vmax','median'),peak_dec=('pk','median'),peak_dec_p90=('pk',lambda s: s.quantile(.9)),peak_d05=('pk5','median')).reset_index().sort_values('peak_d05',ascending=False)
P('== A. Combine drills: per-attempt peak decel (SG7 a_lon, yd/s^2) and peak 0.5s speed drop rate (d05), medians across attempts')
P(da.round(2).to_string(index=False))

# ---------- Combine per player
cp=att.groupby('nfl_id').agg(C_pk=('pk','max'),C_pkh=('pkh','max'),C_pk5=('pk5','max'),C_pk5h=('pk5h','max'),C_pkv=('pkv','max')).reset_index()
# env.py comparator: frame-level p95 of decel (vendor) s>=3, all drills
fr=ck[ck.s>=3].groupby('nfl_id').agg(C_fp95v=('decv',lambda s: s.quantile(.95)),C_fp95=('dec',lambda s: s.quantile(.95))).reset_index()
f40=att[att.drill_type=='FORTY_YARD_DASH'].groupby('nfl_id').vmax.max().rename('C_v40').reset_index()
cp=cp.merge(fr,on='nfl_id',how='left').merge(f40,on='nfl_id',how='left').merge(cr,on='nfl_id')

# ---------- Game
gk=pd.read_parquet(R+'gk.parquet',columns=['game_id','play_id','nfl_id','gid','post','v','al','d5','alh','d5h','alv','s','clean','route'])
gk=gk[gk.post<=8.0]
gk['dec']=-gk.al; gk['dech']=-gk.alh; gk['decv']=-gk.alv
# plausibility of frames
P('\n== C. Plausibility (game post-snap frames <=8s, SG7): share of frames with a_lon < -11 yd/s^2 (~-10 m/s^2): %.5f ; < -15: %.6f'%((gk.dec>11).mean(),(gk.dec>15).mean()))
P('   Combine: share < -11: %.5f ; < -15: %.6f'%((ck.dec>11).mean(),(ck.dec>15).mean()))
P('   game d05 (0.5s sustained) > 11: %.5f ; combine %.5f'%((gk.d5>11).mean(),(ck.d5>11).mean()))
def playpk(df,label):
    a=df.groupby(['gid','nfl_id','game_id']).agg(pk=('dec','max'),pkh=('dech','max'),pk5=('d5','max'),pk5h=('d5h','max'),pkv=('decv','max'),vmax=('v','max')).reset_index()
    a['win']=label; return a
pa=playpk(gk,'all'); pc=playpk(gk[gk.clean],'clean'); prt=playpk(gk[gk.route],'route')
nplay=pa.groupby('nfl_id').gid.nunique().rename('nplays')
def summ(a,suffix):
    q=a.groupby('nfl_id').agg(**{f'G_pk_p50{suffix}':('pk','median'),f'G_pk_p90{suffix}':('pk',lambda s:s.quantile(.9)),f'G_pk_max{suffix}':('pk','max'),
        f'G_pk5_p90{suffix}':('pk5',lambda s:s.quantile(.9)),f'G_pk5_p50{suffix}':('pk5','median'),f'G_pk5_max{suffix}':('pk5','max'),
        f'G_pkh_p90{suffix}':('pkh',lambda s:s.quantile(.9)),f'G_pk5h_p90{suffix}':('pk5h',lambda s:s.quantile(.9)),
        f'G_pkv_p90{suffix}':('pkv',lambda s:s.quantile(.9)),f'G_vmax_p95{suffix}':('vmax',lambda s:s.quantile(.95)),f'G_vmax_max{suffix}':('vmax','max'),f'G_n{suffix}':('gid','nunique')})
    return q
gp=summ(pa,'').join(summ(pc,'_cl')).join(summ(prt,'_rt')).join(nplay)
gfr=gk[gk.s>=3].groupby('nfl_id').agg(G_fp95v=('decv',lambda s:s.quantile(.95)),G_fp95=('dec',lambda s:s.quantile(.95)))
gp=gp.join(gfr).reset_index()
M=cp.merge(gp,on='nfl_id'); M=M[M.nplays>=50]
M.to_parquet(R+'M.parquet')
P('\n== B. "Game brakes harder than Combine" share of players (players with >=50 REG plays and Combine tracking), Wilson 95% CI')
tests=[('env.py replication: frame p95 vendor-decel s>=3, game vs combine','G_fp95v','C_fp95v'),
 ('same pipeline SG7 frame p95 s>=3','G_fp95','C_fp95'),
 ('game MAX play-peak (SG7) > combine max of any drill','G_pk_max','C_pk'),
 ('game p90 play-peak (SG7, all post-snap) > combine max any drill','G_pk_p90','C_pk'),
 ('game p90 play-peak CLEAN (pre-contact-1s) > combine max any drill','G_pk_p90_cl','C_pk'),
 ('game median play-peak CLEAN > combine max any drill','G_pk_p50_cl','C_pk'),
 ('SG11 heavy smoothing: game p90 clean > combine max','G_pkh_p90_cl','C_pkh'),
 ('0.5s sustained d05: game p90 clean > combine max','G_pk5_p90_cl','C_pk5'),
 ('0.5s sustained d05 SG11: game p90 clean > combine max','G_pk5h_p90_cl','C_pk5h'),
 ('0.5s d05: game MAX clean > combine max','G_pk5_max_cl','C_pk5'),
 ('vendor-s: game p90 clean > combine max','G_pkv_p90_cl','C_pkv')]
for lab,g,cc in tests:
    x=M[[g,cc,'cpos']].dropna(); k=(x[g]>x[cc]).sum(); n=len(x); p,lo,hi=prop_ci(k,n)
    bypos=' '.join(f"{pp}:{(xx[g]>xx[cc]).mean():.2f}" for pp,xx in x.groupby('cpos'))
    P(f"  {lab}: {p:.3f} [{lo:.3f},{hi:.3f}] n={n} | medG={x[g].median():.2f} medC={x[cc].median():.2f} | {bypos}")

# ---------- D. Speed-band matched sustained decel (d05 by starting speed band)
def band(v): return pd.cut(v,[3,5,7,13],right=False,labels=['3-5','5-7','7+'])
ck['band']=band(ck.v); gk['band']=band(gk.v)
cb=ck.dropna(subset=['band','d5']).groupby(['nfl_id','band'],observed=True).d5.max().rename('C').reset_index()
gc=gk[gk.clean].dropna(subset=['band','d5'])
gb=gc.groupby(['nfl_id','gid','band'],observed=True).d5.max().reset_index().groupby(['nfl_id','band'],observed=True).d5.agg(G90=lambda s:s.quantile(.9),Gmed='median',Gn='size').reset_index()
B=cb.merge(gb,on=['nfl_id','band']).merge(cr[['nfl_id','cpos']],on='nfl_id'); B=B[B.nfl_id.isin(M.nfl_id)&(B.Gn>=20)]
P('\n== D. Speed-band matched: combine max d05 (start speed band) vs game p90 of play-peak d05 in same band (clean windows)')
for b,x in B.groupby('band',observed=True):
    k=(x.G90>x.C).sum(); p,lo,hi=prop_ci(k,len(x)); r=spearmanr(x.C,x.G90)[0]
    P(f"  band {b}: share G90>Cmax {p:.2f} [{lo:.2f},{hi:.2f}] n={len(x)}; median C {x.C.median():.2f} G90 {x.G90.median():.2f} Gmed {x.Gmed.median():.2f}; rho {r:.2f}")
# Combine frames available per band: how many attempts reach >=7 yd/s then brake?
P('  Combine attempts with a braking event (d05>4) starting >=7 yd/s, by drill:')
e=ck[(ck.v>=7)&(ck.d5>4)].groupby('drill_type').k.nunique(); P('   '+e.to_string().replace('\n','\n   '))
pl7=ck[(ck.v>=7)&(ck.d5>4)].nfl_id.nunique(); P(f'   players with any >=7 yd/s braking event in Combine: {pl7} of {ck.nfl_id.nunique()}')

# ---------- E. Top speed, identical pipeline
P('\n== E. Top speed (SG7 from x,y): Combine 40 max vs game p95 of play-max speed (all post-snap)')
for pos in ['ALL','WR','DB','DL','OL','TE']:
    x=M if pos=='ALL' else M[M.cpos==pos]; x=x[['C_v40','G_vmax_p95','G_vmax_max','wt','forty']].dropna()
    r=spearmanr(x.C_v40,x.G_vmax_p95)[0]; ci=boot_ci(x.C_v40.values,x.G_vmax_p95.values)
    ex=(x.G_vmax_max>x.C_v40).mean(); ratio=(x.G_vmax_p95/x.C_v40).median()
    P(f"  {pos}: n={len(x)} rho={r:.2f} [{ci[0]:.2f},{ci[1]:.2f}] | game p95/C40 median {ratio:.2f} | share game MAX > C40 {ex:.2f}")

# ---------- F. Braking transfer
P('\n== F. Braking transfer: Spearman (bootstrap 95% CI)')
pairs=[('C_pk5','G_pk5_p90_cl','d05 combine max -> game p90 clean'),('C_pk','G_pk_p90_cl','SG7 peak combine max -> game p90 clean'),('C_pk5','G_pk5_p50_cl','d05 combine max -> game median clean')]
for a,b,lab in pairs:
    for pos in ['ALL','WR','DB','DL','OL','TE']:
        x=M if pos=='ALL' else M[M.cpos==pos]; x=x[[a,b,'wt']].dropna()
        r=spearmanr(x[a],x[b])[0]; ci=boot_ci(x[a].values,x[b].values,B=1000)
        P(f"  {lab} {pos}: n={len(x)} rho={r:.2f} [{ci[0]:.2f},{ci[1]:.2f}]")
# Braking-drill-specific combine
P('  Drill-specific combine braking (max d05 in that drill) -> game p90 clean d05:')
for dn in ['SHORT_SHUTTLE','THREE_CONE_DRILL','CURL_ROUTE','COMEBACK_ROUTE','BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL','W_DRILL','GAUNTLET_DRILL','FORTY_YARD_DASH']:
    a=att[att.dname==dn].groupby('nfl_id').pk5.max().rename('cd')
    x=M.set_index('nfl_id').join(a,how='inner')[['cd','G_pk5_p90_cl']].dropna()
    if len(x)<15: continue
    r=spearmanr(x.cd,x.G_pk5_p90_cl)[0]; ci=boot_ci(x.cd.values,x.G_pk5_p90_cl.values,B=1000)
    P(f"   {dn}: n={len(x)} rho={r:.2f} [{ci[0]:.2f},{ci[1]:.2f}]")

# ---------- G. Reliability
P('\n== G. Reliability')
pc2=pc.copy(); pc2['h']=(pc2.game_id%2)
h=pc2.groupby(['nfl_id','h']).pk5.quantile(.9).unstack().dropna(); h=h[h.index.isin(M.nfl_id)]
r=np.corrcoef(h[0],h[1])[0,1]; P(f"  game braking (p90 clean d05) odd/even game_id: r={r:.2f}, SB={2*r/(1+r):.2f}, n={len(h)}")
pa2=pa.copy(); pa2['h']=pa2.game_id%2
h=pa2.groupby(['nfl_id','h']).vmax.quantile(.95).unstack().dropna(); h=h[h.index.isin(M.nfl_id)]
r=np.corrcoef(h[0],h[1])[0,1]; P(f"  game top speed p95 odd/even: r={r:.2f}, SB={2*r/(1+r):.2f}, n={len(h)}")
# combine parallel forms: two 40 attempts (max v); two braking drills
f=att[att.drill_type=='FORTY_YARD_DASH'].sort_values('k').groupby('nfl_id').vmax.apply(list); f=f[f.apply(len)>=2]
a1=np.array([l[0] for l in f]); a2=np.array([l[1] for l in f]); r=np.corrcoef(a1,a2)[0,1]
P(f"  combine 40 max speed attempt1 vs 2: r={r:.2f}, n={len(f)}")
for d1,d2 in [('SHORT_SHUTTLE','THREE_CONE_DRILL'),('CURL_ROUTE','COMEBACK_ROUTE'),('BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL','W_DRILL'),('POST_CORNER_ROUTE','SLANT_ROUTE')]:
    a=att[att.dname==d1].groupby('nfl_id').pk5.max(); b=att[att.dname==d2].groupby('nfl_id').pk5.max()
    x=pd.concat([a,b],axis=1,keys=['a','b']).dropna()
    P(f"  combine braking d05 {d1} vs {d2}: rho={spearmanr(x.a,x.b)[0]:.2f}, n={len(x)}")
# shuttle attempts 1 vs 2
f=att[att.drill_type=='SHORT_SHUTTLE'].sort_values('k').groupby('nfl_id').pk5.apply(list); f=f[f.apply(len)>=2]
if len(f)>5:
    a1=np.array([l[0] for l in f]); a2=np.array([l[1] for l in f]); P(f"  shuttle braking attempt1 vs 2: r={np.corrcoef(a1,a2)[0,1]:.2f}, n={len(f)}")
out.close()
