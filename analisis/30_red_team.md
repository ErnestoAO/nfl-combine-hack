# 30 — Red team: verify the headline, attack every line, pick one

Scripts (all `python3 -I`): `/private/tmp/claude-501/-Users-santiagofernandezdelcastillo-Downloads-NFL-DATA-BOWL/ace459c2-8773-4865-8a24-483610d2eef2/scratchpad/redteam/`
`r0_sensor.py` (sensor/smoothing invariance), `r1_kin.py` (identical kinematics from x,y for both domains), `r2_verify.py` (+`r2_out.txt`), `r3_more.py` (+`r3_out.txt`), `r4_sep.py` (+`r4_out.txt`).
Sample: players with Combine tracking and ≥50 REG game plays (n = 337: WR 70, DB 79, DL 88, OL 77, TE 23). Game window: snap to snap + 8 s. CIs are Wilson intervals for shares and player-bootstrap intervals (1,000–2,000 resamples) for Spearman ρ.

---

## TL;DR

1. **The headline "95–97% of players brake harder in games than in any Combine drill" is a measurement artifact. Do not publish it.** I reproduced it (92% [89, 95], WR 99%, DB 100%). It comes from comparing the **frame-level p95** of deceleration. The Combine pool is mostly straight-line and low-demand frames (40-yd dash, gauntlet, go routes), which dilutes its p95, while the game pool is dense with braking. When we compare like with like (per-play peak vs per-attempt peak, the same filter, contact frames removed), **only 0.9% [0.3, 2.6]** of players brake harder in a typical hard game play (the p90 play) than in their best Combine rep. With the number of opportunities matched (max over k random clean plays, k = his number of Combine attempts, median 10), the probability is **9.5%**. Games exceed the Combine only in (a) the raw maximum over hundreds of plays, a pure extreme-value effect that contact/glitch frames inflate further (WR median game max 18.4 yd/s² with all frames vs 8.8 clean), and (b) **braking from ≥7 yd/s**, a regime the Combine samples for just 137 of 510 players. **(b) is the real, smaller and true finding.**
2. **"Combine braking doesn't predict game braking" survives, within position.** WR ρ = −0.03, DB −0.04, OL −0.19, DL +0.39 (but +0.08 once weight is controlled). The pooled ρ of 0.40 falls to **0.05** after controlling for weight and position. The cause is not that games exceed the Combine. Combine braking is a single-rep, low-reliability measure (parallel forms ρ = 0.28–0.41; game side SB = 0.88).
3. **Top speed transfers, but mostly what the stopwatch already gives.** Within-position ρ: WR 0.64 [0.47, 0.75], DL 0.63 [0.47, 0.74], DB 0.21 [−0.05, 0.44], OL 0.14. Beyond forty + weight, the tracked max adds something **only for WR**: partial 0.36 [0.10, 0.55], n = 64. DB/DL/OL/TE ≈ 0.
4. **Nothing Combine-side predicts WR separation** beyond weight in this n (|r| ≤ 0.16 for speed and utilisation, in every route family). One post-hoc hit (Combine max braking → vertical-route separation | weight, r = 0.29 [0.10, 0.48]) is 1 of 36 tests. Treat it as noise until it is replicated.
5. Recommendation: **one line, a same-units validity audit ("What the Combine actually measures")**. It merges the *corrected* E with T, has a narrow performance leg, and has a weekly monitoring output. Details in §4.

---

## 1. Verification of the central claim

### 1a. Are Combine and game `s`/`a` produced the same way? **No.** (`r0_sensor.py`)
| check | Combine | Game |
|---|---|---|
| `s` vs central-difference speed from x,y: corr (lag 0) | **0.9994** | 0.981 |
| `s` values with >2 decimals | 78% (derived/averaged) | 0% (rounded) |
| `dis` vs step length from x,y (median abs diff) | **0.21 yd** (not a step distance) | 0.003 yd |
| high-frequency jitter (SD of 2nd diff of position-speed) | 0.17 | **0.56** (3.4× noisier) |
| vendor `a`: p99 / max | 7.4 / 10.7 | 5.2 / 13.5 (spikes to 33.8 in full data) |
| SD of 2nd diff of vendor `s` | 0.092 | 0.081 (game `s` is filtered; Combine `s` ≈ raw central difference) |

