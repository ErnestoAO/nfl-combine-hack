# NFL Big Data Bowl 2027 - Data audit (01)

Method: DuckDB over raw CSVs (NA parsed as null); all numbers below are computed, not assumed. "REG" = games.season_type == REG. "cpos" = combine_position (DB/DL/OL/WR/TE); "pos" = players.nfl_position.

## 0. Headline
- The whole dataset is ONE cohort of **510 players** (draft classes 2023: 160, 2024: 177, 2025: 173). Every cohort player has combine tracking (510/510). Every table (players, combine_results, player_career_successes, player_play) is keyed on the same 510 ids; no extra ids anywhere.
- Game tracking contains **only cohort players** (497 of 510 ever appear; 0 non-cohort ids). It has NO teammates/opponents/ball: median 1 / 3 / 4 tracked players per play in 2023 / 2024 / 2025 (max 6 / 10 / 11). Relational features (separation, coverage, pass-rush win) must come from the precomputed `player_play` columns, not from tracking.
- Game tracking covers rookie season onward only (draft_year = first NFL season). No college data.
- Effective N for a "combine tracking -> NFL tracking/performance" study is ~25-90 per position group with >=50 REG plays (table 5). Small. Pooled across positions ~320 players with >=50 REG plays out of 510.

## 1. Files, columns, dtypes, %NA
| file | rows | notes |
|---|---|---|
| combine_results | 510 | 1 row/player |
| combine_tracking | 463,189 | 431,094 PLAYER + 32,095 BALL rows |
| game_tracking_2023 / 2024 / 2025 | 3,665,443 / 7,827,944 / 11,160,903 | 10 Hz |
| games | 1,002 | 334 games per season (49 PRE, 272 REG, 13 POST) |
| players | 510 | |
| player_play | 314,197 | 1 row per (game, play, cohort player); offense+defense plays only |
| player_career_successes | 510 | |

**combine_results** (%NA): draft_year int 0; nfl_id int 0; combine_position str 0; combine_height dbl 0; combine_weight int 0; hand_size 0; arm_length 0; wing_span 0; ten_yd_split dbl 16.7; forty dbl 16.9; vertical dbl 14.1; broad_jump int 17.1; three_cone dbl 64.7; short_shuttle dbl 60.6; bench_reps int 62.4; ngs_athleticism_score int 0; ngs_college_production_score int 0.2; ngs_final_score int 0.2.

**combine_tracking** (0% NA everywhere): draft_year, event_id (str; 1 event = 1 player-attempt, 6,310 events, 0 events with >1 player), nfl_id, entity_type {PLAYER, BALL}, time (timestamp), drill_type, drill_name, attempt, x, y, s, a, dis, dir. **No `o` (orientation) column.**

**game_tracking_YYYY** (all seasons identical schema): game_id, play_id, nfl_id, time, x, y, s, a, dis, o, dir (all 0% NA), event (93.4% NA; only populated on event frames).

**games**: game_id, game_key, season, season_type {PRE, REG, POST}, week, home_team_abbr, visitor_team_abbr (0% NA).

**players**: nfl_id, display_name, draft_year, nfl_position, birth_date, college_name, college_conference (0% NA); draft_round / draft_pick_within_round / draft_overall_pick 24.9% NA (127 undrafted free agents).

**player_career_successes**: nfl_id, career_offensive_snaps, career_defensive_snaps, career_special_teams_snaps, career_games_active, career_games_started, ap_all_pro_1st_team, ap_all_pro_2nd_team, pro_bowl_original_ballot (0% NA, 510 rows).

