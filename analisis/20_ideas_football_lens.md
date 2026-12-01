# 20 — Ideas through a football lens (team analytics director / BDB judge view)

Lens: would a front office or position coach actually use this, every week and at the draft, and will 80% of entrants *not* do it? Grounded in 01 (audit). Hard constraints I am designing around:

- Game tracking contains **only the player himself** (no CB opposite the WR, no OT opposite the EDGE, no ball). Anything relational must come from `player_play` precomputed fields; anything kinematic must come from the player's **own** path.
- Usable n: WR 69 (≥50 routes w/ separation), OL 70, DL get-off 82, EDGE-primary ~43–53, DB coverage 68–74. Only 36 WR have ≥50 targets, so **target-based WR outcomes are dead**; per-route `separation_at_pass_forward` (88% non-null on *every* route, median 250/WR) is alive.
- Combine skill drills are 1 attempt per player-drill (median), no `o`, drill names drift by year, LEFT/RIGHT mirrored. 3-cone/shuttle tracked for only 17–39 per position with ≥50 plays: do not build on them.
- The crowd: "COD/decel of WR/DB vs separation" and "OL/DL first step vs pressure". A judge from a team will see 50 of each. Being *in* a lane is fine; being *undifferentiated* in it is fatal.

---

## 1. Verdicts on the user's three ideas

### Idea 1 — "Portable signature" (MotionMapper / FPCA / NMF / Procrustes, WR) → **MODIFY (keep the question, kill the machinery)**
- **The question is the right one.** "Which part of how he moves at the Combine survives into Sundays?" is exactly what a scouting director wants answered, and it is the honest version of the prompt.
- **The machinery is wrong for n = 69.** A full velocity × turn-rate map, wavelets, NMF and a Combine→NFL Procrustes alignment is a high-dimensional mapping estimated on ~69 receivers, each with one attempt per drill. You will spend four of five weeks on representation choices, the CV will be noisy, and the result will be a latent axis nobody in a building can name. Team analysts read "MotionMapper embedding" and think: *what do I tell the WR coach?*
- **Keep:** the simple representation (a): entry speed, speed lost in the break, time to re-accelerate. Keep the "ghost comparables" only as a visual (nearest-neighbour comps are something scouts genuinely like), not as a method.
- **Key modification:** make the transfer **route-matched**. The WR Combine drills literally share names with the NFL route tree (slant, curl, comeback, go, speed out, post-corner, dagger). That turns a vague "signature" into a sharp, falsifiable test (see my Idea A). This absorbs the best part of Idea 3.

### Idea 2 — "Maneuver ghosts" (conditional trajectory simulator) → **KILL**
- **Cannot be validated where it matters.** With no defenders or ball in game tracking, the simulator's trajectories can only be checked against the receiver's own path, never against coverage. A ghost that cannot be scored against the opponent is not a football tool.
- **Looks derivative.** The 2026 winner used ghost defenders. The judges will be the same people. "Ghosts again, now from the Combine" reads as a re-skin, and yours would be weaker because it has no opponent.
- **Cost/benefit.** A hierarchical, speed-conditioned acceleration/braking/turning sampler with a_lat = v²κ, fitted on ≤107 single-attempt players, then validated, in 5 weeks, inside 2,000 words. The output (a distribution of trajectories) is not a decision.
- **Salvage one piece:** the *personal braking/turning envelope* (max decel and max lateral accel as a function of entry speed) is a useful **feature** in Ideas A and B. It does not need a simulator.

### Idea 3 — "Talent × system" (profile × task family, regularised) → **MODIFY (merge into A, drop allocation scenarios)**
- **Football truth:** "he wins on breaking routes, not verticals" is how WR coaches and scouts already talk. A route-family interaction is genuinely usable for *fit* at the draft and for *usage* in-season.
- **Statistical danger:** open-ended profile × 12 routes × ~10 features with 69 WRs is a forking-paths machine. The judges will spot an interaction found among 120 candidates.
- **Fix:** pre-specify the interactions by **drill-to-route matching** (curl drill → hitch routes, etc.). Then "perfil × tarea" becomes a single confirmatory test (diagonal vs off-diagonal), not a search. Drop the "assignment scenarios": they look causal no matter how you caveat them, and nobody will act on them.

