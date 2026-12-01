# 31 - Judge panel: scoring the candidate lines

Panel (role-played; scores assume each line is executed competently with the pilot-level evidence in 22 and the first look in 21, no better):
- **J1 Club research**: rigor first. Hates small-n interaction hunts and uncalibrated claims. Asks "would my coaches use this on Tuesday?"
- **J2 Ex-tracking-vendor engineer**: cares about measurement validity (sensor/smoothing differences, derivatives from 10 Hz, ceilings), loves same-units comparisons, allergic to unvalidated physics.
- **J3 College scouting analyst**: wants language scouts speak (route tree, bend, get-off), a draft or development decision, and a graphic they can screenshot.

Rubric: Football 30 / Data Science 30 / Writeup 20 / Viz 20. Each 0-10, weighted total out of 100. Cells are F/DS/W/V.

Evidence that drives everything (from 22 and 21):
- Break-trait transfer pilot (WR, n=38): null, rho -0.2 to +0.02; Combine reliability ~0.4 (about 3 breaks per player) so the pilot was also underpowered.
- Linear speed transfers: tracked 40 max speed vs NFL p95 speed rho 0.64; partial on forty+weight 0.31 [0.05, 0.53].
- Envelope first look: game envelopes are reliable (split-half 0.84-0.91); top speed transfers (r 0.58, 0% exceed the Combine max, players use ~75-82%); braking does not transfer (r ~0.03; 95% of players brake harder in games than in any drill); lateral at speed r 0.30. Crude (unsmoothed, not route-conditioned, Combine reliability unmeasured).
- DL get-off: ~70% mass; tracking start metrics add nothing given weight (partials -0.05 to -0.12).
- WR separation residual: reliable (SB 0.69), strongly size-linked (weight rho -0.54).

## Score table

| Line | J1 | J2 | J3 | Avg total | Avg F / DS / W / V |
|---|---|---|---|---|---|
| E+G merge (Envelope main, Ghost Lap as WR application) | 8/8/8/10 = 84 | 8/7/8/10 = 81 | 8/6/8/9 = 76 | **80.3** | 8.0 / 7.0 / 8.0 / 9.7 |
| E "Can do vs Do do" | 8/8/8/9 = 82 | 8/8/8/9 = 82 | 7/7/8/8 = 74 | **79.3** | 7.7 / 7.7 / 8.0 / 8.7 |
| G Ghost Lap (standalone) | 7/6/8/9 = 73 | 7/6/7/9 = 71 | 8/5/8/8 = 71 | **71.7** | 7.3 / 5.7 / 7.7 / 8.7 |
| S Same Route, Two Fields | 8/6/7/7 = 70 | 6/6/6/7 = 62 | 9/5/8/7 = 72 | **68.0** | 7.7 / 5.7 / 7.0 / 7.0 |
| T Tracked 40 curve beats stopwatch | 5/7/6/6 = 60 | 6/7/6/6 = 63 | 5/6/6/5 = 55 | **59.3** | 5.3 / 6.7 / 6.0 / 5.7 |
| D DL get-off over expected | 5/6/6/6 = 57 | 6/6/6/6 = 60 | 6/5/6/5 = 55 | **57.3** | 5.7 / 5.7 / 6.0 / 5.7 |
| U3 Talent x system | 6/5/6/5 = 55 | 5/4/5/5 = 47 | 7/4/6/5 = 55 | **52.3** | 6.0 / 4.3 / 5.7 / 5.0 |
| U2 Maneuver ghosts | 4/4/5/6 = 46 | 5/5/5/7 = 54 | 4/3/5/6 = 43 | **47.7** | 4.3 / 4.0 / 5.0 / 6.3 |
| U1 Portable signature | 6/4/5/5 = 50 | 5/4/5/5 = 47 | 6/3/5/4 = 45 | **47.3** | 5.7 / 3.7 / 5.0 / 4.7 |

Ranking: E+G (80) ~ E (79) > G (72) > S (68) > T (59) > D (57) > U3 (52) > U2 (48) ~ U1 (47).
The 1-point gap between E+G and E is inside panel noise; the difference is the scope risk (see below), not quality.

---

## U1 - Portable signature
- **Excites:** the right question ("what part of how he moves survives?"). An honest "here is what survives and here are the reliability ceilings" is a publishable result. The re-identification (retrieval) framing is falsifiable.
- **Eye-roll:** pilot is null with ~0 power; wavelets/FPCA/Procrustes on ~40-100 one-attempt players reads as machinery in search of signal (J1, J2). Latent axis nobody can name for a position coach (J3). Likely collapses to "speed in disguise".
- **Crowd:** the organizer's own COD/decel lane. Most entrants will do a cruder version; a rigorous null is differentiated but scores low on Football.
- **Biggest lift (+~12):** drop the embedding, report a split-by-capacity transfer ladder (speed transfers, break traits do not, with disattenuated CIs). That is essentially line E.
- **Weekly product:** none credible; at best a descriptive "rookie vs his Combine entry-speed/exit-speed" card, too noisy per player at ~3 breaks.

