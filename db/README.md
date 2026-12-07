# Defensive backs project — plan (CB + S)

> **For agents:** this is a **plan**, not results yet. It mirrors `oline/` (same structure, same rules) and builds on
> `analisis/80_research_ideas.md` (idea index) and the O-line lessons in `oline/README.md` §2b.
> Rules: aggregates only, no player names in outputs; compare within position; control draft pick; team-adjust; reliability first.
> Written 2026-12-05. Nothing in `db/src/` exists yet.

## 1. Question
Which Combine movements tell us how a rookie **cornerback or safety** will move and cover in the NFL — beyond draft slot?
DBs are the best test case in the dataset: their Combine drills (backpedal, break, reaction, W, box) are the **closest to real game movement** of any position.

## 2. Data facts (checked 2026-12-05)
| Item | Value |
| --- | --- |
| Combine DBs | 122 (`nfl_position`: CB 60, SS 28, FS 25, other 9) |
| With REG game rows | CB 50, SS 24, FS 19 players |
| Usable (≥ 50 REG plays, audit) | DB 79 · by alignment ≥ 50 snaps: outside CB 42, slot 35, deep safety 33 |
| Coverage assignment rows (REG) | CB 21,359 · SS 11,592 · FS 6,444 (MAN 10,076; DEEP_THIRD_*, CURL_FLAT_*, QUARTERS_*, DEEP_HALF_*, DEEP_FREE …) |
| Tackles (REG) | CB 2,007 · SS 1,229 · FS 582 |
| DB Combine drills (players) | BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION 122 · BOX_DRILL 122 · BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL 122 · W_DRILL 121 · GAUNTLET 119 · TERYL_AUSTIN_DRILL_2 111 · FORTY 102 · TERYL_AUSTIN_DRILL_1 101 · LINE_DRILL 85 (+ LINE 33, same drill?) · SHUTTLE 28 · 3-CONE 24 |
| Game tracking | **no ball rows** (every row has `nfl_id`); only cohort players. Events available: `ball_snap`, `pass_forward`, `pass_arrived`, `pass_outcome_caught/incomplete/interception/touchdown`, `pass_tipped`, `autoevent_passinterrupted`, `first_contact`, `tackle` |
| Coverage outcome columns | **none per defender** (`separation_at_pass_forward` lives on the receiver's row) |
| Play text | the DB's last name appears in `play_description` on **5,071** REG pass plays (870 incompletions, 163 interceptions) → usable to attribute PBUs, INTs and tackles after catch (needs name disambiguation; keep names out of outputs) |

**Consequence:** coverage quality can be measured directly only (a) in rookie-vs-rookie duels (L1), (b) via play-text attribution, or (c) through the DB's **own movement** around events (`pass_forward`, `pass_arrived`, `tackle`) — which needs no partner and is the main new opportunity.

## 3. What the repo already knows about DBs
| Finding | Number | Source |
| --- | --- | --- |
| Top speed Combine → game | ρ 0.21 [−0.05, 0.44] (WR 0.64) | `analisis/30_red_team.md` |
| Combine braking → game braking | ρ −0.04 | red team |
| Tracked 40 beyond stopwatch + weight | ≈ 0 for DB (only WR > 0) | red team |
| Game braking ever exceeds best Combine rep (opportunity-matched) | DB 0.15 | red team |
| Fast-entry braking in DB drills | only 32 DB attempts start ≥ 7 yd/s; Teryl Austin 2 entry ≈ 5.5 yd/s | red team |
| Rookie WR–CB duels | 2,105–2,419 tight duels, ~85–88 CB, 757–820 pairs; 39 CB with ≥ 15 duels | `analisis/70_lineas_finales.md`, EDA §9 |
| Ideas already written | L1 mirror lag (body vs reading), X1 who-leads-whom (transfer entropy), X12 hip flip (`o` − `dir`), X13 optimal cushion, X14 checkable ghosts, X11 backpedal entropy | `analisis/60_ideas_locas.md`, `05_cross_domain_B.md` |

## 3b. Repo ideas this plan tests (explicit mapping)
| Repo idea | Where it is written | Tested by | Status |
| --- | --- | --- | --- |
| **L1 El Espejo** — CB mirror lag in rookie WR–CB duels, split into "body" (Combine) vs "reading" (residual) | `analisis/70_lineas_finales.md` L1; `analisis/05_cross_domain_B.md` (reaction delay τ*) | M4 → D4 (gate), then Combine layer | not run |
| **X1 Who leads whom** — transfer entropy WR ↔ CB | `analisis/60_ideas_locas.md` §1 | M5, robustness check inside D4 | not run |
| **X12 Hip flip** — `o` − `dir` during transitions | `analisis/60_ideas_locas.md` §12 | M3 → D1, D2 | not run |
| **X13 Optimal cushion** — cushion vs speed (fielder positioning) | `analisis/60_ideas_locas.md` §13 | M10 → D5 | not run |
| **X14 Checkable ghosts** — CB ghost conditioned on Combine profile | `analisis/60_ideas_locas.md` §14 | after D4 only (needs mirror-lag model) | later |
| **X11 Predictability** — backpedal entropy | `analisis/60_ideas_locas.md` §11 | optional add-on to M2 | later |
| **N6 Position converts** — CB vs S from movement | `analisis/80_research_ideas.md` N6 | M11 → D6 | not run |
| **N4 / F10 Age adjustment** | `analisis/80_research_ideas.md` F10, N4 | D7 | not run |
| **P1 Tracking beyond draft slot** | `analisis/80_research_ideas.md` P1 | D0 (key finding) | not run |
| Red-team DB transfer results (top speed 0.21, braking −0.04, tracked 40 ≈ 0) | `analisis/30_red_team.md` | baseline for D2 (we expect the break/reaction drills to do better) | prior result |

New in this plan (not in the repo before): M1 Break-on-Ball, M2 plant-and-drive, M6 safety range, M7 zone depth discipline, M8 closing speed, M9 play-text coverage line.

## 4. Lessons carried over from the O-line project
1. **Measurables may say nothing within position** while draft slot does → always report pick as the baseline and test "beyond pick".
2. **Team/scheme can dominate** (OL: 78% of set-depth variance between teams) → every DB metric is reported raw and **team-adjusted**, and conditioned on coverage (man vs zone, assignment).
3. **Symptom vs trait:** check within-player play-level links before calling a metric a skill.
4. **Per-play outcomes are noisy for per-player ratings** (OL duel rating on pressure 0.03) → prefer geometric/timing outcomes measured on the player himself.
5. **Reliability gate first** (split-half by game parity ≥ 0.5) — before any Combine link.

## 5. Proposed metrics (named, one-sentence rules)
| ID | Metric | Rule | Needs partner? | Combine twin | Source |
| --- | --- | --- | --- | --- | --- |
| **M1** | **Break-on-Ball time** | ms from `pass_forward` until the DB's longitudinal acceleration first exceeds 2 yd/s² toward his new direction (or his speed starts rising), on targeted-area plays | no | BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL, TRANSITION_45_REACTION (react to a cue) | **new** |
| **M2** | **Plant-and-drive (transition) time** | in a backpedal (moving toward own goal at ≥ 2 yd/s), time from peak backward speed to ≥ 2 yd/s forward, plus speed lost in the turn | no | backpedal drills, W drill, Teryl Austin | new; repo X12 related |
| M3 | Hip-flip index | duration of `|o − dir|` > 60° during the transition; turn rate | no | backpedal + 45/90 drills | repo X12 (caveat: `o` quality) |
| **M4** | **Mirror lag** | delay (ms) at which CB heading best copies the WR's, snap → throw | rookie WR | box / W / reaction drills | repo L1 |
| M5 | Who leads whom | net transfer entropy WR ↔ CB | rookie WR | — | repo X1 (robustness only) |
| **M6** | **Safety range** | yards covered and peak speed from `pass_forward` to `pass_arrived` for DEEP_* assignments; team- and coverage-adjusted | no | 40, gauntlet, W | new |
| M7 | Zone depth discipline | DB depth at `pass_forward` minus the mean for his assignment (DEEP_THIRD_* etc.); mean = style, SD = consistency | no | — | new |
| M8 | Closing speed to tackle | DB speed and accel in the 1 s before `first_contact`/`tackle` on tackles he makes | no | 40, 10-yd split, gauntlet | new |
| **M9** | **Play-text coverage line** | per coverage snap: named on incompletions (PBU proxy), INTs, named as tackler after a catch (catch-allowed proxy); EPA on those plays | no | — | new (Byanna-style text mining) |
| M10 | Cushion as hidden speed | cushion vs own speed within position and coverage; does the slow CB play off? | no | 40 | repo X13 |
| M11 | Role from movement | does the Combine movement profile predict CB vs S vs slot usage? | no | all DB drills | repo N6 (position converts) |

Bold = recommended first.

## 6. Tests and gates (go / no-go)
| Test | What | Gate | Why it matters |
| --- | --- | --- | --- |
| **D0 key finding** | measurables vs starts / snaps / M9 rates, within CB / S, with and without pick | CI excludes 0 after BH | does the O-line story ("Combine adds nothing beyond pick") repeat? |
| **D1 reliability of game metrics** | split-half of M1, M2, M6, M7, M8 (raw and team-adjusted) | ≥ 0.5 | nothing goes forward otherwise |
| **D2 drill → game transfer** | Combine break/reaction/backpedal features → M1, M2 within position, weight-controlled, BH | any \|ρ\| ≥ 0.3 surviving BH | the best-matched drill↔game pair in the dataset; if this fails, no drill transfers |
| **D3 metric → outcome** | M1/M2/M6 vs M9 coverage line and team pass EPA when in coverage, within-player symptom check | ρ survives team adjustment | shows the metric is football-relevant |
| **D4 L1 gate** | clean duels; split-half of CB mirror lag | ≥ 40 CB with ≥ 15 duels and ≥ 0.5 | decides the lead line of the submission |
| D5 cushion | M10 within position + coverage | CI excludes 0 | quick, coach-usable |
| D6 role | M11 classification CB vs S (player-level CV) | AUC beyond size + 40 | scouting use: who can play where |
| D7 age | F10 for DBs: age vs game speed/M1 beyond 40 | as F10 | development angle |

## 7. Model (target design, mirrors O-line)
1. **Expected-movement layer:** each game metric minus its context cell (assignment × alignment × coverage type × down/distance × pass length), then team-adjusted (random team effect or within-team demeaning).
2. **Player layer:** shrunken player ratings for M1, M2, M6 (and M4 if D4 passes), split-half reliability reported.
3. **Combine layer:** drill kinematics recomputed from x,y (same SG filter) + size + 40, **baseline = position + size + pick**; player-level CV, permutation test. Output: "expected Break-on-Ball / transition time from the Combine" card per prospect, with what remains = "reading".

## 8. Work plan
| Step | Script (to write) | Output |
| --- | --- | --- |
| 1 | `db/src/00_build.py` — DB players, coverage rows, frames around snap / pass_forward / pass_arrived / tackle, DB drill features (phases: backpedal, plant, drive) | caches in `data/interim/db/` |
| 2 | `01_key_finding.py` — D0 | `results/01_*.csv` |
| 3 | `02_game_metrics.py` — M1, M2, M6, M7, M8 + D1 reliability | `results/02_*.csv` |
| 4 | `03_drill_transfer.py` — D2 | `results/03_*.csv` |
| 5 | `04_playtext.py` — M9 attribution + D3 | `results/04_*.csv` |
| 6 | `05_mirror_lag.py` — D4 (shared with L1) | `results/05_*.csv` |
| 7 | `06_cushion_role_age.py` — D5–D7 | `results/06_*.csv` |
Reuse `oline/src/common.py` helpers (copy or import); keep the same `save()` convention.

## 9. How the NFL evaluates DBs (context, general knowledge — verify before citing)
- Film grades and charting (e.g., PFF coverage grades), **targets, catches and yards allowed per coverage snap**, passer rating allowed, forced-incompletion rate, missed tackles.
- Tracking-based: NGS publishes speed and Combine athleticism scores; league/teams use tracking for separation and coverage responsibility models. BDB 2021 (pass defense) and 2026 (pass coverage impact) winners built defender-coverage metrics — read their writeups for metric ideas and to avoid duplicating them.
- Our gap vs those: we have **no ball and no non-cohort receivers**, so we lean on the DB's own movement around throw events, rookie duels, and play-text attribution.

## 10. Risks
- **Attribution:** play text names a defender on only part of the plays; last-name collisions need care (match within team + game).
- **Event timing:** `pass_forward` / `pass_arrived` frames may be off by a frame or two; use ±1 frame sensitivity.
- **Zone vs man:** M1/M2 mean different things in each → always conditioned.
- **Small groups:** S split into SS/FS gives ~20 players each; may need to pool safeties.
- **`o` (orientation) quality** for M3 unknown → check before using.
- **Drill attempts:** most DB drills have 1–2 attempts → Combine-side reliability is the likely bottleneck (braking reliability 0.28–0.41 overall).

## 11. Findings log (append; newest last)
- 2026-12-05 — Plan written; data checks in §2 done (no ball rows; events present; play text names the DB on 5,071 pass plays).