**On the shared protocol:** keep ablation (context → +traditional → +tracking), player-grouped CV, player bootstrap, a Combine↔NFL permutation null, a pre-registered primary metric and the power simulation. **Demote the temporal holdout by class** to a robustness check: the 2025 WR class has a median of 27 REG routes, so a class holdout is underpowered and will produce a noisy null you then have to explain away. Add one thing the protocol lacks: **reliability ceilings** (split-half on game metrics; LEFT vs RIGHT parallel forms on the Combine side, e.g. POST_CORNER_LEFT 70 and POST_CORNER_RIGHT 96 players). Judges from teams trust correlations that come with "and here's the max this could have been".

---

## 2. My three ideas

### Idea A — "Same Route, Two Fields": does a receiver's Combine route predict *that* route on Sundays?

**Question.** Does a WR's break mechanics on a specific Combine route drill predict his separation on the *same* NFL route family better than on other route families, beyond his 40 and size?

**Decision it changes.**
- *Draft:* route-tree fit. A team that lives on hitches/slants/outs (West Coast, quick game) vs one built on verticals can grade the same prospect differently, with a number behind it. Avoid paying for a 4.3 who cannot sink his hips on a curl.
- *Week-to-week / development:* for each rookie, in-game break cost by route family vs his own Combine baseline (a "movement utilisation" tracker). The WR coach sees "his hitch break in games is 0.15 s slower than he showed in Indy" → a technique problem, not an athletic one. Also: call the routes where his movement edge is largest.

**Data.**
- Combine (WR, 107 players; flip y on LEFT drills): SLANT_ROUTE_LEFT (107), CURL_ROUTE_RIGHT (103), COMEBACK_ROUTE_RIGHT (98), SPEED_OUT_ROUTE_LEFT + SPEED_OUT_LEFT (rename, 107), GO_ROUTE_RIGHT (98), DAGGER_ROUTE_LEFT (107), POST_CORNER L/R (reliability). Ball rows exist for WR drills: optional catch-point timing; not needed for the core.
- NFL: `player_play.route_ran` + `separation_at_pass_forward` on every route (not just targets), REG only, 69 WRs ≥50 routes. Route families (pre-specified): **Quick-in** (SLANT) ↔ slant drill; **Break-back** (HITCH) ↔ curl + comeback; **Out-breaking** (OUT) ↔ speed out; **In-breaking deep** (IN, CROSS?) ↔ dagger; **Vertical** (GO) ↔ go drill. 4–5 families × 69 WR; require ≥12 routes per player-family, model the rest with shrinkage.
- Own game tracking (normalise direction): in-game break cost per route (time and speed lost from the speed minimum after snap), as the mediator.
- Context covariates: coverage man/zone, alignment (WR vs SLOT_WR), down/distance, time from snap to `pass_forward` (from tracking events; critical, since separation at throw depends on route phase), `cushion` at snap.

