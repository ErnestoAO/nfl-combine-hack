# 21 — Ideas through a cross-domain methods lens (movement science, ecology, robotics, neuroscience)

Lens: borrow a mechanism only if (i) every role maps to a concrete object in *our* data, (ii) it survives n ≈ 60–90 players per position, and (iii) it is testable with a falsification step that could actually fail. The audit (01) adds a binding constraint: **game tracking holds the player alone** (no opponent, no teammate, no ball). So the borrowed mechanism has to work on a single agent's own trajectory plus `player_play` labels and event timestamps.

Note on 04/05: several imports there assume WR–CB pairs (transfer entropy, pigeon delay-correlation, the braking parabola against a ball carrier). **The data cannot support them**, because the opposing player is never tracked. The surviving pieces are the single-agent ones: envelopes, registration, shrinkage, residualisation, learning curves.

---

## 0. A 30-minute first look (crude, but it changes the plan)

I wanted to know what transfers before ranking ideas, so I ran a quick check. Kinematics came from the raw columns. `a` is **unsigned** in both files (min 0), so I derived signed longitudinal acceleration `a_lon = Δs/Δt` and lateral acceleration `a_lat = s·Δdir/Δt` with central differences and no smoothing. Game window: ball_snap to snap+4 s, REG 2024–25, players with ≥50 plays. Combine: all PLAYER rows. Script: `/private/tmp/claude-501/-Users-santiagofernandezdelcastillo-Downloads-NFL-DATA-BOWL/ace459c2-8773-4865-8a24-483610d2eef2/scratchpad/env.py` (+`env2.py`).

| capacity (per player) | WR r (Combine→game), n | DB r, n | game used / Combine max (median) | game split-half reliability (Spearman-Brown, n=141 WR+DB) |
|---|---|---|---|---|
| top speed (40 max s → game p99.5 s) | **0.58** (61) | 0.27 (65) | WR 9.1/11.2 = 82%; DB 74%; **0%** of players exceed their 40 max | 0.91 |
| braking (p99 decel in drills → game p95 decel at s≥3) | **0.03** (66) | −0.12 (76) | game p95 > Combine p95 for 95–97% of players | 0.84 |
| lateral accel at speed (p99 \|a_lat\|, s≥5) | 0.30 (66) | 0.04 (76) | 78–80% | 0.85 |
| standing-start accel (40 p95 → game p95 at s<4) | −0.11 (61) | 0.13 (65) | ≈100% WR | — |

Reading (provisional, uncontrolled for route mix/role, no smoothing, Combine reliability not yet measured):
1. **Game kinematic envelopes are stable individual traits** (split-half 0.84–0.91). The game side is not the noise problem.
2. **Top speed is portable. The Combine is a true ceiling for it, and players use about 75–82% of it.**
3. **Braking and turning, as the Combine currently samples them, barely transfer.** Players brake harder in games than in any drill. The Combine does not elicit maximal deceleration. That is a *measurement-coverage* failure, not necessarily a lack of a braking trait.
4. This bears directly on the crowded organizer lane ("COD/decel in drills → separation"). If drill decel does not even predict *game* decel, most of that lane is regressing outcomes on a trait that never left Indianapolis. **Showing that, and showing where the Combine does capture something, is a differentiated contribution.**

Caveats to resolve in week 1: Savitzky–Golay smoothing before derivatives; route-conditioned game envelopes (slot vs outside, route mix); Combine reliability from LEFT/RIGHT mirrored drills and 2-attempt 40s; **measurement invariance** (Combine and game `s` may be smoothed differently by vendor pipelines, so calibrate on a shared regime such as straight-line acceleration from standstill, where medians already agree for WR: 5.9 vs 5.8 yd/s²).

---

## 1. Verdicts on the user's three ideas