Implication: any feature built from vendor `s`/`a`/`dis` compares two different pipelines. Every crowd entry that takes `a` or Δ`s` from both files inherits this. **Fix used below:** recompute everything from x,y with one Savitzky–Golay filter (window 7, poly 2; robustness window 11), signed longitudinal accel a_lon = v·a/|v|, plus a sustained metric **d05** (speed lost over 0.5 s / 0.5). Because game positions are noisier, the identical filter *inflates* game accelerations if anything, so it biases toward the original claim. The claim still collapses.

### 1b. The claim under progressively fairer comparisons (n = 337; `r2_out.txt` §B)
| comparison | share game > Combine [95% CI] | median game / Combine (yd/s²) |
|---|---|---|
| env.py replication: frame p95 of vendor decel, s≥3 | **0.92 [0.89, 0.95]** (WR .99, DB 1.00, OL .95, DL .76) | 3.25 / 2.04 |
| same, identical SG7 pipeline | 0.90 [0.86, 0.93] | 3.25 / 2.17 |
| game **MAX** play-peak (all frames) vs Combine max of any drill | 0.76 [0.71, 0.80] | 9.43 / 7.32 |
| game **p90** play-peak (all post-snap) vs Combine max | 0.047 [0.029, 0.076] | 5.56 / 7.32 |
| game p90 play-peak, **clean** (≥1 s before contact/catch/tackle/OOB events) | **0.009 [0.003, 0.026]** | 4.09 / 7.32 |
| same, SG11 / sustained d05 / d05-SG11 / vendor `s` | 0.009 / 0.009 / 0.009 / 0.006 | — |
| game MAX clean d05 vs Combine max d05 | 0.54 [0.48, 0.59] (DB .82, WR .80, DL .27, OL .27) | 6.56 / 6.44 |
| **opportunity-matched**: P(max of k random clean plays > Combine max), k = n Combine attempts (median 10) | **0.095** (WR .23, DB .15, TE .11, DL .02, OL .01) | — |

Glitches: frames with a_lon < −11 yd/s² (≈ −10 m/s², about the human ceiling) are 0.006% of game frames and 0% of Combine frames. For sustained d05 > 11: 0 in both. The all-window game maxima are inflated by contact. The WR median player-max is 18.4 yd/s² with all frames vs 8.8 clean, and the DB median is 13.7 vs 8.7. OL/DL engagement contact is **not** flagged by any event, so their "clean" windows still contain blocking collisions (caveat).

### 1c. Same-speed-band comparison (d05 by entry speed; clean windows; `r2_out.txt` §D)
| entry-speed band | share of players whose game p90 > Combine max in band | n | Combine max / game p90 (median) | ρ |
|---|---|---|---|---|
| 3–5 yd/s | 0.02 [0.01, 0.05] | 336 | 6.31 / 3.75 | 0.33 |
| 5–7 yd/s | 0.22 [0.18, 0.28] | 273 | 5.76 / 3.77 | 0.48 |
| **≥7 yd/s** | **0.37 [0.30, 0.44]** | 167 | 4.04 / 3.40 | 0.36 |
Only **137/510** players have *any* Combine braking event (d05 > 4) that starts ≥7 yd/s (WR route drills 163 attempts, DB 32, TE 8, DL 6). **The defensible coverage-gap claim: "the Combine almost never asks anyone except WRs to stop from speed".**

