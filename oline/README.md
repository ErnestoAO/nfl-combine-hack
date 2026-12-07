# O-line project — Combine → NFL pass protection

> **For agents:** this folder is self-contained. Read this file, then `oline/results/*.csv` (aggregates only).
> Code in `oline/src/` runs in order 00 → 04. The repo-wide idea index is `analisis/80_research_ideas.md`.
> Last run: 2026-12-05. Rules: aggregates only, no player names; do not push.

## 1. Question
Do Combine measurables or Combine drill tracking tell us which rookie offensive linemen will protect the passer, **beyond where they were drafted**?

## 2. Status at a glance
| Test | What | Gate | Result | Verdict |
| --- | --- | --- | --- | --- |
| K1 | Measurables & pick vs pressure, within T/G/C | CI excludes 0 after BH | measurables: none; **pick ρ +0.33 / +0.36** | **finding** |
| A | Rookie OL vs rookie DL duel ratings | ≥ 60 OL & DL with ≥ 10 duels; split-half ≥ 0.5 | counts pass (66 / 73); pressure rating 0.03; **penetration rating 0.39 (SB 0.56)** | pressure: NO-GO · geometry: borderline |
| A' | Reach gap (OL arm − DL arm) | CI excludes 0 | +0.0013 [−0.0044, 0.0061] per inch | NO effect |
| C | Drill → first-second pass set | any \|ρ\| ≥ 0.3 surviving BH | best ρ 0.33, q 0.39; 13/120 p < .05 (6 expected) | NO-GO |
| C' | Pass-set style vs pressure | — | deeper set → more pressure ρ +0.41 [0.20, 0.59] | finding (descriptive) |
| B | Adjacent OL pairs (L3) | ≥ 30 pairs with ≥ 30 snaps | 20 pairs (strict rule) | NO-GO |
| S | Set style: player trait or scheme/symptom? (05) | holds within team | stable (0.68) and ρ +0.50 with pressure, but **≈ 0 within team** and deeper-than-usual plays have more pressure for **every** player | scheme + symptom, not a trait |
| R | Robustness of pick → pressure (05) | survives checks | drafted only 0.37, within team **0.43**, log pick 0.31; tackles 0.41, guards 0.14; **0.21 (n.s.) once snaps are controlled** | robust, but tied to playing time |
| L3 core | Lag between adjacent OL, start-time gaps, seam, traffic wave, Combine link (06) | lag reliable ≥ 0.5; wave beats shuffled null; Combine link survives full sample | heading lag degenerate (34% at window edge); lateral lag reliability 0.28; no wave (0.58 vs null 0.72); slide drill → start time −0.62 on 30 players **but −0.16 (n.s.) on all 66** | NO-GO (confirmed) |

