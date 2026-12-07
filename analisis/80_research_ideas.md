# Research ideas — index for agents (BDB 2027)

> **Read this first if you are a new Claude instance (or a new teammate).**
> It is the single map of every idea in the repo: what it asks, how to test it, its gate, its status, and where the evidence lives.
> Older docs in `analisis/` are in Spanish and keep the detail; this file is the English index over them.
> Mirror of the Claude Doc "NFL Big Data Bowl 2027 — Research Ideas" (https://claude.ai/artifact/DcZxQLJUcFNAKFMEYV6gQZ), restructured for machine reading. **The repo copy is the source of truth from 2026-12-05 on.**

## 0. Ground rules (apply to every idea)

| Rule | Why |
| --- | --- |
| Recompute speed / acceleration / heading from `x,y` with one Savitzky–Golay filter (w=7, poly 2, dt=0.1) in **both** Combine and game data | Vendor `s`, `a`, `dis` are built differently in the two files (see F1) |
| Compare players **within position** (demean by position) | Pooled results are confounded by position (e.g., tackles vs guards) |
| Every metric gets **split-half reliability** (by game-id parity) before it is used | A metric that is not stable cannot predict anything |
| Report effect + bootstrap 95% CI over players; BH-correct families of tests | Many small samples, many tests |
| Control for **draft pick** when asking "does tracking add anything?" | The market already prices a lot (see F9, O-line K1) |
| **Aggregates only**, no player names in committed outputs | Competition data is not redistributable |
| Do not push; commit only when the user asks | User preference |

Status legend: `TESTED-GO` passed its gate · `TESTED-NO-GO` failed its gate · `PARTIAL` some evidence, gate not run · `IDEA` untested · `DROPPED` rejected, reason kept.

## 1. Competition in one paragraph

Link 10 Hz Combine tracking to regular-season NFL performance in a way teams can act on. Scoring: football value 30%, data science 30%, writing 20%, visuals 20%. Limits: ≤ 2,000 words, < 10 figures/tables. **Deadline: 2027-01-06.**
Data: one cohort of 510 players (2023–2025 draft classes). Every player has Combine tracking; game tracking covers **only cohort players**, so teammates/opponents appear only if they are also cohort rookies. `player_play` has per-play outcomes (separation, get-off, pressure). `players.csv` has draft round/pick, **not** drafting team. Details: `analisis/00_competition_overview.md`, `analisis/01_data_audit.md`.

## 2. Established facts (cite these; do not re-derive)

| ID | Fact | Number | Source |
| --- | --- | --- | --- |
| F1 | Vendor columns differ between files | `s` with extra decimals 78% Combine vs 0% game; `dis` off by 0.21 vs 0.003 yd; vendor `a` p99 7.4 vs 5.3 yd/s² | EDA §5, `analisis/30_red_team.md` |
| F2 | Fair braking comparison | only 0.9% brake harder in a typical hard game play than their best Combine rep (naive says 95%) | red team |
| F3 | Combine rarely tests stopping from speed | 137 / 510 have any Combine braking starting ≥ 7 yd/s | red team |
| F4 | Combine braking reliability | 0.28–0.41 across drills vs 0.88 in games; most drills have one attempt | red team, EDA §4 |
| F5 | Top speed transfers | Spearman ρ: WR 0.63, DL 0.64, DB 0.25, OL 0.16 (n.s.) | EDA §8 |
| F6 | Tracked 40 adds beyond stopwatch + weight | only WR: partial ρ 0.36 [0.10, 0.55], n = 64 | red team |
| F7 | WR separation not predicted by Combine | \|r\| ≤ 0.16 once weight controlled; weight alone ρ −0.54 | pilots, red team |
| F8 | Usable sample (≥ 50 REG plays) | WR 69, DB 79, DL 88, OL 77, TE 23 | EDA §6 |
| F9 | Draft context | 127 undrafted; `ngs_final_score` vs pick ρ −0.67; 40 time vs pick ρ −0.02 (n = 383) | data check |
| F10 | Age | not related to Combine drills (all \|ρ\| < 0.09); age vs pick ρ 0.31; younger rookies hit higher game top speed than 40 + weight predict, ρ −0.16 (p 0.008, n 260), −0.14 controlling pick + playing time; no year-1→2 growth | quick check (vendor speed) |
| F11 | **Do not use:** "game positions are 3.4× noisier" | did not reproduce | EDA |

## 3. Ideas — one block each

Fields: **Q** football question · **M** method · **G** go/no-go gate · **S** status · **E** evidence / files · **R** main risk.

### L1 — El Espejo: rookie WR vs rookie CB mirror lag
- **Q** When a rookie CB trails a WR, is it body (fixed by the weight room) or reading (fixed by film)?
- **M** Pair each cohort WR with nearest opposing cohort CB, snap→throw. Mirror lag = delay (ms) at which CB heading best copies WR heading (lagged correlation; pigeon flocks). Model lag ~ context + WR + CB; explain the CB part with Combine profile ("body"), remainder = "reading". Link lag → separation, EPA.
- **G** ≥ 40 CBs with ≥ 15 clean duels **and** split-half ≥ 0.5.
- **S** `PARTIAL` — 2,419 tight duels, 96 WR, 88 CB, 820 pairs, 39 CBs with ≥ 15 duels before cleaning (borderline). Lag not built.
- **E** `analisis/70_lineas_finales.md`, `analisis/60_ideas_locas.md`, EDA §9.
- **R** Combine braking reliability 0.3–0.4 ⇒ "body" share likely small; "lag is mostly reading" is an acceptable result.

### L2 — La Migración: rookie learning curves
- **Q** Does the Combine predict where a rookie starts, or how fast he improves?
- **M** Per-route straightness, time to break, route-to-route consistency over blocks of games; growth model (intercept + slope per player); test Combine → intercept vs slope (young storks learning migration).
- **G** ≥ 50 WRs with ≥ 3 blocks of 4 games and ≥ 10 routes per block; slope variance > 0.
- **S** `IDEA`.
- **E** `analisis/70_lineas_finales.md`.
- **R** Survivorship: players who stall stop playing — keep them in the model.

### L3 — La Bandada: the O-line as one unit
- **Q** Which rookie linemen lag the line and open the gap to pressure, and could the Combine flag them?
- **M** Mirror lag between adjacent cohort OL in pass pro; traffic-wave amplification; link to `pressure_allowed`.
- **G** ≥ 30 adjacent pairs with ≥ 30 shared pass snaps.
- **S** `TESTED-NO-GO` (core tested in `oline/src/06_l3_core.py`: heading lag degenerate for OL, lateral lag not stable 0.28, no traffic wave vs shuffled null, Combine link did not replicate on the full sample; small real effect: ≥ 0.3 s start gap between neighbours → pressure 10.6% → ~15.5%). Gate: — 50 pairs, **20 with ≥ 30 snaps**, 15 with ≥ 100. Lateral-velocity sync is stable (split-half 0.63, 14 pairs) and leans toward less pressure (ρ −0.31, p 0.18) but n is too small. Looser rule (< 2.5 yd at snap) gave 31 pairs — passes by one, not robust.
- **E** `oline/src/04_line_pairs.py`, `oline/results/04_line_pairs.csv`, `oline/README.md`.

### OL — O-line project (Combine → pass protection)
Full project, model and results live in **`oline/README.md`**. Summary for the index:
- **K1 key finding (`TESTED`)**: within position (T/G/C), **no Combine measurable predicts pass-block pressure** (all CIs cross 0 after BH), but **draft pick does** (ρ +0.33 [0.07, 0.56] on mean pressure probability; +0.36 [0.10, 0.59], q 0.04 on pressure over expected). Measurables predict starts only through pick.
- **A duels (`TESTED-NO-GO` as a pressure rating; `PARTIAL` as geometry)**: 5,774 OL–DL rookie duels, 66 OL / 73 DL with ≥ 10. Rating on pressure is not stable (split-half 0.03); rating on **DL penetration** is (0.39, SB 0.56). Reach gap (arm length difference) ≈ 0.
- **C drill transfer (`TESTED-NO-GO`)**: game pass-set features are very stable (0.76–0.92) but no drill feature survives BH (13 of 120 tests p < 0.05 vs 6 expected).
- **S set style (`TESTED-NO-GO` as a trait)**: deeper sets ↔ more pressure (ρ +0.50) but ≈ 0 within team and a within-player symptom; 78% of set-depth variance is between teams.
- **R pick robustness**: holds for drafted only, within team (0.43), mostly tackles; drops to 0.21 (n.s.) controlling snaps. **Any OL metric must be team-adjusted.**

### DB — Defensive backs project (plan)
Plan, metrics and gates in **`db/README.md`** (status `IDEA`). Leads: Break-on-Ball time (reaction after `pass_forward`, twin of the backpedal-and-break drills), plant-and-drive transition time, safety range, play-text coverage line, plus L1. Game tracking has **no ball rows**; play text names the DB on 5,071 pass plays.

### Fallback — What the Combine actually measures
- **Q** Which Combine numbers should a scout trust, what drill is missing, and after how many snaps does game data outweigh the Combine?
- **M** Reliability on both sides; coverage map of game movements the Combine never samples (stopping from ≥ 7 yd/s); transfer ladder by capacity; crossover snap count N*.
- **S** `PARTIAL` — most evidence already in pilots + red team (F1–F7). Lowest risk, least "wow".

### P — "Priced In" (Massey & Thaler; Szekely et al.)
| ID | Q | M | Feasible | S |
| --- | --- | --- | --- | --- |
| P1 Tracking beyond draft slot | Does a tracked trait predict NFL performance once pick is known? | partial corr / regression on trait \| pick, position | yes (`draft_overall_pick`) | `PARTIAL` (OL: no; WR 40: yes, F6) |
| P2 Shrinkage card | How much to trust one Combine rep? | Kelley shrinkage to position mean, weight = drill reliability | yes | `IDEA` |
| P3 Coin-flip benchmark | Pairwise ranking accuracy vs the draft order's ~52% | pairwise accuracy | yes | `IDEA` |
| P4 Value over slot | Cheap traits that pay off | residual of performance vs expected by pick | yes, small n | `IDEA` |
| P5 Survivorship | Are we only measuring players who got snaps? | hurdle model: P(plays) then performance \| plays | yes | `IDEA` |
Notes: Szekely R² 0.17 for snaps is the bar to beat. Drill skippers are not random (top prospects skip more) ⇒ complete-case analysis is biased toward later picks.

### N — New angles (teams, market)
| ID | Q | Blocker / note | S |
| --- | --- | --- | --- |
| N1 Trait pricing | Which traits does the draft overpay / ignore? Coefficient on pick (price) vs on performance (value), within position | none; 40 vs pick ρ −0.02; `ngs_final_score` vs pick −0.67 (mostly college production −0.56) | `IDEA` — recommended 2nd chapter |
| N2 Team preferences | Do teams draft for speed vs size? | no drafting team; rookie-season team proxy ~15 per team (3–21) ⇒ shrink to league | `IDEA`, weak |
| N3 Combine risers / fallers | Does a strong Combine move stock, and do risers deliver? | needs external mock-draft data; rules unchecked | `IDEA`, blocked |
| N4 Age adjustment | Is a younger prospect with the same tracking a better bet? | see F10; validate age-adjusted Combine vs raw on game speed / performance | `PARTIAL` |
| N5 Small schools | Is tracking worth more for less-seen prospects? | `college_conference` | `IDEA` |
| N6 Position converts | Do movement profiles predict who switches position? | `combine_position` vs `nfl_position` | `IDEA` |
| N7 NFL score benchmark | Does tracking beat `ngs_final_score`? | — | `IDEA` |

### X — Cross-domain catalog ("ideas locas", detail in `analisis/60_ideas_locas.md`)
| # | Idea | Source domain | Football question | Feasibility | S |
| --- | --- | --- | --- | --- | --- |
| X1 | Who leads whom | fish schools (transfer entropy) | In a WR–CB duel, whose movement drives the other's? | medium | `IDEA` |
| X2 | Mirror lag / OL flock | pigeon flocks | ms of reaction delay | high | feeds L1, L3 |
| X3 | Learning a route | young storks | how fast does route running settle? | high | feeds L2 |
| X4 | Hidden athleticism | factor rotation | athletic factor drills miss but games show? | medium | `IDEA` |
| X5 | Self-fulfilling prophecy | causal inference | do high picks get snaps because they are high picks? | medium, needs instrument | `IDEA` |
| X6 | Sim-to-real gap | robotics (RMA) | how much does a skill degrade with opponents? | low, framing | `IDEA` |
| X7 | Traffic waves | phantom jams | does one slow lineman's delay grow down the line? | medium | `TESTED-NO-GO` (06 T5) |
| X8 | Movement "notes" | NMF on music | is each rep a mix of a few basic parts? | high | `IDEA` |
| X9 | Behavior atlas | MotionMapper | full map of game movement types; which does the Combine cover? | medium | `IDEA` |
| X10 | Decision timing | dPCA | when does the WR "decide" the break? | low | `IDEA` |
| X11 | Predictability | permutation entropy | are the best route runners less predictable? | high | `IDEA` |
| X12 | Hip flip | body orientation | CB hip-turn speed | low (only `o`) | `IDEA` |
| X13 | Cushion | baseball fielder positioning | does CB pre-snap depth hide speed? | medium | `IDEA` |
| X14 | Checkable ghosts | counterfactual players | what would an average rookie have done here? | medium | `IDEA` |

### D — Dropped (do not redo)
| Idea | Reason |
| --- | --- |
| U1 portable movement signature | the "signature" was mostly the vendor speed column differing between files |
| U2 maneuver ghosts (first form) | no way to validate against an outcome; reworked as X14 |
| U3 talent × system fit | ~15 players per team split by scheme: too thin |
| Same route, two fields | Combine routes have no defender; too few clean matches |
| DL get-off over expected | game snap timing too noisy for a per-player residual |
| "95% of game braking is never tested" | came from the vendor acceleration column; did not hold with recomputed values |
| "Combine tracking is 3.4× noisier" | did not reproduce (what holds is F1) |
| OL duel rating on pressure | split-half 0.03 (`oline/results/02_duel_reliability.csv`) |
| OL drill → game pass-set transfer | nothing survives BH (`oline/results/03_drill_transfer.csv`) |

## 4. Recommendation and ranking

Lead with **L1** if it passes its gate; add **N1 trait pricing** as chapter 2. If L1 fails: Fallback + N1. The O-line project's K1 result ("market prices OL; measurables do not") is a strong supporting section for N1.

| Line | Novelty | Data risk | Coach/FO value | Kaggle-only | Effort |
| --- | --- | --- | --- | --- | --- |
| L1 El Espejo | high | medium (gate borderline) | high | yes | high |
| L2 La Migración | high | medium | high | yes | high |
| L3 La Bandada | high | **failed gate** | medium | yes | medium |
| OL project | medium | low (done) | medium-high | yes | low-medium |
| Fallback | medium | low | medium | yes | low |
| N1 Trait pricing | medium | low | high | yes | low |
| N2 Team preferences | medium | high | medium | proxy only | low |
| N3 Combine risers | high | high (external data) | high | no | medium |

## 5. Next steps (in order)
1. L1 gate: build mirror lag on the 2,419 WR–CB duels, clean, split-half per CB.
2. N1 trait pricing: price and value coefficients per trait and position, pick as control.
3. P3 coin-flip benchmark: pairwise accuracy of tracking vs draft order.
4. L2 gate: WRs with ≥ 3 blocks of games.

## 6. Open questions (need the user)
- External data (mock drafts, big boards, nflfastR): allowed by the Kaggle rules? Unverified.
- Drafting team: allowed source, or stay with the rookie-season proxy?
- Outcome per position: EPA, separation, snaps, pressure?
- Drill skippers: imputation vs explicit "skipped" indicator?

## 7. What past winners look like
Recipe: **one named metric** from tracking, a one-sentence rule, validated (stable + linked to outcomes), turned into a player/team ranking with a stated coaching use.

| Year | Theme | Winner | Metric |
| --- | --- | --- | --- |
| 2022 | Special teams | punt returner decision-making (student team) | right call: return / fair catch / let bounce |
| 2023 | Linemen on pass plays | "Between the Lines: How Do We Measure Pressure?" (U of Toronto) | continuous frame-by-frame pressure |
| 2024 | Tackling | "Uncovering Missed Tackle Opportunities" | tackle prob > 75% for ≥ 0.5 s without a tackle |
| 2025 | Pre-snap | "Exposing Coverage Tells in the Presnap" (NYU) | pre-snap defender movement revealing coverage |
| 2026 | Pass defense | solo entry (Rice) | defender pass-coverage impact |
| 2027 | Combine → NFL | this year | pre-draft traits tied to NFL success |

Lessons: name the metric ("mirror lag"; trait pricing needs a short name); show reliability first; Combine is the hook, game data the proof; no names in public plots beyond what rules allow. 2020–2021 left out (winners not confirmed). Sources: NFL Football Operations, Kaggle discussions, university news (Rice, NYU).

## 8. File map
| Need | Go to |
| --- | --- |
| Rules, data audit | `analisis/00_*`, `analisis/01_*` |
| Papers | `analisis/02_*`–`05_*` |
| Pilots / red team code | `scripts/pilots/`, `scripts/redteam/`, `scripts/envelope/` |
| Red team verdicts, judge panel | `analisis/30_red_team.md`, `analisis/31_judge_panel.md` |
| Final lines L1–L3 | `analisis/70_lineas_finales.md` |
| Crazy-ideas catalog | `analisis/60_ideas_locas.md` |
| EDA | `eda/01_eda.ipynb` |
| O-line project (code, results, model) | `oline/README.md` |
| Defensive backs plan | `db/README.md` |
| Data paths | `scripts/paths.py` (`BDB_DATA`, `BDB_INTERIM`) |
| Python deps | `requirements.txt` |