### 1d. Which drills actually ask for braking? (median per-attempt peak d05, yd/s²; `r2_out.txt` §A)
Short shuttle 6.95 (entry only 5.5 yd/s), DL front-start wave 6.34, WR curl 6.34, comeback 6.10, TE hook 6.08, slot strike 5.92, DB Teryl Austin 2 5.52, 3-cone 4.87, OL mirror 4.56. Near zero: 40-yd (−0.07), slant, pulls, DL pass-rush, DB line drill, gauntlets, go/post-corner (1.4–2.1), and DB 90° break-to-ball 1.01. Several "COD" drills do not elicit braking at all. **Every COD-lane competitor treating gauntlet/W-drill/90°-break as a braking measure is measuring something else.**

### 1e. Transfer with the identical pipeline (Spearman [boot 95% CI])
**Top speed** (40 max from x,y → game p95 of per-play max speed): ALL 0.85 [0.81, 0.87] (driven by position); WR 0.64 [0.47, 0.75] n=64; DL 0.63 [0.47, 0.74] n=70; DB 0.21 [−0.05, 0.44] n=68; OL 0.14 [−0.11, 0.37] n=63; TE 0.41 [−0.13, 0.77] n=20. Utilisation (game p95 / 40 max): WR 0.82 (IQR 0.80–0.83, **almost no between-player variance**), DB 0.75, DL 0.67, OL 0.56. A game max above the 40 max occurs for 4% of players. The ceiling claim holds.
**Braking** (Combine max d05, any drill → game p90 clean d05): ALL 0.40 [0.30, 0.48] → partial|weight 0.25 → partial|weight + position **0.05**. Within position: WR −0.03 [−0.28, 0.23], DB −0.04 [−0.25, 0.18], DL 0.39 [0.21, 0.55], OL −0.19 [−0.40, 0.01], TE 0.43 [0.00, 0.73] n=23. Drill-specific: shuttle pooled 0.56 → partial|weight 0.07; DL wave 0.42 → 0.08|weight; WR curl 0.13 [−0.12, 0.36]; comeback 0.03; DB Teryl Austin 2 0.04; OL mirror −0.02. Weight vs game braking ρ = −0.73. **Game braking is mostly mass and role.**
**Reliability:** game braking odd/even games SB 0.88 (n=328); game top speed SB 0.98; Combine 40 max attempt 1 vs 2 r = 0.99 (n=375); Combine braking parallel forms: shuttle vs 3-cone 0.41 (pooled, n=121), curl vs comeback 0.31 (n=98), post-corner vs slant 0.28, DB 90°-break vs W-drill −0.01. Attenuation ceiling for braking ≈ √(0.3–0.4 × 0.88) ≈ 0.5–0.6, so n ≈ 70 can detect only true within-position effects ≳ 0.5.

**Bottom line of §1.** Keep "braking doesn't transfer within position (and the Combine braking measure is unreliable)". Drop "players brake harder in games". Replace it with "the Combine barely samples high-speed stops". Also report the pipeline mismatch: it is a useful, verifiable warning for the judges (tracking-vendor people are on the panel).

---

## 2. Attack on each candidate