### Idea 1 — Portable signature → **MODIFY (keep question and the simple representation; replace the machinery and the test)**
- **Keep.** The question ("what part of how he moves survives?") is the right spine. Representation (a) (entry speed, speed loss in the turn, recovery time) and the **speed × turn-rate map** are also right. That map is a g-g-v diagram (see Idea A). Its *boundary* (what he *can* do) is more transferable and more interpretable than its *density* (what he *happened* to do in a drill).
- **Kill** wavelets/MotionMapper/NMF as the representation. Combine data are about 1 attempt per drill, about 900 frames per player across drills. A density over a learned embedding is dominated by drill design: everyone runs the same cones, so the "stereotypy" is imposed. The first look also shows the shared latent is largely **one axis (speed)**. At k ≈ 3, Procrustes is constrained regression, so it adds vocabulary without adding information.
- **Change the test from geometric to functional.** Plato's Key's lesson, the part of 04 worth keeping, is to use (i) a **re-identification test**: among same-position peers, does a player's Combine envelope retrieve his own game envelope (top-k rank vs a shuffled null, vs a 40+weight baseline)? and (ii) incremental prediction of a fixed outcome. Retrieval is a judge-friendly, falsifiable formulation of "signature".
- **Data reason:** speed transfers (r 0.58) and braking does not (r ≈ 0). A full "signature" will be speed in disguise unless the representation is split by physical capacity. Splitting by capacity *is* the finding.

### Idea 2 — Maneuver ghosts → **MODIFY HEAVILY (kill the generative simulator, keep the physics, move the ghost)**
- I disagree slightly with 20's KILL. The *physics* (a_lat = v²κ, speed-dependent braking/accel limits) is the best idea in the user's list. The flaw is the *generative* part: sampling trajectories from hierarchical distributions, fitted to about 100 one-attempt players, then validated against coverage we cannot see.
- **Fix:** make the ghost **the player himself, with his Combine-measured envelope, driven along the exact path he ran in the game**. That is motorsport lap-time simulation and robotics time-optimal path parameterisation (Idea B). It needs no opponent, no sampler and no new trajectory generation. It has a hard validation check: if the envelope is a true capacity, **the ghost can never be slower than the real player**.
- Also avoids the "2026 winner did ghosts" re-skin problem. This ghost is not a defender model. It is a capacity benchmark.

### Idea 3 — Talent × system → **MODIFY (pre-specified, one contrast; drop allocation scenarios)**
- Agree with 20: an open search over profile × 12 routes × features with 69 WRs is a forking-paths machine. Allocation scenarios read as causal, so drop them.
- **Re-specify the "profile" as envelope components** (top speed, braking, lateral-at-speed). Each route family has a physically predictable demand: GO stresses v_max, HITCH/COMEBACK stress braking, OUT/CORNER stress lateral-at-speed. One pre-registered matched-demand contrast then replaces the search. It is compatible with 20's "Same Route, Two Fields" matrix and gives that matrix a mechanism.

### On the shared protocol
Keep all of it. Add three things judges from teams will check. (1) **Reliability ceilings on both sides**: game split-half (done above, 0.84–0.91) and Combine parallel forms (LEFT/RIGHT post-corner, n = 70; two 40 attempts), with disattenuated correlations reported next to raw ones. (2) **Measurement-invariance calibration** between the Combine and game sensor pipelines, the sports version of the sim-to-real "sensor gap". (3) **Role conditioning before transfer tests**: compute game envelopes within route family / alignment, otherwise slot-vs-outside usage masquerades as capacity.

---

## 2. My three ideas

### Idea A — "Olympians or Boy Scouts?": the Combine capability envelope vs the game operating envelope

**Question.** For each player, which physical capacities measured at the Combine (top speed, acceleration, braking, turning at speed) set a ceiling on what he does on Sundays? How much of each ceiling does he actually use, and is it *having* capacity or *using* it that tracks performance?

**Borrowed mechanisms and exact analogs.**
- *Vehicle dynamics: the g-g-v diagram* (Milliken & Milliken, *Race Car Vehicle Dynamics*). A car's capability is the envelope of combined longitudinal × lateral acceleration at each speed, and a driver is judged by how much of the envelope he uses over a lap.
- *Ecomorphology: Arnold's (1983) paradigm* (morphology → performance capacity → ecological performance → fitness). The related "lab maximum vs performance in nature" literature includes Hertz, Huey & Garland 1988, *"Are reptiles Olympians or Boy Scouts?"*; Irschick 2003, *Measuring performance in nature*; and Husak 2006, *"Does survival depend on how fast you **can** run or how fast you **do** run?"*.
- *Sport science precedent* (keeps it sensible): the in-situ acceleration–speed profile from GPS match data (Morin et al. 2021, J Biomech).