**Method (simple, fits n ≈ 69).**
1. One pre-specified Combine feature per drill: **break cost** = actual time through the break window minus the time at entry speed (seconds lost), plus exit speed at +1.0 s. Go drill: speed at 10–20 yd.
2. Mixed model on route rows: separation ~ context + (1 | player) + (1 | player:family). The player:family random effects are the **route-specific separation skill** (shrunk).
3. **Multitrait-multimethod matrix**: correlate Combine drill feature (rows) with NFL route-family skill (columns). Confirmatory test: diagonal mean minus off-diagonal mean, within-player (subtract each player's mean on both sides, which removes general talent, QB quality and team).
4. Ablation for the general model: context → +40/10-yd/height/weight/NGS athleticism → +break cost. Player-grouped CV.
5. Mediation leg: Combine curl break cost → NFL hitch break cost (own tracking) → hitch separation. The first link is the trait-transfer test of the user's Idea 1, done properly.

**Killer figure.** A 5×5 heatmap: Combine drill (y) × NFL route family (x), within-player correlations, diagonal outlined, with permutation-null bands. If the diagonal lights up, the whole paper is one picture. Second figure (actionable): a one-player **route-fit card** (Combine break cost percentile per route vs in-game per route vs separation per route).

**Validation / falsification.**
- Permute drill labels within player (5! permutations) → null for "diagonal > off-diagonal". If the observed diagonal advantage is inside the null, specificity is falsified.
- **Man vs zone check:** in man coverage separation is WR vs his defender; in zone it is largely scheme. If the effect is equal or larger in zone than in man, it is an artefact (alignment/scheme), not route-winning. Football-literate judges will love this check.
- Combine↔NFL player shuffle null for the ablation gains; LEFT/RIGHT post-corner reliability as the ceiling.

**Why unique.** The crowd will compute "COD/decel from 3-cone or gauntlet" and correlate it with *average* separation. Nobody else will exploit the fact that Combine route drills and the NFL route tree are the same objects, and the within-player matched design is a clean answer to "it's all just general athleticism / QB / scheme". It is in the organizer's lane but differentiated in a way judges see at a glance.

**Null risk and what the writeup says.** Risk is moderate: per-family separation is noisy and the throw-time phase muddies it. Likely outcome: trait transfer works (Combine curl break cost ↔ NFL hitch break cost, r ≈ 0.3–0.5) but the separation diagonal is weak. Then the writeup says: *"The Combine measures route mechanics that persist into the NFL, route by route. Whether those mechanics become separation depends on route and coverage: here is where they do (e.g., break-back routes vs man) and where they don't (verticals, zone). Scout the Combine curl and comeback; ignore the Combine go route."* That is still a usable finding with a figure, not a shrug.

### Idea B — "Can He Bend?": Run-the-Hoop as the Combine's only measure of edge bend

**Question.** Does the speed an edge rusher holds while turning a tight radius in RUN_THE_HOOP predict how fast he turns the corner in NFL pass rushes, and does that predict pressure beyond get-off?

**Decision it changes.** "Can he bend?" is the first question in every EDGE evaluation and is graded by eye. A number (lateral-acceleration capacity at speed) helps separate the explosive-but-stiff rusher (great get-off, no corner) from the true arc threat: draft grades, and in-season, which side/alignment to rush from and whether to game him inside.

**Data.** Combine: RUN_THE_HOOP (109 DL), RUN_AND_CLUB (112) as a secondary; 40-yd 10-split as the straight-line control. NFL: EDGE-primary rushers (43–53 with ≥50 EDGE snaps); rush snaps = `player_get_off` non-null; outcomes: pressure per rush (`time_to_pressure`/`quick_pressure` non-null = pressure event; **verify these semantics first**), sacks, and `player_get_off` as the covariate. Own game tracking: first 3 s after snap.

**Method.** Combine feature: speed held through the hoop arc and peak sustained lateral accel (a_lat = v²κ from smoothed path; the hoop radius is fixed, so this is clean). Game feature: on rush snaps, max lateral accel sustained ≥0.3 s at speed >5 yd/s, and speed retained through the max-curvature point. No QB location needed: it is intrinsic to the rusher's path. Then: (1) trait transfer, Combine bend ↔ game bend (Pearson + bootstrap CI); (2) pressure rate (binomial GLMM, player random effect) ~ get-off + 10-split + weight + bend. Report the incremental gain over get-off.

**Killer figure.** A two-axis map of EDGE rushers: get-off (x) vs bend (y), point size = pressure rate, quadrants labelled "speed-only", "bend-only", "complete", "neither", with 2–3 named players. Teams will screenshot that.

**Validation.** Bend should predict pressure for EDGE but **not** for INTERIOR_LINE rushers (45 interior-primary): a built-in negative control. Shuffle null. Split-half reliability of game bend.

**Why unique.** The crowd does get-off vs pressure (organizer example, and `player_get_off` is precomputed: the easiest thing in the dataset). This explicitly controls for get-off and measures the *other* half of edge rushing.

**Null risk.** Higher than A: n ≈ 50, pressure is rare (5% of DL rows), and DE/OLB alignment mixes. If null on pressure, the writeup still has the trait-transfer result (likely positive) and says "bend transfers but at n=50 we cannot resolve its pressure value; here is the CI, it rules out effects larger than X".

### Idea C — "Click and Close": the Combine can scout the transition, not the trigger

**Question.** On zone coverage, how much of a DB's break on the throw (reaction latency + transition mechanics) is predicted by his Combine pedal-and-break drills?

**Decision it changes.** Separates a DB who reads late (film/processing fix, or a man-only player) from one who reads on time but cannot transition (athletic limit, a scheme-fit issue). That is a coaching and a role decision (zone-heavy safety vs press-man corner).

**Data.** Combine: BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL (122), BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION (122), W_DRILL (121). NFL: zone snaps (`team_coverage_man_zone` = ZONE, `coverage_assignment`), CB 43 + S ~34 with ≥50 coverage snaps; own tracking around the `pass_forward` event (populated on tracking frames).

**Method.** Game: *click* = time from `pass_forward` to onset of heading change >30° or acceleration spike; *close* = speed in the new direction at +1.0 s. Combine: plant decel, transition time (speed minimum to 90% exit speed), exit speed at +1.0 s (cue timing is not tracked, so the Combine measures *close* only). Test: Combine predicts game *close* but not *click* (a predicted dissociation).

**Killer figure.** Scatter pair: Combine transition vs game close (slope) next to Combine transition vs game click (flat).

**Validation / falsification.** If Combine predicts *click* as well as *close*, the decomposition is not separating anything (falsified). Man-coverage snaps as contrast (reaction to WR, not QB).

**Why unique / risk.** Nobody else will build event-anchored reaction metrics from the player's own path. Main risk: the pass/fail rubric asks for "game *performance*"; click/close is in-game behaviour, not an outcome, and DB outcomes in this dataset are thin (no target defender, cushion is a coaching choice). Add snap share/starts as a consequence, but this is the weakest on the "performance" link, which is why it is #3.

---

## 3. My #1 pick: Idea A, "Same Route, Two Fields"

- **Football usefulness:** it speaks the language of the room (route families, man vs zone, "sinks his hips on the curl") and gives both a draft output (route-fit card) and a weekly output (in-game break cost vs Combine baseline for rookies).
- **Best data:** WR is the most feasible group (69 with ≥50 routes; separation on every route, not just targets; the richest Combine drills, all spanning the three years).
- **Strongest design:** the within-player matched-route test cancels general talent, QB and team, which is the objection every team analyst raises first. It has a clean falsification test (label permutation, man vs zone check) and a one-picture result.
- **Uniqueness inside the crowded lane:** it uses the organizer's theme (WR break mechanics → separation) but in a way the other 80% will not, because they will collapse the route drills into one "agility" score.
- **Scope:** one position, ~6 drills, one outcome column, one mixed model. Doable in 5 weeks, within 2,000 words and <10 figures. It also absorbs the best of the user's Ideas 1 and 3, so nothing worthwhile is thrown away.

**Week 1 go/no-go gate:** confirm `separation_at_pass_forward` is populated on non-targeted routes per family (≥12 routes per player-family for ≥45 WRs in ≥3 families), and that LEFT/RIGHT post-corner break cost correlates at r > 0.4 (Combine reliability). If either fails, pivot to Idea B, which is the one with the cleanest negative control.