| line | fatal flaws / confounds | power | uniqueness | weekly use | verdict |
|---|---|---|---|---|---|
| **E** capacity envelope (can-do vs do-do) | Headline artifact (§1). Utilisation for top speed has IQR 0.80–0.83 in WR: no trait variance to exploit. Braking "utilisation" is dominated by mass/role (weight ρ −0.73). Lateral envelope needs curvature from 10 Hz centroids (noisy). Speed→separation null (r 0.01 \| weight). | Transfer tests: fine for speed (n 64–70, rel ≈ 1); braking ceiling ~0.5. | High: same-units measurement is rare. | Moderate: per-player game envelope vs Combine baseline is a monitoring tool. | **KEEP, re-scoped** as a validity audit with corrected claims. |
| **G** Ghost Lap | The personalised envelope adds nothing over a generic one (within-WR braking transfer −0.03), so "his own ghost" ≈ the position ghost. Time lost vs ghost = deliberate tempo, route design and QB timing, not skill. Separation is phase-confounded (time-to-throw). Curvature at breaks is noisy. Biggest build of all lines. | Separation residual SB 0.63 (n=69). The deficit→separation path has untested reliability. | High, but the 2026 winner did "ghosts". | Coaching-interesting, but not an obvious decision. | **KILL** (at most one illustrative figure). |
| **S** Same Route, Two Fields | Combine route-drill braking: reliability 0.28–0.31, curl→game braking 0.13, comeback 0.03. The P1 pilot was null. Per-family separation needs ≥10 routes, leaving 41–63 WRs per family. The diagonal-minus-off-diagonal contrast needs differences > 0.4 to show. Every family separation ~ Combine test here is null (r4). | ≈ none. | High. | Good story, no signal. | **KILL**. Mention as a pre-registered null at most. |
| **T** tracked 40 > stopwatch | True **only for WR** (partial \| forty+weight 0.36 [0.10, 0.55], n=64). DB/DL/OL/TE ≈ 0. NGS already publishes Combine top speed, so it is not novel to judges. Game top speed is not "performance" (separation null). | OK for WR. | Low. | Low. | **KEEP only as a supporting result** inside the audit. |
| **D** DL get-off over expected | Get-off is ~70% mass. Combine *tracking* adds nothing given weight (pilot partial −0.05 to −0.12). The only residual signal (forty \| weight 0.31) is a stopwatch, not tracking, which is a pass/fail risk ("must link Combine **tracking**"). The most crowded lane. | get_off SB 0.96, n 66–82. | Low. | High in principle (a weekly get-off metric), but not novel. | **KILL as main**. The DL section of the audit can use get-off as its outcome. |
| User 1 portable signature | Null pilot. Rich representations explode the variance at n 40–100. | None. | — | — | **KILL machinery**. The question lives on in the audit. |
| User 2 maneuver ghosts | No opponent to validate against; conditioning has no signal. | None. | Derivative. | — | **KILL**. |
| User 3 talent × system | Every Combine-feature × route-family separation test null (r4: 30 tests, all CIs include 0 except one post-hoc). | Low. | Medium. | Medium. | **KILL** (allocation scenarios read as causal). |

Common confounds every line must handle: (i) **position/mass**: pooled correlations are inflated (top speed 0.85 pooled vs 0.21–0.64 within; braking 0.40 → 0.05); (ii) **role/selection into snaps**: who plays, slot vs outside, route mix, man/zone; (iii) **class/exposure**: the 2025 class has ~1 season; (iv) **pipeline mismatch** (§1a); (v) **multiplicity**: ~36 WR-separation tests run in r4 → expect ~2 "hits" by chance.

---

## 3. Uniqueness vs the crowd

The crowd will (a) correlate COD/decel drill features with separation, and (b) correlate get-off/first step with pressure, mostly from vendor `s`/`a`. Our differentiator is not a new outcome. It is the demonstration that, with one pipeline, **most Combine COD drills do not elicit braking, Combine braking is not reliable at one rep, and the naive pipeline manufactures a "games exceed the Combine" effect**. Plus a concrete regime-coverage map and drill recommendations. Tracking-vendor and team analysts judge DS (30%) and are the audience most likely to value a validity result if it ends in usable tools.

---

## 4. Recommendation: one line

**Title (working):** *"What the Combine Actually Measures: a same-units audit of Combine tracking against NFL game demands"* (E corrected + T + coverage gap; DL get-off and WR separation as outcome legs).

**Crisp question.** When Combine and game movement are measured identically, which Combine-tracked capacities (top speed, acceleration, braking) predict the *same* capacity on Sundays beyond the stopwatch and the scale, and which game demands does the Combine never test?