## U2 - Maneuver ghosts
- **Excites:** physics (a_lat = v^2 k) and a ghost visual; J2 likes the sampler concept.
- **Eye-roll:** cannot be validated against coverage because no defender is tracked; 2026 winner used ghost defenders so it reads as a re-skin; condition-on-profile has no signal to learn (nothing transfers). The output is a distribution, not a decision (J1, J3).
- **Crowd:** low, but for a reason (nobody can validate it).
- **Biggest lift:** replace the generative sampler by deterministic own-path ghost (that is line G).
- **Weekly product:** none; illustrative figure only.

## U3 - Talent x system
- **Excites:** J1/J3: "wins on breakers, not verticals" is how rooms talk; usable for fit.
- **Eye-roll:** profile x 12 routes x features with 69-77 WR is a forking-paths machine; allocation scenarios read causal; weight dominates the separation residual (rho -0.54) so the "interaction" is size x route.
- **Crowd:** moderate; many will attempt route-specific splits.
- **Biggest lift (+~10):** pre-specify one matched-demand contrast (GO stresses v_max, HITCH/COMEBACK braking, OUT lateral) and make the profile the envelope components. That is the outcome module of E/S.
- **Weekly product:** a route-fit sheet per WR (size/speed x route family, shrunk). Weak per-player precision.

## E - "Can do vs Do do" capacity envelope
- **Excites:** same physical quantity, same units, both sides (yd/s^2 at a given speed): no stopwatch can do that (J2). Already has a surprise from the first look: top speed is a true ceiling used ~75-82%; braking is not measured by the Combine at all (95% of players brake harder in games). That directly undercuts the organizer-listed "decel in drills -> separation" lane, and the coverage-gap map gives the league an actionable recommendation (add a maximal-decel drill). Reliable game side (0.84-0.91). Reads as a scouting vs development split: "has it" vs "uses it".
- **Eye-roll:** outcome link is the weak leg and the pass/fail criterion demands a link to game performance. If utilisation does not add to forty+weight on separation/get-off/pressure, a judge may call it descriptive. Invariance between Combine and game pipelines (smoothing, vendor) must be addressed or J2 will dismiss the "braking does not transfer" headline as a sensor artifact. The crude first look is unsmoothed and not route-conditioned. J3 asks "so who do I draft?".
- **Crowd:** low to very low in construction (g-g-v, ecomorphology); the crowd only meets it in the topic lane (COD/speed vs outcome).
- **Biggest lift (+~5):** nail the invariance calibration in the writeup (shared regime: standing-start accel, medians already agree 5.9 vs 5.8 yd/s^2; smoothing sensitivity table) and a pre-registered outcome with a clear incremental-gain ablation. Pair with a single named-player graphic.
- **Weekly product:** a rookie "capacity-utilisation report": per player, game top speed / braking / lateral vs Combine envelope, with shrinkage and a confidence flag; flags (a) players hitting >100% of Combine braking (Combine understated them), (b) players using <70% of speed ceiling in their role (usage/scheme or health/development flag), (c) the league coverage map. Also a return-from-injury check (envelope recovery vs rookie baseline).

## G - Ghost Lap
- **Excites:** best single picture in the pile: one route drawn on the field, coloured by time lost vs his own ghost. Route-running vocabulary ("gives back 0.12 s on every out-cut"); needs no opponent; stem tempo vs break loss is a football-literate pre-registered contrast.
- **Eye-roll:** it depends on the braking envelope, which the first look says the Combine does not capture. If the ghost is slower than the real player on a large share of routes, the physics is invalid; J2 will test that first. 10 Hz curvature is noisy at breaks; "time lost" may be a coverage/QB-timing artifact (route stem tempo is deliberate). Unit of analysis (route) is not independent within player. Standalone it lacks the overall result.
- **Crowd:** low; does look like the 2026 ghost winner on the surface, so state the difference up front (capacity benchmark, not a defender model).
- **Biggest lift (+~8):** use a game-informed (upper-quantile) envelope or a Combine-plus-game hybrid as the primary ghost, and present the pure Combine ghost as the sensitivity arm; gate on ghost <= actual in >95% of GO and SLANT routes.
- **Weekly product:** per-route time-lost-by-phase for each rookie WR vs his own envelope, summarised by route family, tied to separation. The practical outputs are "work the break exit on curls/comebacks" flags.