**player_play** - all 61 columns (dtype, %NA overall):
- Keys/context (0% NA unless noted): game_id, play_id, team_abbr, nfl_id, lined_up_position (str, 0.4%), play_description, quarter, down, yards_to_go, possession_team, yardline_side (1.3%), yardline_number, game_clock, pre_snap_home_score, pre_snap_visitor_score, play_direction (0.02%), pre_snap_home/visitor_team_win_probability, home_team_win_probability_added, visitor_team_win_probility_added (sic), expected_points_added, expected_points, offense_formation (1.7%), receiver_alignment (1.5%), pass_result (C/I/S/R/IN/blank), pass_length (41%), play_nullified_by_penalty (Y 12,490 rows), penalty_yards (93%), pre_penalty_yards_gained, yards_gained.
- Team coverage: team_coverage_man_zone (12.4% NA; ZONE 197,851 / MAN 77,427), team_coverage_type (COVER_3/1/4/2/6/0/2_MAN/PREVENT).
- Offense: in_motion_at_ball_snap (bool, 50% NA, only offense), target (bool), rec_yards (98% NA), rush_yards (99.99% NA), yards_after_catch, fumble, fumble_lost, route_ran (83% NA; GO, HITCH, CROSS, IN, OUT, POST, CORNER, SLANT, FLAT, SCREEN, WHEEL, ANGLE), separation_at_pass_forward (85% NA, range 0.09-22.8 yd, median 2.6), cushion (67% NA, 0.5-20.3 yd, median 6.0, defined for WR/TE/DB/LB), expected_yards_after_catch (97% NA).
- OL pass-block metrics: dropback_duration, extended_sack_allowed, pass_rushers_encountered, pressure_allowed (bool; True 4,974 / False 55,829), sack_allowed, peak_pressure_probability_allowed (0-1), time_to_pressure_allowed (98% NA), quick_pressure, unblocked_pressure.
- Defense: blitzing (bool; 36% NA, True 36,973), player_get_off (DL only, 0.004-2.0, median 0.96), sack, tackle, assist, caused_forced_fumble, recovered_fumble, tackle_for_loss (tackle-family 96% NA = NA when no event), time_to_pressure, time_to_qb_hurry (98.8% NA), coverage_assignment, coverage_assignment_at_snap (77% NA; MAN, NO_ASSIGNMENT, CURL_FLAT_*, DEEP_THIRD_*, QUARTERS_*, DEEP_HALF_*, HOOK_CURL_*, FLAT_*, HOLE, DEEP_FREE, PREVENT).

**player_play % non-null by position group** (all plays in file; REG+PRE+POST; position = nfl_position grouped):
| metric | OL (107.7k rows) | DB (84.2k) | DL (46.9k) | WR (42.8k) | LB (22.0k; n=3 players) | TE (10.4k) |
|---|---|---|---|---|---|---|
| route_ran | 0 | 0 | 0 | 100 | 0 | 100 |
| separation_at_pass_forward | 0 | 0 | 0 | 88 | 0 | 88 |
| cushion | 0 | 59 | 0 | 95 | 21 | 79 |
| expected_yards_after_catch | 0 | 0 | 0 | 17 | 0 | 16 |
| rec_yards / YAC | 0 | 0 | 0 | 12 | 0 | 12 |
| in_motion_at_ball_snap | 97 | 0 | 0 | 97 | 0 | 96 |
| pressure_allowed / sack_allowed / pass_rushers_encountered / dropback_duration | 56 | 0 | 0 | 0 | 0 | 5 |
| peak_pressure_probability_allowed | 53 | 0 | 0 | 0 | 0 | 4 |
| time_to_pressure_allowed | 5 | 0 | 0 | 0 | 0 | 0 |
| blitzing | 56 | 59 | 54 | 100 | 57 | 100 |
| player_get_off | 0 | 1 | 63 | 0 | 63 | 0 |
| unblocked_pressure / sack | 0 | 58 | 54 | 0 | 57 | 0 |
| quick_pressure / time_to_pressure / time_to_qb_hurry | 0 | 0 | 5 | 0 | 6 | 0 |
| tackle/assist/TFL/FF (non-null=event occurred) | 0 | 9 | 6 | 0 | 6 | 0 |
| coverage_assignment (_at_snap) | 0 | 50 (49) | 43 (42) | 0 | 49 | 0 |
| team_coverage_type/man_zone | 86 | 86 | 83 | 96 | 87 | 96 |
Notes: the "DL" group includes OLB/EDGE rushers (lined_up_position EDGE or INTERIOR_LINE); 'sack','unblocked_pressure' non-null = pass-rush/coverage snaps. Event totals in cohort: targets WR 8,093 / TE 1,733; OL pressures allowed 4,931 (OL), sacks DL 232 / LB 168 / DB 37; tackles DB 4,848, DL 1,502, LB 846. Only 1 RB, 1 FB in the whole cohort -> no RB research possible (no RB-position players; combine has no RB group at all).