## 2b. Conclusions and insights (read this if nothing else)
1. **The Combine does not see pass protection; the draft does.** No measurable or drill predicts pressure allowed within position. Draft slot predicts it (ρ ≈ +0.35), and the signal holds among drafted players only and **within the same team** (ρ +0.43) — so it is not "good teams draft early and protect better". It is concentrated in **tackles** (ρ +0.41; guards 0.14).
2. **Caveat on pick:** controlling for snaps played, pick's effect drops to 0.21 (CI crosses 0). High picks play more and allow less pressure; with rookies we cannot separate "teams saw the skill" from "starters get help / more reps". Say "draft slot carries information the Combine lacks", not "teams evaluate perfectly".
3. **Most of what looks like an OL trait is team context.** 78% of the variance in set depth and 55% of the variance in pressure-over-expected sits between teams (rookies on the same team; small groups inflate this, chance level ≈ 40%). Any OL metric for the writeup must be **team-adjusted**.
4. **Deep pass sets are a symptom, not a style.** Players who set deeper allow more pressure (ρ +0.50), but within a team the link vanishes (ρ 0.00–0.17), and within a player, plays where he is deeper than his own norm already at 0.5 s carry more pressure (ρ +0.29; positive for 65/65 players). Depth = being driven back + scheme. Set style is also unrelated to pick or any measurable.
5. **Duels:** a pressure-based OL-vs-DL rating is noise (0.03). A geometric one (how deep the rusher gets past the blocker's snap spot) is half-way stable (0.39 → 0.56 corrected) and tracks pressure (ρ 0.40 per duel) — the only promising OL tracking metric found so far.
6. **Drills don't transfer** to the first second of game pass sets (nothing survives BH), even though game sets are very stable (0.76–0.92). The Combine OL drills measure something, but not what shows up in pass pro.
7. **L3 core is a NO-GO too.** Linemen's headings barely change, so pigeon-style heading lag can't be measured (a third of peaks sit at the window edge). Lateral-velocity lag is not a stable trait (0.28). There is no traffic wave: start times along a chain are *less* ordered than shuffled ones. One real but small play-level effect: when two adjacent rookies start their sets ≥ 0.3 s apart, pressure rises from 10.6% to ~15.5% (holds within the same pair). The one Combine link (slide drill → earlier start, ρ −0.62 on 30 players) **did not replicate** on all 66 linemen (−0.16) — a small-sample false lead.
8. **For the submission:** the O-line is best used as a supporting chapter for *trait pricing* ("for OL, the market knows something the Combine numbers don't"), not as the lead line. If pursued, the next step is a team-adjusted **rusher-penetration rating** with shrinkage.

## 2c. Repo ideas tested here (explicit mapping)
| Repo idea | Where it is written | What was actually run | Not run yet |
| --- | --- | --- | --- |
| **L3 La Bandada** — mirror lag between adjacent OL, traffic-wave amplification, link to pressure | `analisis/70_lineas_finales.md` L3; `analisis/60_ideas_locas.md` §2b, §7 | 04: gate (20 pairs ≥ 30 snaps; the earlier 31 came from a looser rule) and zero-lag sync. **06: full core** — Nagy heading lag (degenerate), lateral lag (reliability 0.28), start-time gap and seam vs pressure, traffic wave vs shuffled null, Combine link with full-sample replication | — |
| **OL–DL rookie duels** (7,449 plays, 76 OL, 116 DL in the repo count) | `analisis/60_ideas_locas.md` | 02: own duel rule (5,774 duels), ridge ratings on pressure (0.03) and on rusher penetration (0.39), reach gap | Bradley–Terry with Combine differences as covariates; slide vs get-off term |
| **X7 Traffic waves** | `analisis/60_ideas_locas.md` §7 | 06 T5: 1,143 chains of ≥ 3 rookies; no propagation (observed 0.58 vs shuffled 0.72) | — |
| **Red-team OL transfer** (top speed 0.14, braking −0.19, mirror-drill braking −0.02) | `analisis/30_red_team.md`, `scripts/redteam/r3_out.txt` | not rerun; 03 extends it to drill → first-second pass set (null) | — |
| **P1 Tracking beyond draft slot** | `analisis/80_research_ideas.md` | 01 + 05 (pick baseline, robustness) | formal CV / permutation model |

## 3. Key finding (K1) — the quote to use
> Within position, **no standard Combine measurable** (size, arms, hands, 40, jumps, agility, bench, NFL athleticism score) predicts how much pressure a rookie lineman allows — all bootstrap CIs cross zero after multiple-testing correction. **Draft slot does**: later picks allow more pressure (ρ = +0.33 [0.07, 0.56] on mean pressure probability; +0.36 [0.10, 0.59], q = 0.04 on pressure over expected). Measurables predict games started only through draft slot (all ≈ 0 once pick is controlled). Teams see something in linemen that the Combine numbers don't capture.

Correction vs earlier drafts: an earlier claim said "neither measurables nor draft slot predict pressure". With REG data and CIs, **draft slot does**. Hand size is the closest measurable (ρ +0.27 [0.02, 0.48] on pressure over expected, q 0.21 — bigger hands, *more* pressure; treat as noise until replicated).

Outcome reliability (split-half by game parity, Spearman–Brown in parentheses, n = 62 OL): mean pressure probability 0.77 (0.87); pressure over expected 0.51 (0.68); binary pressure rate 0.60 (0.75).

## 4. Model (three layers) — target design
1. **Pressure over expected (done):** NGS peak pressure probability minus the mean of its context cell (position × rushers encountered × dropback bucket × down).
2. **Duel layer (partial):** paired ridge model, outcome per OL–DL duel = OL skill − DL skill. Pressure probability is per play, not per duel → unstable. **Use DL penetration past the OL's snap spot at 2.5 s** (per duel, ρ 0.40 with pressure, rating split-half 0.39). Next: shrinkage tuning, more frames, both halves ≥ 10 duels.
3. **Combine link (tested, null):** drill kinematics + size + matchup terms vs layer 1/2 ratings, baseline = position + size + pick, player-level CV + permutation. Result so far: nothing beyond pick.

## 5. Data built by `00_build.py` (cached in `data/interim/oline/`, not committed)
| File | Content | Size |
| --- | --- | --- |
| players.parquet | cohort OL + DL: position, measurables, pick (undrafted → 260), age at Mar 1, career starts | 121 OL, 118 DL |
| pb.parquet | OL pass-block snaps (REG) with NGS pressure fields and context | 48,698 snaps, 89 OL |
| rush.parquet | DL pass-rush snaps with get-off | 33,417 snaps, 98 DL |
| frames.parquet | cohort OL+DL tracking on pass plays, snap −0.5 s … +4 s, offense → +x, SG kinematics, `f` = frames since snap | 4.3 M rows, 51,104 plays |
| drills.parquet | OL/DL drill features per attempt (peak v, accel, decel, 1-s displacement, path) | 2,539 attempts, 239 players |
| duels.parquet | OL–DL duels (written by 02) | 5,774 |

Not available: QB / non-cohort players ⇒ no pocket (Voronoi) or ESPN-style win-rate metrics.

## 6. How to run
```bash
pip install -r requirements.txt
python oline/src/00_build.py          # ~1.5 min, reads the big CSVs once
python oline/src/01_key_finding.py    # K1 + outcome reliability
python oline/src/02_duels.py          # A, A' (+ geometric duel outcome)
python oline/src/03_drill_transfer.py # C, C'
python oline/src/04_line_pairs.py     # B
python oline/src/05_what_teams_see.py # S, R (set style vs scheme, pick robustness)
python oline/src/06_l3_core.py        # L3 core: lag, start-time gaps, seam, traffic wave, Combine link
```
Paths come from `scripts/paths.py` (`BDB_DATA`, `BDB_INTERIM`). Helpers in `oline/src/common.py`.

## 7. Other O-line ideas worth testing (ranked)
| # | Idea | Why promising | Test | Gate |
| --- | --- | --- | --- | --- |
| 1 | **"What teams see" (DONE in 05: set style does not explain pick)** — next: separate pick from playing time | K1 says the market knows something; find what | regress pressure-over-expected on pick + game pass-set style (depth, lateral, speed — all reliable ≥ 0.76) + measurables; does pick's effect shrink? | pick ρ drops ≥ 30% |
| 2 | **Pass-set style** (DONE in 05: scheme + symptom, dropped as a trait) | stable (0.90) and linked to pressure (+0.41) | control for alignment (T vs G, side), dropback, rushers; split vs true deep drop | ρ survives controls |
| 3 | **DL penetration rating** (A geometry) | only stable duel metric | longer windows, ≥ 10 duels per half, shrinkage; correlate with DL get-off & DL pick | split-half ≥ 0.5 |
| 4 | Sloan-style pass-set path comps (Fréchet) from Combine mirror/slide drill paths | follows Eager et al. who suggest adding athleticism | nearest-neighbor path similarity drill ↔ game sets | path similarity predicts set style |
| 5 | Time-to-pressure survival with OL & DL frailties | uses `time_to_pressure_allowed`, censors no-pressure plays | Cox model, OL random effect, reliability | split-half ≥ 0.5 |
| 6 | Consistency (volatility) of pass sets | consistency is a scouting trait | SD of set depth/lateral per player; reliability, link to pressure | reliability ≥ 0.5 |
| 7 | Rookie learning curve (OL version of L2) | development question in the prompt | pressure-over-expected by blocks of 4 games; slope variance | slope var > 0 |
| 8 | Run blocking "to side vs not" (Byanna & Klabjan) | the other half of the job | run gap from play text; team run success to OL's side vs away | n per OL ≥ 50 |

## 8. Papers used
- Eager, Seth, Brown, English, Schwartz — *Using Tracking Data to Build Offensive Line Development Tools* (Sloan): pass-set paths, Fréchet comps, expected depth (r 0.53 stability). Depth is "how", not "how good".
- Byanna & Klabjan (arXiv 1603.07593): "to side vs not" differential stats for OL; OL eval "95% film, 5% metrics".
- Ibrahim (CMSAC 2021): Voronoi pocket + Kaplan–Meier — needs QB / all 22, **not feasible** here.
- NFL NGS pressure probability (> 75% = pressure); ESPN PBWR (2.5 s rule; needs QB).

## 9. Findings log (append; newest last)
- 2026-12-05 — Built caches; K1 run; duel counts pass, pressure-based duel rating unstable (0.03), penetration-based 0.39; reach gap null; drill transfer null after BH; set depth ↔ pressure +0.41; strict adjacent pairs 20 (L3 fails).
- 2026-12-05 — Full rerun 00–05 reproduces all numbers. 05: set depth OE reliable 0.68 but ~0 within team and a within-play symptom; pick effect robust (drafted only, within team 0.43, tackles) but drops to 0.21 n.s. controlling snaps. Team share of variance: set depth 0.78, pressure OE 0.55.
- 2026-12-06 — 06 L3 core: heading lag degenerate for OL; lateral lag not a trait (0.28); no traffic wave; start-time gap ≥ 0.3 s between adjacent rookies → pressure 10.6% → ~15.5% (small, within-pair); slide-drill → start-time link (−0.62, n 30) did not replicate on 66 linemen (−0.16). Pair count corrected to 20 (31 was a looser rule). L3 NO-GO confirmed.