**Primary hypothesis (pre-registered).** Within position, a Combine-tracked capacity transfers to its game counterpart (partial ρ | weight + traditional time > 0) **only when the drill elicits the game regime** (entry-speed band coverage). Prediction: top speed transfers (WR, DL), braking does not (all positions), and high-speed braking (≥7 yd/s) is the main uncovered regime.

**Primary metric (fixed now).** Within-position partial Spearman ρ (controls: weight + forty/10-yd) between the Combine capacity and the game capacity (game = p90 of per-play clean peaks, identical SG7 pipeline from x,y). Report it with a player-bootstrap CI and a disattenuated value (game odd/even SB; Combine parallel forms). There are 3 capacities × 4 positions (WR, DB, DL, OL), Holm-corrected. Secondary/outcome leg (also fixed): WR separation residual (route × man/zone), DL `player_get_off` (plus pressure if verified), OL `pressure_allowed`. Ablation: traditional → + tracked capacities, player-grouped CV.

**Minimal analyses (5).**
1. Pipeline invariance and artifact demo: vendor vs x,y-derived; frame-p95 vs per-play-peak vs opportunity-matched (§1a–b).
2. Regime coverage: the speed × a_lon density of game frames per position vs the region any Combine drill samples, plus a per-drill elicitation table (§1c–d).
3. Transfer ladder (primary): within-position partial ρ with reliability ceilings (§1e).
4. Performance leg: does adding tracked capacities improve the out-of-sample prediction of the position outcome beyond traditional + weight? Expect null except possibly WR top speed. Report the CI bound.
5. Weekly tool: the expected game envelope from the Combine (top speed: game p95 ≈ 0.82 × 40 max for WR, tight IQR), with week-by-week player residuals as a monitoring flag (fatigue/injury/usage). Check the residual reliability by week.

**If null on the performance leg.** Claim: "Beyond the stopwatch and the scale, Combine tracking carries reliable, transferable information only for WR top speed. Combine braking/COD drills, as run (one rep, low entry speed), do not measure game braking (ρ ≈ 0 within position, with CIs ruling out ρ > ~0.25–0.3), and the regime where games demand braking that the Combine rarely tests is ≥7 yd/s. Recommendation: two reps and a sprint-to-stop drill from ≥7 yd/s, and teams should not use single-rep COD tracking features for evaluation." That is a usable result, not a shrug.

**Figures (≤8).**
1. "How a pipeline manufactures a finding": three bars (frame-p95 92% → per-play p90 0.9% → opportunity-matched 9.5%).
2. Regime-coverage map: game speed × decel density per position, Combine-sampled region outlined, ≥7 yd/s braking hatched.
3. Drill elicitation chart: per-drill median peak braking vs entry speed (which "COD" drills don't brake).
4. Transfer ladder forest plot: capacity × position, raw / partial / disattenuated with CIs.
5. Reliability panel: game SB vs Combine parallel forms (why braking can't transfer at one rep).
6. WR: tracked 40 top speed vs forty residual → game top speed (the one positive "tracking beats stopwatch" result).
7. Performance ablation forest (WR separation, DL get-off, OL pressure).
8. Player monitoring card: weekly game top speed and high-speed braking vs the Combine-derived expectation band.

**Week-1 gates.** (a) Verify the pressure/`time_to_pressure` semantics for DL/OL. (b) Re-run §1b with the window snap → pass_forward for WR and the pre-engagement first 1 s for OL/DL (engagement contact is unflagged). (c) Confirm that the weekly top-speed residual has week-to-week reliability ≥ 0.5. If (c) fails, drop figure 8 and the weekly claim weakens. Say so.

**Honest risk.** This is a validity/audit paper with mostly null performance links. It wins on DS rigour and Viz, and only if the writing frames the nulls as decisions (what to stop using, what drill to add, what to monitor). The ceiling is lower on "wow" than a positive novel metric. But every positive novel metric we tested (S, G, T beyond WR, D beyond mass) failed on these data.