## 2. Cohort
- players = combine_results = combine_tracking = 510 unique nfl_id (no duplicates; draft_year consistent between players and combine_results).
- Unique nfl_id in game tracking: 2023 = 156, 2024 = 318, 2025 = 448 (497 unique overall; 13 never appear).
- draft_year x season in game tracking (players with >=1 frame): 2023 class: 156/146/125 in 2023/24/25; 2024 class: 172/159 in 2024/25; 2025 class: 164 in 2025.
- draft_year: 2023 = 160, 2024 = 177, 2025 = 173. draft_round: R1 38, R2 59, R3 59, R4 59, R5 62, R6 50, R7 56, UDFA 127.
- nfl_position (players): WR 106, CB 60, G 51, T 50, DT 47, TE 42, DE 36, OLB 30, SS 28, FS 25, C 20, DB 5, NT 5, ILB 2, RB 1, MLB 1, FB 1.
- combine_position: DB 122, OL 121, DL 118, WR 107, TE 42. Mapping: DB = CB 60/SS 28/FS 25/DB 5/ILB 2/MLB 1/RB 1; DL = DT 47/DE 36/OLB 30/NT 5; OL = G 51/T 50/C 20; TE = TE 41/FB 1; WR = WR 106/TE 1. **No LB or RB group exists in the cohort** (combine_position is coarse; "EDGE" can only be derived via player_play.lined_up_position).
- Top colleges' conferences: SEC 142, Big Ten 96, ACC 81, Big 12 71, Pac-12 44.
- Overlap combine tracking AND >=1 game-tracked play: 497/510 (97.5%). By cpos: DB 118/122, OL 120/121, DL 115/118, WR 106/107, TE 38/42. By class: 2023 158/160, 2024 175/177, 2025 164/173. The 13 with 0 plays: 2 CB, 1 DE, 1 FS, 1 G, 1 ILB, 2 OLB, 4 TE, 1 WR.

