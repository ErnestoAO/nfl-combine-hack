# 02 - Competition prompt and Combine papers

## A) Competition: NFL Big Data Bowl 2027 (Kaggle)

### CAVEAT: the provided PDF is truncated
The PDF "NFL Big Data Bowl 2027 _ Kaggle.pdf" is a 1-page browser print (dated 1/12/26) that ends mid-sentence inside the Description. It contains ONLY the Overview and the first ~3 paragraphs of the Description. The sections listed in its Table of Contents (Timeline, Submission Requirements, Evaluation, Tracks and Awards, Judges) are NOT in the file. A WebFetch of the Kaggle URL returned only the page title (JS-rendered). So rubric weights, word limit, figure limits, notebook/video rules, and tracks are UNKNOWN from our materials. The user must paste or re-print the full Overview, Rules and Writeups pages (print with the Description expanded). Do not assume the rubric from prior Big Data Bowls without confirming (historically: ~2,000-word writeup, Kaggle notebook, judged on football score/innovation/accuracy/presentation, with Undergraduate/Student tracks in some years; unverified for 2027).

### Verbatim facts available
- Host/format: "The National Football League · Featured Hackathon". Prize: "$100,000. Does not award Points or Medals".
- Subtitle: "Uncover non-obvious linkages between Combine sensor tracking and regular-season NFL game performance".
- Deadline: "Your submission is due by Jan 6, 2027 at 5:59 PM CST." (today is 2026-12-01, so ~5 weeks left). Submission is a Kaggle "writeup" ("You haven't created a writeup yet"). Identity verification required: "To submit to this competition, you'll need to verify your identity."
- Participation at time of print: 14,093 entrants, 877 participants, 842 teams, 842 submissions.
- Task statement: "You are challenged to build an analytical framework that uncovers non-obvious, actionable linkages between 10 Hz Combine sensor tracking data and future regular-season NFL game performance. Your submission should look beyond conventional scouting wisdom and identifying novel signals that help coaches and evaluators identify hidden talent, avoid costly draft busts, and design position-specific player development protocols."
- Theme: "2027 Theme: Combine to NFL Performance". "For decades, player evaluation at the Combine has relied on standardized stopwatch timings and physical testing numbers, such as the 40-yard dash, short shuttle, 3-cone drill, and vertical jump. While these numbers provide a baseline measure of straight-line speed and explosiveness, player tracking sensors worn during workouts now capture the full details of how athletes move throughout each drill."
- "The 2027 Big Data Bowl provides player tracking data from the NFL Scouting Combine alongside regular-season NFL game tracking data. The goal of this year's competition is to better understand how player movement during Combine drills translates to performance on the field during the NFL regular season."
- Suggested approach (text cut off): "In this competition, participants are tasked with analyzing prospect movement in a way that is actionable to and accessible to coaches, scouts, and front offices. This could include creating a new metric or comparing movement traits across position groups As is often..." (truncated).

### Implied organizer wants (from the visible text only)
- "Non-obvious" and "beyond conventional scouting wisdom" (so 40-time to production correlations are the baseline, not the contribution).
- "Actionable" and "accessible" to coaches/scouts/front offices (communication matters; a new metric or cross-position comparison of movement traits is explicitly suggested).
- Three named use cases: (1) find hidden talent, (2) avoid draft busts, (3) position-specific development protocols.
- Uses 10 Hz tracking (x, y, s, a, dis, dir) for the full trajectory within drills, not just stopwatch times.
- Explicit discouragements: none visible beyond "look beyond conventional scouting wisdom". Remaining rules unknown.

### Data present locally (for context, in /nfl-big-data-bowl-2027)
combine_results.csv (draft_year, nfl_id, combine_position, height, weight, hand_size, arm_length, wing_span, ten_yd_split, forty, vertical, broad_jump, three_cone, short_shuttle, bench_reps, ngs_athleticism_score, ngs_college_production_score, ngs_final_score); combine_tracking.csv (draft_year, event_id, nfl_id, entity_type, time, drill_type, drill_name, attempt, x, y, s, a, dis, dir; drill names like OL_PULL_DRILL_FOLD_BLOCK_RIGHT); game_tracking_2023/24/25; games; players (position, college, draft round/pick); player_play (EPA, coverage, formation, etc.); player_career_successes (career snaps, games, All-Pro, Pro Bowl). Note: draft classes 2023-2025 only means very short careers, so outcomes are snaps/starts/early production, not careers.