| source domain | our data |
|---|---|
| morphology | height, weight, arm length, wingspan (combine_results, 100% complete) |
| lab maximal performance (racetrack) | Combine envelope: per speed band, high quantile of a_lon⁺, a_lon⁻, \|a_lat\| over all drills (40 for v_max/accel; route/DB/DL drills for braking and turning) |
| car's envelope polygon in g-g-v | the player's Combine g-g-v boundary |
| performance in nature / lap telemetry | game operating envelope from his own tracking, snap → pass_forward/tackle, **within route family / alignment** |
| "Olympian vs Boy Scout" | utilisation U = game envelope / Combine envelope, per capacity |
| fitness | stage outcomes (05's EPV lesson): WR route-level separation residual; DL get-off and pressure; OL pressure allowed |
| habitat the lab never samples | **game regions outside any Combine-sampled region** (e.g., hard braking above 6 yd/s) |

**Data (feasible per audit).** Combine: 40 (418 tracked), WR route drills + gauntlet (107), DB pedal/W/box (122), DL hoop/club (109–112), OL drills (120). Game: own tracking for WR 69 / DB ~70–79 / DL 88 / OL 77 with ≥50 REG plays. Outcomes: `separation_at_pass_forward` on *every* route (88% non-null), `player_get_off`, pressure fields, `pressure_allowed`. Context: `route_ran`, `lined_up_position`, man/zone, down/distance, time-to-throw from events.

**Method.**
1. Kinematics: Savitzky–Golay smoothing (window 5–7 frames), then signed a_lon and a_lat; mask heading below 1 yd/s.
2. Envelopes: per player and speed band (0–3, 3–6, 6–8, >8 yd/s), q95 of each capacity. Game envelopes are computed within route family and then averaged with fixed weights, so usage mix cannot fake capacity. Partial pooling (empirical Bayes) toward the position mean for players with few frames. This is Melville et al.'s rookie-shrinkage idea, applied to envelopes.
3. **Coverage map**: pool all game frames by position and mark the fraction lying outside every Combine envelope point. This is a direct answer to "what does the Combine not measure?". Useful for the NFL itself as organizer.
4. **Transfer** per capacity: disattenuated r (Combine envelope ↔ game envelope), plus a re-identification rank test against a shuffled null and a 40+weight baseline.
5. **Arnold path model** per position (low-dimensional SEM or two-stage regressions with grouped CV): measurables → Combine envelope → game envelope (or U) → outcome residual. Pre-registered primary: WR route-level separation residual from a context model `separation ~ route × depth-time + man/zone + alignment + cushion + (1|team-season)`. Ablation: context → +traditional (40, 10-yd, size, NGS athleticism) → +Combine envelope → +game utilisation.
6. Shrinkage and inference: player bootstrap, Combine↔NFL permutation null.

**Killer figure.** A **g-g diagram per speed band** (x = lateral accel, y = longitudinal accel). Shaded polygon = Combine envelope. Cloud/contour = game operating envelope. Red hatch = game regions the Combine never sampled. Two named WRs side by side: an "Olympian" (uses 95% of his envelope) and a "Boy Scout" (big envelope, uses 70%). Companion: a 4-bar "transfer ladder" (top speed transfers, braking does not), with disattenuated CIs.

**Falsification tests.**
- **Ceiling test.** If the Combine envelope is capacity, game frames should rarely exceed it, *after* the invariance calibration. Top speed already passes (0% exceed). Braking fails (95% exceed). That is a reportable, falsified claim: "the Combine does not measure braking capacity".
- **Construct check (escape behaviour).** Ecologists expect near-maximal use only when stakes demand it. GO routes and pursuit after the throw should show U(v_max) near 1, while HITCH stems should show lower values. If utilisation is flat across demand, the metric is noise.
- **Utilisation as a trait.** Split-half reliability of U must exceed about 0.6, otherwise drop it.
- **Outcome.** If "+Combine envelope" and "+utilisation" each leave held-out log-loss/RMSE unchanged (CI covers 0) against the traditional block, the performance link is null.

**Why unique.** Everyone else computes *drill features* and correlates them with *outcomes*. This measures the **same physical quantity on both sides** in the same units (yd/s² at a given speed), which no stopwatch can do. It turns "Combine vs game" into "capacity vs usage", a distinction ecologists have spent 40 years refining and that teams already intuit ("plays faster/slower than he timed"). It also uses game tracking where it is strongest: the player's own path.

**If null on outcomes.** The paper still delivers three hard, usable results. (1) A **transfer ladder**: which Combine capacities are real ceilings (speed) and which are not measured at all (braking). (2) A **coverage map** with a concrete recommendation: "add a maximal-decel drill such as a sprint-to-stop at 8 yd/s". (3) A per-player **utilisation tracker** for development and return-to-play, which is week-to-week usable. A null outcome link is itself informative: having it and using it may matter less than role, and the CI bounds how much.

---

### Idea B — "Ghost Lap": the player vs himself, on his own NFL route

**Question.** On the exact path a receiver ran on a given NFL route, how much slower was he than his own Combine-measured body allows, and *where* along the route (release, stem, break, exit) was the time lost? Does break-phase loss cost separation while stem-phase loss (deliberate tempo) does not?

**Borrowed mechanism and analog.** Quasi-steady-state **lap-time simulation** in motorsport, also called **time-optimal path parameterisation** in robotics (TOPP / TOPP-RA, Pham & Pham 2018). Given a fixed path and the vehicle's g-g-v envelope, a forward pass (accel-limited) and a backward pass (brake-limited) under a curvature speed cap v ≤ √(a_lat,max/κ) give the minimum-time speed profile. The driver's loss is actual time minus optimal time, per corner.
| motorsport / robotics | our data |
|---|---|
| track centreline | the WR's own smoothed game path, snap → pass_forward (spline, curvature κ(s)) |
| car g-g-v envelope | his Combine envelope from Idea A (shrunk) |
| optimal lap | ghost time on that path |
| sector/corner loss | per-phase deficit: release (0–1 s), stem, break (curvature peak ± 0.5 s), exit |
| driver skill | consistent deficit pattern across reps of a route family |

**Data.** WR (69 with ≥50 routes; 250 routes median), `route_ran`, `pass_forward` event for the endpoint, `separation_at_pass_forward`, context as in A. TE (24) as a small replication only.

**Method.** (1) Path smoothing and κ via penalised spline. (2) QSS ghost per route (vectorised, cheap). (3) Phase deficits Δ_phase = t_actual − t_ghost. (4) Mixed model: separation residual ~ Δ_release + Δ_stem + Δ_break + Δ_exit + (1|player) with route-family fixed effects. Pre-registered sign predictions: Δ_break negative, Δ_stem around zero or positive (tempo sells routes; this is a football-literate prediction, not a fitting choice). (5) Player-level: mean Δ_break (shrunk) as a "route efficiency" metric, then ablation as in A.

**Killer figure.** One route drawn on the field, coloured by **time lost vs his own ghost** (heat along the path), with the ghost's speed trace overlaid on the real one. Below it, a forest plot of separation per 0.1 s lost by phase.

**Falsification tests.** (i) **Physics validity**: the ghost must be faster than the real player on more than 95% of routes. Systematic violations mean the Combine envelope underestimates capacity. That ties back to A's braking result: use a game-informed envelope as a sensitivity arm and say so. (ii) **Placebo phase**: release-phase deficit on GO routes should not predict separation on in-breaking routes. (iii) Shuffle ghosts across players: if separation predictions do not degrade, the player-specific envelope adds nothing over a generic one. That would be the user's "generic vs Combine-tracking ghost" comparison done correctly.

**Why unique.** It is the user's ghost idea in a form that **needs no opponent and cannot be faked**. It speaks route-running language ("he gives back 0.12 s in every out-cut") and sits squarely in the organizer's WR-separation lane while doing something nobody else will do there.

**If null.** If deficits do not relate to separation, the honest reading is that WR separation in this data is dominated by coverage/QB timing, which we cannot see. The ghost still yields a development metric (time lost per phase vs own capacity) and a clean demonstration of where the Combine envelope is or is not a valid capacity model. Risk: curvature from 10 Hz centroid data is noisy at breaks. Gate it in week 1 by checking ghost ≤ actual on GO and SLANT routes.

---

### Idea C — "Handedness": does a turning-side asymmetry seen at the Combine show up as a side-specific weakness on Sundays?

**Question.** Do players have a reliable left/right asymmetry in braking and turning? Does the Combine reveal it, and do receivers separate less on routes that break toward their weak side?

**Borrowed mechanism and analog.** **Behavioural lateralisation** in animal behaviour and neuroscience: individual-level side biases that are stable across tasks (Rogers, Vallortigara & Andrew, *Divided Brains*, 2013; pigeon left-eye response bias in Nagy et al. 2010, already in 05). Plus the sport-science **COD-deficit asymmetry** (Dos'Santos 2018, in 02): asymmetry is small in raw time (3.5%) but large in COD deficit (11–28%), because time hides it behind linear speed.
| source | our data |
|---|---|
| individual laterality index | (right-turn − left-turn) / mean of turn cost (speed loss, re-acceleration time) |
| test 1 vs test 2 of the same animal | Combine mirrored forms: POST_CORNER L/R (70 WR), DB W_DRILL & BOX_DRILL (alternating cut directions, 121–122 DB), shuttle/3-cone where tracked |
| field behaviour | game breaks classified by turn direction in the normalised frame (from route_ran × alignment side, or simply the sign of the heading change at the curvature peak) |
| fitness consequence | within-player separation difference, routes breaking weak-side vs strong-side |

**Method.** Within-player differences only. That cancels general talent, QB, team and scheme, the same identification logic as 20's diagonal test, but as a 1-D contrast. (1) Combine laterality index; reliability across drills (W vs box for DB, left/right post-corner for WR). (2) Game laterality index from turn cost by direction; split-half. (3) Transfer: r between the indices. (4) Outcome: within-player Δseparation(weak − strong) ~ Combine laterality, with route-family × side fixed effects.

**Killer figure.** A "mirror" butterfly chart: each player as a horizontal bar, Combine asymmetry on the left wing and game asymmetry on the right, sorted. Inset: separation on weak-side vs strong-side breaks.

**Falsification.** Index reliability below about 0.5 on either side ends the idea (most likely failure point, since Combine forms are mostly one attempt). Placebo: asymmetry on straight-line segments (GO stems) must be about 0. Permute turn-direction labels within player.

**Why unique.** No one in the field will look at side. Scouts do talk about it ("can't open his hips to the left"; "only a right-side rusher"). The within-player design is robust to the confounders every judge raises.

**If null.** "Side asymmetry is not a stable trait at this resolution" is a quick, clean negative that rules out a scouting myth. **The thin data make this the riskiest idea.** Run it as a 1-day gate, not as the main line. DB has the best Combine side (alternating-cut drills) but no DB performance outcome in the data, so for DBs it can only be trait transfer.

---

## 3. My #1 pick: Idea A (with B as its second act)

- **It is one object used twice, not 20 fronts.** Measure each player's g-g-v envelope in Indianapolis. **Act 1 (A):** which parts of it are real ceilings on Sundays, which parts the Combine never measures, and how much each player uses. **Act 2 (B, optional if time allows):** run his own envelope along his own NFL routes as a ghost to locate the time he loses. Same code, same units, same figure language.
- **It fits the data's biggest constraint.** It needs only the player's own trajectory, which the game data have in abundance and with high reliability (split-half 0.84–0.91).
- **It already has signal and a surprise.** Speed transfers (r 0.58), braking does not (r ≈ 0, and 95% of players brake harder in games than in any drill). That is "non-obvious and actionable" in the organizer's words. It also tells the crowded COD → separation lane that its predictor may not be measuring game braking at all.
- **Rubric fit.** Football 30%: capacity vs usage is coach and scout language; the utilisation tracker is week-to-week; the coverage map tells the NFL which drill to add. DS 30%: same-units measurement, reliability ceilings, invariance calibration, pre-registered falsifiers. Viz 20%: the g-g diagram is beautiful and new to football. Writing 20%: the "Olympians or Boy Scouts" hook writes itself.
- **Complementary to 20's pick.** "Same Route, Two Fields" can be the WR outcome module inside Act 1 (route-family-matched demand). The first look warns that its mechanics-transfer leg may fail for braking, so A tests that leg first and decides how hard to lean on it.

**Week-1 gate (go/no-go).** (1) After smoothing and route conditioning, top-speed transfer stays at r ≥ 0.4 (WR) and the braking ceiling violation persists after invariance calibration. If it does not, the "blind spot" story weakens and A becomes a pure transfer ladder. (2) The Combine envelope's parallel-forms reliability is at least 0.5 for at least two capacities. (3) Utilisation split-half is at least 0.6. If (2) fails for turning, keep A for speed and braking and drop Act 2's curvature-based ghost.