## S - Same Route, Two Fields
- **Excites:** the matched-design within-player test cancels general talent, QB and scheme; the drill-to-route diagonal heatmap is a one-picture result; man-vs-zone check is a football-literate falsifier. J3 loves it: route-fit card for a draft room.
- **Eye-roll:** the pilot already says the central mechanism does not transfer (break traits null, Combine reliability 0.4, ~3 breaks per player). Per-family cells at 12 routes per player-family with ~69 WR are underpowered; the diagonal advantage is likely inside the null. J1/J2 will see the heatmap as 25 noisy cells. LEFT/RIGHT mirrored reliability is untested.
- **Crowd:** moderate; it is in the organizer's WR route lane, though the matched-route design is distinctive.
- **Biggest lift (+~8):** report as a transfer/specificity test with reliability ceilings, and add the capacity decomposition (speed vs braking) from E so that a null still carries a result. In other words, make it the WR outcome module inside E.
- **Weekly product:** in-season rookie "route-fit/usage" tracker (which routes he is asked to run vs which his Combine drills support), plus the draft route-fit card. The weekly signal is thin because of per-family n.

## T - Tracked 40 curve beats stopwatch
- **Excites:** actual positive evidence (0.64 raw; partial 0.31 [0.05, 0.53]); cohort of 418 tracked 40s; straightforward; "what does tracking tell us that the stopwatch cannot" is a stated organizer prompt (drill translation); the full acceleration/top-speed/decel phases curve is cheap to add.
- **Eye-roll:** small increment (CI lower bound 0.05); speed is already well known; target is NFL top speed, which is not really "game performance" in J1's view; J3: "I already know he's fast". Direct organizer example, so crowded; others will correlate split times with outcomes.
- **Crowd:** high (drill translation) but few will have the same-units NFL speed target.
- **Biggest lift (+~10):** fold into E as the "speed ceiling" rung and link to a performance outcome (deep-route separation, DB range) instead of speed itself.
- **Weekly product:** a "true top speed vs stopwatch" correction for draft boards and a post-draft check of rookie top speed vs expected.

## D - DL get-off over expected given mass
- **Excites:** most reliable outcome in the data (SB 0.96); mass-adjusted "overperformer" lists are useful to a DL coach; clean, honest.
- **Eye-roll:** pilot says tracking adds nothing given weight and 10-yd split (partials -0.05 to -0.12, CIs include 0); the final claim becomes "get-off is mass" and the Combine adds little; get-off is precomputed so it is the easiest thing for other entrants to do; pressure link limited (rare events, EDGE n ~43-53).
- **Crowd:** very high (organizer example: first-step quickness vs pass rush).
- **Biggest lift:** pair with bend/hoop (capacity-at-turn, 21/20 Idea B) so it is not get-off only; or fold into E's DL panel as a utilisation result.
- **Weekly product:** a weekly "get-off over expected by mass" leaderboard for rookie rushers and alignment flags. Reliable, but it needs no Combine tracking, which hurts it on the pass/fail link.

## E+G merge
- **Why it edges E:** adds the Ghost Lap picture and the WR application that J3 and J1 want, and delivers the "decision": where on the route he leaves time. E supplies the validity (what the Combine can/cannot measure), G supplies the application. Viz jumps to the panel's best (g-g diagram plus the route heatmap).
- **Why it might not:** 2,000 words and <10 figures is tight for two acts; G's ghost inherits E's braking problem, so the merge can look like it stacks risks. Keep G strictly as the final act, gated in week 1.
- **Crowd:** lowest of the set.
- **Biggest lift:** a pre-registered primary outcome and a null-proof narrative: (1) transfer ladder, (2) coverage map with a drill recommendation, (3) utilisation tracker; the ghost is the bonus. If (1)-(3) stand alone, a failed ghost does not cost the main line.
- **Weekly product:** one report for rookies: capacity use per capacity (E) plus route-level time lost by phase for WRs (G). The best fit to "usable week-to-week" in the rubric.

---

## Panel recommendation
1. **Main line: E (capacity vs use, with transfer ladder + coverage map + utilisation tracker).** Put T inside it as the speed rung and S as the WR outcome module.
2. **WR application: G, as the final act and gated.** The merge is the top score only if week 1 gates pass: (a) top-speed transfer stays >= 0.4 after smoothing and route conditioning; (b) Combine parallel-forms reliability >= 0.5 for at least two capacities; (c) utilisation split-half >= 0.6; (d) ghost <= actual in >95% of GO/SLANT routes. If (d) fails, G falls back to a game-informed envelope or is dropped, and the submission is E.
3. **Do not lead with U1, U2 or U3.** Salvage: U1's question as the framing; U3's one pre-specified contrast; U2's physics inside G.
4. **What kills the whole thing:** a judge deciding the braking "blind spot" is a pipeline artifact (invariance), and no incremental outcome link beyond forty+weight. Both are addressable in writing; neither is fixed by more modeling.