---

## B) The four papers

### 1. Chu, Reyers, Thomson, Wu (2019). "Route Identification in the National Football League." arXiv:1908.02423v1 [stat.AP], Simon Fraser University. (Big Data Bowl 2019 entry; NOT a Combine paper.)
- Question: automatically label receiver routes from tracking data.
- Data: BDB 2019 Next Gen Stats (Zebra RFID, 10 Hz x,y). 6,963 passing plays, 33,967 to 34,698 routes (WR/TE/RB/FB), ~1.44M measurements, ~42 points/route.
- Method: standardize to line of scrimmage and play direction, flip to a common side, cut at snap-to-end. Each route is a Bezier curve (Bernstein basis, control points = regression coefficients; handles variable duration). Gaussian-mixture model-based curve clustering fit by EM, K=30 initialized with k-means on the final point, 4 EM iterations (about 2.1 hours on 8 CPUs, 52 GB), merged by a former college coach into 12 route types.
- Findings: no quantitative accuracy (no ground truth routes); validated by plausibility (route mix by position). Known failure: comeback vs. go look the same in position-only curves; authors suggest clustering on derivatives (velocity, acceleration). Proposed route-over-expectation, targets over expectation, air yards over expectation.
- Limits: no ground truth, only positions (no s/a/dir), K chosen ad hoc.
- Relevance to us: a template for functional/curve representation of variable-length trajectories (Bezier/Bernstein basis, curve clustering, time normalization). Directly transferable to drill trajectories (e.g., 3-cone, shuttle, position drills) to turn x,y,t into low-dimensional "movement shape" features; also shows the BDB culture (interpretable labels + football validation).