## 3. Combine tracking
- Sampling: 100 ms (10 Hz) for every drill (424,784 consecutive-frame diffs of 100 ms; the other 32,095 zero-diff rows are BALL rows sharing a timestamp with the player). entity_type: PLAYER 431,094 rows (510 players), BALL 32,095 rows (only in SKILL_DRILLS_WR 23,975 and SKILL_DRILLS_TE 8,120; 54 players; ball rows carry the receiving player's nfl_id). No duplicate (event_id, nfl_id, attempt, time) keys. Dates: 2023-03-02..05, 2024-02-29..03-03, 2025-02-27..03-02.
- Players per drill_type: FORTY_YARD_DASH 418, THREE_CONE_DRILL 160, SHORT_SHUTTLE 170, SKILL_DRILLS_WR 107, _DB 122, _DL 114, _OL 121, _TE 42, _LB 4. Frames: 41,500 / 15,951 / 11,690 / 120,383 / 94,623 / 77,428 / 61,129 / 37,222 / 3,263. Each player has 5-16 distinct drill_names (median 9).
- **40-yd dash, 3-cone and short shuttle ARE tracked**, but only for those who ran them (40: 418 of 424 with a result; 3-cone 160 of 180 results, +10 tracked without a result; shuttle 170 of 201 results, +10 extra). Frames per attempt ~52 (40: 5.0 s median; 10 Hz => 0.1 s resolution of start time; useful for reconstructing speed curves/splits, not for timing precision).

Per drill (players / attempts / frames / median seconds per attempt; positions; years). drill_name = drill_type unless otherwise listed:
| drill_type | drill_name | players | attempts | frames | med s | positions (players) |
|---|---|---|---|---|---|---|
| FORTY_YARD_DASH | FORTY_YARD_DASH | 418 | 793 | 41,500 | 5.0 | DB 102, DL 93, OL 95, TE 34, WR 94 |
| THREE_CONE_DRILL | THREE_CONE_DRILL | 160 | 203 | 15,951 | 7.8 | DB 24, DL 45, OL 48, TE 19, WR 24 |
| SHORT_SHUTTLE | SHORT_SHUTTLE | 170 | 223 | 11,690 | 5.0 | DB 28, DL 38, OL 54, TE 21, WR 29 |
| SKILL_DRILLS_WR | GAUNTLET_DRILL | 107 | 200 | 18,265 | 9.1 | WR |
| | SLANT_ROUTE_LEFT | 107 | 110 | 5,320 | 4.2 | |
| | DAGGER_ROUTE_LEFT | 107 | 115 | 9,917 | 6.3 | |
| | CURL_ROUTE_RIGHT | 103 | 110 | 7,993 | 5.5 | |
| | SLOT_STRIKE_ROUTE_LEFT | 101 | 102 | 8,457 | 6.1 | |
| | OVER_SHOULDER_ADJUST | 100 | 101 | 8,703 | 6.3 | |
| | COMEBACK_ROUTE_RIGHT / GO_ROUTE_RIGHT / SLOT_SAIL_ROUTE_RIGHT / RED_ZONE_FADE_RIGHT | 98 each | 110/105/106/112 | 9,266/9,843/9,524/6,256 | 5.3/7.1/6.8/4.3 | |
| | POST_CORNER_ROUTE_RIGHT | 96 | 110 | 10,517 | 7.0 | |
| | POST_CORNER_ROUTE_LEFT | 70 | 80 | 4,289 | 5.2 | |
| | SPEED_OUT_ROUTE_LEFT (2023,2025) + SPEED_OUT_LEFT (2024) = same drill renamed | 76+31 | 87+37 | 5,619+1,675 | 4.1/4.4 | |
| | CIRCUS_ROUTE_LEFT (2025 only) | 37 | 43 | 4,739 | 5.5 | |
| SKILL_DRILLS_TE | GAUNTLET 41; FLAT_ROUTE_LEFT 42; HOOK_ROUTE_RIGHT 41; IN_ROUTE_LEFT 40; WHEEL_ROUTE_LEFT 40; BLOCK_EXPLOSION 39; CORNER_ROUTE 30; OVER_SHOULDER_ADJUST 30 (+OVER_THE_SHOULDER_ADJUST 12 in 2023); END_ZONE_FADE_RIGHT 28 | 28-42 | | 37,222 total | | TE |
| SKILL_DRILLS_DB | BACK_PEDAL_AND_90_DEGREE_BREAK_TO_BALL 122; BACK_PEDAL_AND_TRANSITION_45_DEGREE_REACTION 122; BOX_DRILL 122; W_DRILL 121; GAUNTLET 119; TERYL_AUSTIN_DRILL_2 111; TERYL_AUSTIN_DRILL_1 101; LINE_DRILL 85 (+ LINE 33 in 2023 = rename) | 85-122 | | 94,623 total | | DB |
| SKILL_DRILLS_DL | BODY_CONTROL 111; FOUR_BAG_AGILITY 112; FRONT_START_WAVE_AND_LATERAL_REACTION 112; RUN_AND_CLUB 112; RUN_THE_HOOP 109; PASS_RUSH_DRILL 114; BACK_PEDAL_AND_REACT 55; SHORT_ZONE_BREAKS 36 (2023-24) then split in 2025 into SHORT_ZONE_BREAK_FLAT_WHEEL 20 / _FORWARD 20 / _INSIDE 18 | | | 77,428 total | | DL (+4 DL players in SKILL_DRILLS_LB: BACK_PEDAL_AND_REACT, FOUR_BAG_SHUFFLE, PASS_RUSH, SHORT_ZONE_BREAKS, SHUFFLE_SPRINT_AND_COD, WAVE; all 2023) |
| SKILL_DRILLS_OL | FIVE_YARD_WAVE_DRILL_SLIDE_AND_SHUFFLE 120; PASS_RUSH_DROP 120 (239 attempts); FOLD_BLOCK_RIGHT 119; SCREEN_DRILL 119; OL_PULL_DEEP_SHORT_PULL_LEFT 98; OL_PULL_LONG_PULL_RIGHT 93; PASS_PRO-MIRROR 84 (2024-25) + PASS_PRO_MIRROR 37 (2023) = rename | | | 61,129 total | | OL |
Attempts per player-drill: median 1 (max 2-4; 40-yd 1-2, short shuttle up to 4, SHORT_ZONE_BREAKS up to 5). Left/right variants are mirror images (LEFT routes start y~41-45, RIGHT start y~8-12) -> flip y before pooling.
Coverage by year for the generic drills: 40-yd 138/147/133, 3-cone 45/60/55, shuttle 46/61/63 (2023/24/25), skill drills ~30-50 per year.
- **Coordinate system**: field-like yards, raw (unnormalised). 40-yd dash: x 10.7 -> 51.1 (start line at ~x 10.7, run in +x), y ~ -0.6 (a lane outside the sideline). Short shuttle/3-cone are recorded in a different area (x 86-104; shuttle start (95.0, 15.7); cone y 46-54). Route/skill drills sit near x 24-80, y -11..66. dir 0-360, s max 25.8 yd/s only for BALL rows; PLAYER s max ~11.9 (40 yd), a up to 44.6 (spikes).

## 4. Game tracking
- Only cohort players, 10 Hz (22.3M of 22.3M consecutive-frame diffs are 100 ms; 8 diffs >100 ms). Players per play: 2023 mean 1.6 (median 1, p90 3, max 6); 2024 2.7 (3, 5, 10); 2025 3.65 (4, 6, 11). Plays with >=1 cohort player: 31,690 / 40,331 / 42,544.
- Player-plays (nfl_id x play): 50,911 / 108,720 / 155,313 = 314,944. By season_type: REG 251,107 (401 players, 92,450 plays), PRE 50,792 (487 players, 17,606), POST 13,045 (159 players, 4,509). PRE games are included (49 per season, 16% of player-plays) - filter on games.season_type.
- Games in tracking: 2023: 271 REG (1 missing: 2023100108 PHI-WAS wk4) + 13 POST + 49 PRE; 2024 & 2025 complete (272 REG / 13 POST / 49 PRE).
- Frames per player-play: min 9, p5 51, p25 61, median 69, p75 80, p95 102, p99 125, max 688. Duration median 6.8 s (p5 5.0, p95 10.1, max 68.7). 45 player-plays <20 frames.
- Events (non-null 6.6% of frames): ball_snap 314,278; pass_forward 187,479; first_contact 184,368; tackle 184,269; pass_arrived 141,322; pass_outcome_caught 113,171; handoff 92,594; pass_outcome_incomplete 64,869; out_of_bounds 34,791; autoevent_passinterrupted 24,748; run 16,589; qb_sack 12,529; man_in_motion 10,534; line_set 8,759; touchdown 7,794; play_submit 7,781; dropped_pass 5,496; interception 4,264; pass_tipped 3,651; fumble 3,345; plus rarer (shift, lateral, snap_direct, penalty_flag, punt_land...). Frame window = pre-snap to end of play; 99.7% of REG player-plays contain ball_snap; 715 player-plays (0.2%) have none.
- Alignment with player_play: 312,447 of 314,944 tracked player-plays have a player_play row; 1,750 player_play rows have no tracking (e.g. special-teams plays carry tracking but no player_play; 2,496 of the 2,497 unmatched tracked rows have ball_snap).

## 5. Effective sample sizes (REG season tracked plays, cohort players)
All 510 have combine tracking, so overlap = players with >=1 game play. Plays = distinct (game_id, play_id) per player in REG game tracking (includes special teams).
By combine_position:
| cpos | N | >=1 play (any type) | >=50 REG | >=100 | >=200 | >=500 | median REG plays [IQR] | 40 tracked & >=50 | 3-cone tracked & >=50 | shuttle tracked & >=50 |
|---|---|---|---|---|---|---|---|---|---|---|
| WR | 107 | 106 | 70 | 63 | 53 | 30 | 199 [15, 555] | 64 | 18 | 21 |
| DB | 122 | 118 | 79 | 73 | 65 | 46 | 311 [4, 887] | 68 | 17 | 20 |
| DL | 118 | 115 | 88 | 77 | 66 | 33 | 237 [49, 590] | 70 | 34 | 25 |
| OL | 121 | 120 | 77 | 69 | 65 | 51 | 328 [2, 1086] | 63 | 32 | 39 |
| TE | 42 | 38 | 23 | 21 | 16 | 5 | 113 [6, 292] | 20 | 9 | 11 |
By nfl_position (>=50 REG plays; median [IQR] REG plays):
| pos | N | >=50 REG | >=100 | >=200 | >=500 | median [IQR] REG | all-type (REG+PRE+POST) median [IQR] |
|---|---|---|---|---|---|---|---|
| WR | 106 | 69 | 62 | 52 | 29 | 197 [15, 557] | 269 [66, 610] |
| CB | 60 | 43 | 40 | 37 | 28 | 404 [37, 913] | 538 [196, 1058] |
| G | 51 | 33 | 31 | 27 | 23 | 362 [19, 1069] | 564 [163, 1321] |
| T | 50 | 32 | 29 | 29 | 22 | 391 [0.5, 1085] | 567 [170, 1247] |
| DT | 47 | 27 | 27 | 23 | 8 | 195 [31, 455] | 295 [150, 567] |
| TE | 42 | 24 | 22 | 17 | 6 | 139 [6, 344] | 165 [59, 384] |
| DE | 36 | 28 | 27 | 23 | 13 | 310 [108, 742] | 497 [240, 932] |
| OLB | 30 | 21 | 18 | 16 | 11 | 219 [34, 879] | 395 [125, 980] |
| SS | 28 | 21 | 19 | 17 | 12 | 385 [58, 1316] | 632 [170, 1535] |
| FS | 25 | 13 | 12 | 10 | 6 | 62 [1, 430] | 242 [136, 639] |
| C | 20 | 9 | 9 | 9 | 6 | 78 [8, 1050] | 337 [198, 1308] |
| NT | 5 | 5 | 4 | 1 | 0 | | |
(RB, FB, MLB, ILB, DB-misc: 1-5 players each, essentially 0 usable.)
By draft class (>=50 REG plays): 2023 117/160 (median REG 352), 2024 119/177 (244), 2025 101/173 (99). Within cpos the 2025 class is thin (TE median 22, WR 27 REG plays; only 17/37 WR >=50) because only one season is observed.
Plays are tracked-player-plays, so 1 snap = ~1 play; plays count includes special teams (tracking ratio vs career_offensive+defensive snaps: corr 0.94, median 1.19x).

Position-specific metric sample sizes (REG only, player_play non-null rows per player; players with >=50):
| metric | group | players with any | >=30 | >=50 | >=100 | median [IQR] |
|---|---|---|---|---|---|---|
| routes run (route_ran) | WR | 83 | 74 | 69 | 63 | 277 [137, 683] |
| | TE | 33 | 26 | 23 | 21 | 183 [31, 377] |
| separation_at_pass_forward | WR / TE | 83 / 33 | 73 / 23 | 69 / 22 | 63 / 21 | 250 / 157 |
| targets | WR / TE | 83 / 33 | 50 / 14 | 36 / 12 | 24 / 5 | 42 [15,119] / 25 |
| cushion (as WR/TE) | WR / TE | 83 / 33 | 73 / 23 | 69 / 22 | 63 / 20 | 260 / 145 |
| cushion (DB, coverage) | DB | 96 | 75 | 68 | 57 | 194 [37, 621] |
| coverage_assignment | DB / DL(LB-type) | 96 / 98 | 78 / 85 | 74 / 79 | 67 / 68 | 263 / 150 |
| pass-block (pressure_allowed non-null) | OL | 91 | 75 | 70 | 66 | 424 [67, 785] |
| player_get_off (rush snaps) | DL | 98 | 85 | 82 | 69 | 195 [75, 461] |
| lined_up EDGE snaps | DL group | 98 | 59 | 53 | 45 | 69 [10, 261] |
| lined_up INTERIOR_LINE snaps | DL group | 98 | 66 | 58 | 42 | 85 [17, 339] |
| lined_up CB / SLOT_CB / HIGH_SAFETY | DB | 96 | 49/44/36 | 42/35/33 | 32/26/31 | 34/26/7 |
| lined_up WR / SLOT_WR | WR | 83 | 69/61 | 67/51 | 57/37 | 153/86 |
EDGE-primary players (>50% of REG snaps at EDGE, >=50 snaps): 43; INTERIOR_LINE-primary: 45; SLOT_WR-primary: 13. Over all season types, players with >=50 EDGE snaps are 32 DE, 28 OLB, 7 SS, 5 DT. EDGE has no combine_position (it sits in DL). Targets are scarce: only 36 WR have >=50 REG targets.

## 6. player_career_successes
510 rows, 100% coverage, no NA. Career totals through the 2025 season (matches game tracking: corr(career off+def snaps, tracked plays) = 0.94). Mean career snaps off/def: 2023 class 538/332, 2024 306/269, 2025 154/108; mean games active 33.1 / 21.9 / 11.0; started 12.5 / 8.0 / 3.4; zero-games players: 22 / 24 / 42. Awards are rare: AP 1st team 6 (max 1), AP 2nd team 2, Pro Bowl original ballot sum = 14 players (max 2); 12 players with any honor. Avg snaps by position: WR 564 off; CB 605 def; G 767; T 727; DT 319; DE 507; SS 693; special-teams snaps avg 47-284 by position. 197 of 510 players have <100 career off+def snaps (WR 37, CB 20, G 20, T 21, DT 20, TE 18). Outcomes usable as target: career_games_started, career snaps (volume proxies), not awards (too sparse, n=12).

## 7. combine_results availability (% non-null)
| group | n | 10yd | 40 | vert | broad | 3-cone | shuttle | bench | hand/arm/wing | ngs_ath | ngs_college | ngs_final |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DB | 122 | 85 | 85 | 86 | 80 | 20 | 27 | 37 | 100 | 100 | 100 | 100 |
| OL | 121 | 79 | 79 | 83 | 81 | 50 | 53 | 44 | 100 | 100 | 100 | 100 |
| DL | 118 | 80 | 80 | 86 | 82 | 36 | 39 | 46 | 100 | 100 | 100 | 100 |
| WR | 107 | 91 | 91 | 90 | 89 | 31 | 36 | 26 | 100 | 100 | 100 | 100 |
| TE | 42 | 81 | 81 | 83 | 83 | 43 | 48 | 29 | 100 | 100 | 98 | 98 |
By class (40 / 3-cone / shuttle / bench): 2023 88/38/44/48; 2024 85/34/37/35; 2025 77/34/38/31. By nfl_position: CB 87/23/33/30, FS 88/12/20/36, SS 86/25/25/57, DE 83/42/42/64, DT 79/38/43/36, OLB 77/30/33/40, G 78/49/55/43, T 78/46/44/40, C 80/65/70/55, WR 91/30/36/26, TE 81/43/45/26.
Height/weight/hand/arm/wingspan 100% complete. NGS scores: ngs_athleticism_score ints 51-99, ngs_final_score 52-94, college production NA for 1 player (509 non-null final). The NGS athleticism score is a model-derived composite (available even when the 40 is missing), so it is the only complete athleticism summary. Tracking vs results: 40 result exists for 424, tracked 418; 86 players with NULL 40 have none tracked; 3-cone NULL & tracked = 10; shuttle NULL & tracked = 10.
Missing ~60% of 3-cone/shuttle results; the tracking recovers those only for the 160/170 tracked players (not more). Combine tracking therefore does not add new participants to the 3-cone/shuttle beyond those with results (+20).

## 8. Red flags
1. **Tiny N, one cohort, three classes** - hard ceiling ~320 players with >=50 REG plays; most positions <90; C, FS, NT, ILB, RB, FB unusable. 2025 class has about one season (median 99 REG plays).
2. **No opponents/teammates/ball in game tracking** (1-4 cohort players per play, median 1 in 2023). Any separation/coverage/pass-rush/blocking quality must be taken from `player_play` precomputed fields (route, separation_at_pass_forward, cushion, player_get_off, pressure_allowed, coverage_assignment), not recomputed. In 2023 only ~1.6 cohort players on a play, so pairwise features are impossible; in 2025 up to 11 but rarely more than 2 on the same side.
3. **Coordinates not normalised**: x runs 0-120 raw, direction depends on `player_play.play_direction` (left/right, 50 null). Check: mean x at snap = 58.7 for 'left' and 61.1 for 'right' (offense-only x_snap = 61.6 left, 58.1 right), so raw coordinates must be flipped (x -> 120-x, y -> 53.3-y, o,dir +180 mod 360) when play_direction == left. Out-of-field points: x<0 or >120 in 699/1,689/2,121 rows and y<0 or >53.3 in 13.7k/28.5k/37.5k rows (sideline/out-of-bounds frames; benign but not clipped).
4. **Combine drill coordinates**: each drill sits in a different place (40 yd at x 10.7-51.1, y ~ -0.7; shuttle/3-cone x 86-104; skill drills x 24-80). LEFT/RIGHT variants are mirrored; need per-drill canonicalisation. No `o` in combine tracking - only `dir` (movement direction) so body orientation/hips cannot be modelled in combine drills.
5. **Drill name inconsistencies** across years: PASS_PRO_MIRROR_DRILL (2023) vs PASS_PRO-MIRROR_DRILL (2024-25); LINE (2023) vs LINE_DRILL; OVER_THE_SHOULDER_ADJUST (TE 2023) vs OVER_SHOULDER_ADJUST; SPEED_OUT_ROUTE_LEFT vs SPEED_OUT_LEFT (2024); SHORT_ZONE_BREAKS split into 3 FLAT_WHEEL/FORWARD/INSIDE variants in 2025; CIRCUS_ROUTE_LEFT only 2025; CORNER_ROUTE only 2023(1)/2024/2025; 4 DL players recorded with LB drill_type. Drill protocol varies by year, so skill-drill features lose comparability across classes (only 40, 3-cone, shuttle, gauntlet and ~10 route drills span all three years).
6. **Selection**: 3-cone/shuttle tracked for 30-35% of players (drill participation correlated with position and agent decisions; missing not at random); 40 tracked for 82%. Draft_year of tracked drills differs in counts (40: 138/147/133).
7. **BALL rows** (32,095) are in combine_tracking mixed with PLAYER rows (same nfl_id); must filter entity_type == 'PLAYER' for player kinematics (ball s up to 25.8, a up to 44.6 inflates maxima).
8. **Outliers in game tracking**: s > 12 yd/s in 98 frames (max 16.88 in 2025; 9 player-plays), a max 33.8; 45 player-plays with <20 frames; one play up to 688 frames; 715 player-plays without ball_snap; 1 missing REG game in 2023 (2023100108). Time gaps: essentially none (8 gaps >100 ms in 22M). Keys (game_id, play_id, nfl_id, time) unique; no duplicates in any file; no nulls in o/dir.
9. **Orientation (`o`) present** in game tracking, none missing; combine lacks `o`.
10. **Mixed season types**: PRE (16%) and POST (4%) player-plays are mixed in tracking; filter with games.season_type if only REG performance wanted. 2.5k tracked player-plays have no player_play row (mostly special teams).
11. combine_position vs nfl_position mismatch (30 OLB inside DL, 5 DB-position players without CB/S label, 2 ILB + 1 MLB + 1 RB inside DB, 1 TE labelled WR, 1 FB labelled TE) - use `lined_up_position` from player_play for role; position-level pooling must be decided on actual snaps.
12. player_play sentinel semantics: blank pass_result (103,636 rows) = run play; NA in tackle/sack-like columns means 'event did not occur'; pass_length/penalty_yards NA for non-applicable; typo `visitor_team_win_probility_added`.

## 9. Feasibility reading (numbers only)
- Most feasible: **WR** (routes 83 players, 69 with >=50 routes and separation; strongest combine skill-drill coverage: 107 players with route drills + gauntlet + 40 for 94). Next: **OL** (pressure_allowed 70 players >=50 pass-block snaps; 77 players >=50 plays; OL skill drills for 120 players), **DL/EDGE** (player_get_off 82 players >=50; EDGE-primary ~43-53), **DB** (cushion/coverage 68-74 players >=50).
- Weak: TE (~23), FS/C/NT/ILB/RB/FB (n<15), targets-based WR outcomes (36 WR with >=50 targets), 3-cone/shuttle-based studies (17-39 per position with >=50 plays).
- Combine ground-truth tests (40, 3-cone) are redundant for ~86 non-runners, so tracking-derived features (speed curves, route/COD kinematics, gauntlet) exist for ~418/160/170 players respectively.