### 2. Teramoto, Cross, Willick (2016). "Predictive Value of National Football League Scouting Combine on Future Performance of Running Backs and Wide Receivers." J Strength Cond Res 30(5):1379-1390.
- Question: do Combine measures predict NFL performance of RBs and WRs beyond correlations?
- Data: 2000-09 Combine, RB N=276, WR N=447; outcomes from Pro-Football-Reference through 2013: rushing yards per attempt (Y/A) for RBs and receiving yards per reception (Y/R) for WRs, for first 3 years and career. Heavy missingness (e.g., shuttle/3-cone ~146-149 of 276 RBs; WR bench only 60 of 447). Final regression N = 81-82 (RB), 163 (WR).
- Method: Pearson screening (|r| >= 0.10), then multiple linear regression with covariates games played (#G), draft position, height, weight; PCA (varimax) for construct validity.
- Key results:
  - Bivariate RB: first-3-yr Y/A correlated with 3-cone r = -0.207 (largest), 40 = -0.119, 20 = -0.100, 10 = -0.105, BP -0.085; career: cone -0.231, BP -0.143. WR: Y/R with VJ r = 0.246 (3 yr), 0.253 (career); BJ 0.114/0.146; 40 -0.128/-0.113; BP 0.181/0.136; height 0.150/0.194; shuttle and cone about 0 (-0.02).
  - RB regression (10-yd split, cone, HT, WT, #G, draft): 3-yr R2 = 0.324 (adj 0.269); career R2 = 0.496 (adj 0.455). 10-yd split the only significant Combine predictor (3-yr beta -0.325, p = 0.002, sr2 = 0.092; career beta -0.407, p < 0.001, sr2 = 0.145; about -5 Y/A per second of 10-yd time). 3-cone was NOT significant once 10-yd entered (p = 0.65 / 0.25) despite top bivariate r. #G was also a strong covariate (sr2 0.12-0.19); draft position not significant.
  - WR regression (VJ, BJ, HT, WT, #G, draft): R2 = 0.315 (adj 0.289) for both horizons. Vertical jump significant (beta 0.30, p = 0.001, sr2 = 0.054; career beta 0.25, p = 0.004, sr2 = 0.037); height the strongest (beta 0.49-0.53, sr2 0.125-0.145); weight negative (beta -0.28 to -0.33). Broad jump not significant. Draft position not significant.
  - PCA: 4 factors (speed: 40/20/10; lower-body power: VJ/BJ; quickness/agility: shuttle/cone; upper strength: BP), loadings about 0.8-0.99.
- Conclusions: Combine explains "less than half" of the variance; teams "need to be cautious". Prior study (Kuzmits and Adams 2008) found almost nothing.
- Limitations (authors): missing data, Y/A and Y/R are poor and context-dependent measures (offensive line/QB quality, usage), only RB/WR, no position drills, no medical/injury; they suggest canonical correlation with multiple outcomes. Our added critique: tiny N after listwise deletion, R2 mostly from #G, survivorship (only players who stay in the league have stats), no out-of-sample test, no multiple-comparison control, per-play efficiency outcome is noisy and also rewards role.

### 3. Dos'Santos, Thomas, Comfort, Jones (2018). "Comparison of Change of Direction Speed Performance and Asymmetries between Team-Sport Athletes: Application of Change of Direction Deficit." Sports 6(4):174. (Not NFL; methodological.)
- Question: size of directional asymmetry in 180-degree turning across sports; relation of linear speed, 505 time and COD deficit.
- Data: 115 athletes (56 male, 59 female; cricket, soccer, netball, basketball); 505 test (10 m flying approach, 5 m in, 180 turn, 5 m out) both directions plus 10 m sprint; ICCs 0.757-0.987.
- Method: COD deficit = 505 time minus 10 m sprint time (isolates turning ability from linear speed); dominant (D) vs non-dominant (ND) direction comparison; ANOVA, Hedges g, Spearman.
- Key findings: all sports show directional dominance; 505 asymmetry only -3.5 +/- 2.9% (g = -0.5 to -0.74) but COD deficit asymmetry -18.9 +/- 18.7% (range by sport 11.0% to 28.4%; g = -0.62 to -0.96; overall difference g = 1.15). 68/51/38/21/9 of 115 athletes had >10/15/20/30/50% asymmetry; 66% faster from right limb. Typical values: 10 m sprint 1.85-2.14 s; 505 about 2.37-2.72 s; COD deficit about 0.44-0.66 s. 505 time vs 10 m sprint: large correlation; COD deficit vs 10 m sprint: trivial (rho <= -0.094, p >= 0.32); 505 vs deficit rho = 0.63-0.64.
- Limits: not football, non-elite, 180-degree pre-planned only, no kinetics.
- Relevance: completion time is confounded by linear speed ("only 31% of the time during the 505 is spent actually changing direction"), so any shuttle/3-cone time inherits 10-yd speed (Teramoto's 3-cone vs 10-yd result is consistent with this). Gives a recipe for features that decouple turning from speed (deficit = shuttle minus 10-yd split, scaled by approach speed) and for left/right asymmetry features, both computable from tracking.

### 4. Dos'Santos, Thomas, McBurnie, Comfort, Jones (2021). "Change of Direction Speed and Technique Modification Training Improves 180 Degree Turning Performance, Kinetics, and Kinematics." Sports 9(6):73.
- Question: does 6 weeks of COD speed plus technique-modification coaching improve 180-degree turn time and mechanics; which mechanics explain gains.
- Data: non-randomized controlled, 13 intervention (IG) vs 12 control (CG) male multidirectional athletes; modified 505 with 3D motion capture and force plates.
- Method: two-way mixed ANOVA, Hedges g, individual responses vs smallest worthwhile change, correlations of changes.
- Findings: IG completion time 2.712 -> 2.616 s (-0.096 s, about -3.5%; g = -0.84; group x time p = 0.029; interaction g = -0.90); GCT 0.484 -> 0.456 s; all 13 IG improved or held in time (12 positive, 1 none, 0 negative). Mean horizontal propulsive force up (g = -1.21 vs CG, p = 0.005); more horizontal braking/propulsive force orientation; more pelvic rotation; deeper penultimate-foot-contact hip flexion and larger velocity reduction at penultimate contact. Gains associated with these (r or rho 0.53-0.85). Approach and exit velocity did not significantly change. 15% and 23% negative responders for GCT and exit velocity.
- Limits: small N, non-randomized, 6 weeks, only a pre-planned right-limb 180 turn, no retention test. Notes that Combine-type COD tests (505, pro-agility) are used for talent ID.
- Relevance: gives the biomechanical vocabulary for what to extract from 10 Hz tracking: deceleration profile before the plant (penultimate-step braking), speed loss at the turn, re-acceleration/exit velocity, ground contact proxies, rotation. Also supports the "player development protocol" use case: these traits are coachable (about 3-4% in 6 weeks), so a tracking-derived trait that is trainable is more actionable than a fixed one.

---

## Synthesis

### What is already "known" (our work must go beyond it)
1. Linear speed is the one robust Combine signal for RBs: 10-yd split predicts career Y/A (sr2 0.09-0.15). Everything else is weak: the 3-cone, shuttle, and bench add nothing after controlling for the 10-yd split.
2. For WRs, vertical jump and especially height (and lower weight) predict Y/R; speed drills barely matter (40: r about -0.12). Shuttle and cone about zero.
3. Overall Combine explains at most about 25-45% of variance, with a large share coming from games played (opportunity) not athletics; draft position adds nothing there. Earlier work found nothing at all (Kuzmits and Adams).
4. Combine drills cluster into 4 constructs (speed, lower-body power, agility, upper strength), so the scalar tests are heavily redundant (40/20/10 r about 0.8-0.9; BJ/VJ related; shuttle-3cone r 0.42).
5. COD time = linear speed + turning; the "turn" part is the minor portion and is asymmetric by direction (about 11-28% asymmetry in deficit, much larger than the 2-5% seen in raw time). Turning ability is also trainable (about 3-4% in 6 weeks).
6. Trajectories of variable length can be summarized with curve/functional methods (Bezier plus mixture models).

### Baselines we must beat
- RB: Y/A model with draft position, games, height, weight, 10-yd split: R2 0.32 (3-yr) / 0.50 (career); adj R2 0.27 / 0.46. 10-yd split alone sr2 0.09-0.15. Bivariate best: 3-cone r = -0.21 to -0.23.
- WR: Y/R with VJ, BJ, HT, WT, games, draft: R2 0.315 (adj 0.29); VJ bivariate r about 0.25; height beta about 0.5.
- Generic baseline: scalar Combine numbers (40, 10-yd, vertical, broad, cone, shuttle, bench, height, weight) plus draft pick/round. Any claim of a "novel signal" should be shown as incremental value over this set (nested model, out-of-sample / cross-validated, ideally grouped by draft year), also versus the provided ngs_athleticism_score. Note the baselines are in-sample and tiny-N, so a proper out-of-sample comparison is a likely easy win for rigor but also means our effect sizes will be small; expect honest R2 of single digits to low tens of percent.

### Gaps tracking data can fill
- Other positions (OL, DL, LB, DB, TE, QB): Teramoto only studied RB/WR; the 2027 data allows position-specific drills (e.g., OL pull/fold block) and defensive positions.
- Within-drill dynamics instead of one stopwatch number: acceleration profile (time to top speed, peak speed, speed maintenance), deceleration/braking before the plant, speed loss and re-acceleration at cuts, path efficiency/curvature, turn radius, left/right asymmetry, attempt-to-attempt consistency, fatigue across attempts. These separate "linear speed" from "agility", the confound that makes 3-cone and shuttle look useless.
- Better outcomes than Y/A and Y/R: game tracking gives role-adjusted, play-level metrics (separation, burst, speed at catch, pressure win, tackling, coverage), EPA, snaps/starts, All-Pro/Pro Bowl; controlling usage and context (route type, coverage) that Teramoto flagged as a limitation.
- Better modeling: the multi-output idea they propose (canonical correlation / multi-outcome), functional data analysis (Chu et al.), missing-data handling (many prospects skip drills), hierarchical shrinkage by position, grouped cross-validation by draft year.
- Matching drill movements to in-game movements (e.g., drill-derived deceleration vs in-game max decel; combine top speed vs in-game top speed; cone-drill turning vs in-game cuts), which tests "how movement translates" directly as the prompt states.
- Actionability: identifying trainable traits (paper 4) and bust risks (athletic traits mismatching draft capital).

### Caveats for our own work
- Only 2023-2025 draft classes in the data: short careers, selection by who plays (survivorship), roughly 250-300 players per class; limited power. Guard against leakage via draft position and games played (Teramoto's #G dominated).
- Many players skip drills; missingness is informative.
- Report effect sizes with uncertainty; avoid p-hacking over many tracking features.
