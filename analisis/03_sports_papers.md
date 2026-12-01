# 03 - Sports papers: transferable mechanisms for Combine -> NFL (Big Data Bowl 2027)

Papers read in full (text-extracted PDFs: intro, methods, results, discussion). Files are in `Sports Papers/`.
Note: paper 3 and paper 4 are the same work (paper + slide deck), so there are 7 distinct studies.

Winner flags: nothing in the 8 files states a prize. Filenames and the "Paper ID 95 / Football Track" header, plus the `ssac26` GitHub link in Bekkers, show papers 1-3 are SSAC 2026 (MIT Sloan) research-competition submissions. A web search did not surface the 2026 winners, so "winner" status is UNVERIFIED for all eight. None is a past Big Data Bowl entry, but paper 3/4 is built on the 2024 BDB dataset (tackling).

---

## 1. Wide Open Gazes (Bekkers, 2026, arXiv 2602.18519) - SSAC26 submission

- **Citation:** Bekkers, J. "Wide Open Gazes: Quantifying Visual Exploratory Behavior in Soccer with Pose Enhanced Positional Data." U.S. Soccer Federation / UnravelSports, SSAC 2026. Code: github.com/USSoccerFederation/ssac26_visual_exploratory_behavior.
- **Core idea:** Replace binary "scan counts" (head turns > 125 deg/s) with a continuous, probabilistic *vision map* per player on the pitch grid, then multiply it with pitch control and pitch value to get "observed valuable space". Test whether what a player sees *while waiting for the ball* predicts the value of space he occupies after his next on-ball action.
- **Method:**
  - Vision map V_i = V_rho (field of view) * V_phi (occlusion), on a 105x68 grid.
  - V_rho = R(c_r(v)) * A(c_a(v)) * binary 120-degree FoV. R and A are Gaussians decaying with distance and angle from the head direction. The scaling c_r, c_a depend on player speed: faster means narrower, shorter vision.
  - Occlusion by player j for player i is a probabilistic ray through j, with width given by apparent angular width (shoulder width, torso depth, shoulder rotation, distance). V_phi is the product of (1 - occlusion) over all other players.
  - Combined element-wise with Fernandez & Bornn (2018) pitch control (a Sloan 2018 paper), including an "imminent" control radius scale c_in, and with a pitch-value surface from an NN (n = 19.5k).
  - Aggregate features: share of defensive-controlled space seen, ratio of seen to total occupied space, and others, averaged over the awaiting phase.
  - Label: p_rat = Pv(t_end)/(Pv(t)+Pv(t_end)), with the 0.35-0.65 band dropped as noise. XGBoost (150 trees, depth 4, lr 0.05), split by game, ablation across 4 models, SHAP. Circular interpolation of angles via Euler (cos/sin).
- **Data:** Copa America 2024, 32 games, Respo.Vision broadcast tracking at 25 Hz with head/shoulder/hip angles, plus Opta events synced with kloppy/ETSY. About 14k awaiting moments, 171k frames.
- **Key results:** AUC rose 0.744 (regular features) to 0.788 (+ vision). Traditional scan counts added nothing (0.664 to 0.654). Seeing more of the field in general did not help; seeing a larger share of the *occupied* (especially defensive) space did.
- **Transferable mechanism:**
  1. *Continuous, speed-dependent latent construct built from kinematics instead of a binary event count.* Combine analogue: build a continuous "explosiveness profile" (e.g., a speed-conditioned acceleration kernel) rather than a single peak value.
  2. *The two-phase design (awaiting phase -> action phase -> outcome of value change).* Combine analogue: use the pre-peak phase of a drill (reaction, first 3 steps) to predict later efficiency.
  3. *Ablation with a baseline, a "traditional metric" block, and a new-feature block*, which is a clean template for showing that a new Combine feature adds beyond 40-time/weight/position.
  4. *Dropping the ambiguous middle of the label* (0.35-0.65) to cut noise.
  5. *Ready-made NFL port:* the NFL tracking data has orientation (o) and direction (dir), so a vision/orientation cone against play-level separation or pressure is possible. The Combine drills have dir, which allows a "head/body-orientation vs movement-direction" decoupling feature at 10 Hz (e.g., in the 3-cone and shuttle).
- **Transfer potential: 3/5.** The statistical design transfers well and the data type (pose proxies from dir/orientation) partly exists, but the vision model itself needs head pose that the NFL data lacks.
- **Winner/prize:** unverified. If it did place, the likely reasons are novelty plus open-source code, integration with an established framework (pitch control), and an honest negative finding on the incumbent metric (VEA).

## 2. Optimizing Baseball Fielder Positioning with Adaptable Hitters (Melville, Wise, Nielson, Mott, Archibald, Grimsman, 2026) - SSAC-style submission (BYU)

- **Citation:** Melville W., Wise S., Nielson G., Mott T., Archibald C., Grimsman D. "Optimizing Baseball Fielder Positioning with Consideration for Adaptable Hitters." File name suggests Sloan 2026 submission (unverified).
- **Core idea:** Choose continuous fielder positions that maximize expected outs / minimize expected wOBA over a *batter-specific distribution* of batted balls, and solve the defense-vs-batter zero-sum game (min-max) when the hitter can adapt (pull vs oppo, bunt vs swing).
- **Method:**
  - Batter-specific joint distribution p(h, v, s) = p(h) p(v|h) p(s|v) (spray angle, launch angle, exit speed) via a Bayesian hierarchical model: a Beta mixture for spray angle (ADVI), normal for launch angle by pull/oppo (NUTS), and gamma on (s_max - s) by launch type. Partial pooling gives rookies shrinkage to the league prior.
  - Out model: logistic regression, ground balls f_gb = sigma(-2.78 - 0.15 a + 5.87 b - 1.32 b^2) (angle gap, ball-time-to-fielder), fly balls f = sigma(-2.17 + 1.5 delta) (hang time minus fielder run time at 27 ft/s), hang time from XGBoost over a physics calculator, expected wOBA from a hit-type classifier.
  - Optimization: mini-batch SGD with momentum on the sampled balls, with projected gradient for legal-position constraints; a game version takes the max over batter actions inside the gradient (min over d of max over positions).
- **Data:** Statcast 2018-2023 (pybaseball), average fielder starting positions (Baseball Savant), Tropicana Field geometry; a proprietary Rangers model as a check.
- **Key results:** On 62.5k plays, expected wOBA 0.308 vs 0.321 (about 22 runs per team); with proprietary data, xBA 0.281 vs 0.293. Found "shift-beaters" and showed that the threat of a bunt moves the equilibrium defense.
- **Transferable mechanism:**
  1. **Hierarchical shrinkage for sparse individuals.** Each Combine prospect has one attempt per drill, so use a Bayesian hierarchical model (position x school x year priors) to give each player a *distribution* of true athletic traits instead of one noisy number. This is the single most directly portable idea.
  2. **Player-level distribution -> expected value over a play distribution.** Build a distribution of *the situations a player will face* (route depth, separation required) and integrate the drill-derived capability over it: expected outcome = E over situations of f(situation, capability). Mirrors "batted-ball distribution x out model".
  3. **Physical-feasibility features:** the time-to-intercept margin delta = hang time - distance/27 ft/s is a "time budget" feature. In football: (time the play gives) - (distance / the player's Combine-derived speed profile) as a physics-based covariate.
  4. Conditional factorization p(h)p(v|h)p(s|v) to model dependent athletic traits (e.g., speed given weight, acceleration given speed) with partial pooling.
- **Transfer potential: 3/5.** The hierarchical Bayesian shrinkage and "time-budget" feature are directly usable; the game-theoretic optimization is not relevant to the Combine task.
- **Winner/prize:** unverified. Features that would be competitive: a clean physical model with validation by calibration plots, a practical savings figure (22 runs/team), and a game-theory twist.

## 3 and 4. Tackling Causality (Jenkins, 2026) - Sloan 2026 football track, Paper ID 95 (paper + slide deck)

- **Citation:** Jenkins, B. "Tackling Causality: Estimating Frame-Level Defensive Impact with Multi-Agent Transformers." SSAC 2026 football track (paper 3 = manuscript, paper 4 `Ben-Jenkins.pdf` = presentation slides).
- **Core idea:** Estimate each defender's causal effect on play outcome (Expected Points Saved = E[EPA | no tackle] - E[EPA | tackle]) while explicitly modelling interference between defenders (violation of SUTVA), at frame level.
- **Method:**
  - A multi-agent Transformer encodes all 22 players over T frames, with hierarchical (spatial + temporal) attention.
  - Interference decomposed into coordination C_ij = exp(-d²/λ)·σ(W[E_i ⊕ E_j ⊕ f_rel]), direct interference I_i (spatially decaying weighted sum of teammates' treatment) and substitution S_i (max over teammates of compensating action).
  - Balancing: gradient-reversal adversarial discriminators at three levels (raw, agent-encoded, temporal-encoded) plus MMD with multi-bandwidth RBF kernels.
  - AIPW doubly robust estimator, variational Bayesian NN for epistemic vs aleatoric uncertainty.
  - Sensitivity: Rosenbaum bounds, E-values, position-swapped and reverse-time placebos.
  - Validation: 15k synthetic plays with known effects.
- **Data:** 2024 NFL Big Data Bowl (tackling) data, weeks 1-9 of 2022, 12,486 plays, 17,426 tackle attempts; train wk 1-6 / val 7-8 / test 9.
- **Key results:** 68% of plays show significant interference, whose omission biases EPS by 0.084 per tackle. Synthetic recovery RMSE 0.067 / R² 0.84 vs 0.142 / 0.52 for independence models; ranking rho 0.81 vs 0.25-0.34 for supervised ML. Team-level r = -0.64 between mean EPS and EPA. Aaron Donald 0.268 ± 0.091. Rosenbaum Γ = 2.1, E-value 2.8. Caveats worth noting: EPS is derived from only observational tackle/non-tackle; the "treatment" (making a tackle) is a post-hoc outcome of the play, so the identification story is weak. Several results (e.g., team validation) are internal and the temporal layer only reaches play-level estimates.
- **Transferable mechanism:**
  1. **Selection/confounding framing for Combine -> NFL:** NFL players are *selected* (drafted, play time, role) on observed traits. Players who were measured at the Combine and later appear in tracking are a non-random sample (survivorship). Use propensity weighting + doubly robust (AIPW) to estimate the effect of a Combine trait (e.g., top-decile 10-yard split) on a play-level outcome given role/scheme/opponent context. Directly portable.
  2. **Skill vs context separation:** play-level metrics (separation, pressure) are shaped by teammates and opponents. Use the interference idea (opponent/teammate attention features) to isolate a player's own effect.
  3. **Falsification toolkit:** placebo outcomes, reverse-time placebo, E-values, Rosenbaum bounds, and a synthetic ground-truth simulation to validate a method. These are cheap to add and highly credible to judges.
  4. Adversarial/MMD balancing to ensure a learned player representation is not secretly encoding position or draft capital.
- **Transfer potential: 4/5 (for the causal-inference scaffolding); 2/5 for the 22-player transformer itself (heavy, Combine has no multi-agent structure).** The identification and sensitivity toolkit is the real contribution for us.
- **Winner/prize:** unverified. If it placed, likely drivers: a headline problem (attribution in defence), a technically rich causal stack, and synthetic validation with known truth.

## 5. Spatial and Temporal Entropies in the Spanish Football League (Martinez, Garrido, Herrera-Diestra, Busquets, Sevilla-Escoboza, Buldu, 2020, Entropy 22:172)

- **Citation:** Martinez J.H. et al. "Spatial and Temporal Entropies in the Spanish Football League: A Network Science Perspective." Entropy 2020, 22(2), 172.
- **Core idea:** Quantify the randomness and complexity of (a) the spatial layout of passes and (b) the *time evolution* of passing-network parameters, using Clark-Evans spatial statistics and Bandt-Pompe permutation entropy / statistical complexity.
- **Method:**
  - Spatial: H_s = <r>/r_ran, mean nearest-neighbour distance over its random-Poisson expectation (0.5·sqrt(S/n)); H_s = 1 random, < 1 clustered, up to 2.149 for a triangular lattice.
  - Temporal: sliding "50-pass network" per team; per window compute centroid X/Y, dispersion, clustering C, shortest path, largest eigenvalue lambda_1, max eigenvector centrality and its dispersion. For each parameter's time series, permutation entropy H_t and statistical complexity SC_t (embedding D = 4, ordinal patterns, Jensen-Shannon divergence against uniform). Needs series length M >> D!.
- **Data:** Opta pass data of La Liga 2017/18: 380 matches, 284,813 completed passes, positions in field units 0-100.
- **Key results:** Team H_s all in 0.89-0.91 (near random, no correlation with points; Barcelona 5th). Centroid X/Y are the least random (lowest entropy, highest complexity) and cluster/centrality parameters the most random. H_t correlates with number of passes (R² 0.63-0.85) for X_CM, C, ec_max, sigma_ec. Descriptive only, no outcome prediction.
- **Transferable mechanism:**
  1. **Permutation entropy / complexity of a 10 Hz time series is a model-free "movement regularity" feature.** Apply to each Combine trial's speed, acceleration and direction series: PE of the speed trace in the deceleration/cut phase, PE of dir in the 3-cone, etc. It is cheap, robust to noise, and invariant to amplitude, so it captures *movement quality / fluidity* that speed and time alone miss. Then test if it predicts NFL in-game agility metrics beyond drill time. The same transform applies to NFL tracking of the same player (e.g., entropy of route stem speed).
  2. **Clark-Evans ratio for spatial pattern:** apply to the set of a player's NFL-game positions or to route-endpoint clusters, or to cut points in a drill, to measure how clustered/regular a player's patterns are (predictability).
  3. A simple caution: the paper itself shows entropy depends on sample size (number of passes), so we must control for series length (use fixed-length windows, as they did with 50-pass networks).
- **Transfer potential: 4/5.** Cheap, directly usable on 10 Hz traces, and novel for football combine data; main risk is that entropy is mostly descriptive and may be dominated by drill-length and noise.
- **Winner/prize:** no (journal article, not a competition entry).

## 6. Using Network Science to Analyse Football Passing Networks (Buldu et al., 2018, Front. Psychol. 9:1900) - opinion paper

- **Citation:** Buldu J.M., Busquets J., Martinez J.H., Herrera-Diestra J.L., Echegoyen I., Galeano J., Luque J. Frontiers in Psychology 2018, 9:1900.
- **Core idea:** A perspective piece arguing passing networks must be treated as dynamic, spatially embedded, time-evolving, multilayer systems, and listing open problems.
- **Method:** No new model. Reviews topological scales (micro: degree, eigenvector, closeness, betweenness, clustering; meso: motifs, communities; macro: centroid, stretch index, small-world). Proposes sliding windows (5-15 min), temporal multilayer networks (one layer per attacking phase), data-driven time-scale selection via community detection on time slices, null models that respect Euclidean embedding and time (Sarzynska et al.), network-of-networks and hypernetworks for team-vs-team interaction.
- **Data:** Opta passes La Liga 2017/18 for illustration only.
- **Key results:** Conceptual; the argument is that averaging over a match hides dynamics, and metrics need an appropriate null model.
- **Transferable mechanism:**
  1. **Null-model discipline:** compare any Combine-derived network/cluster metric to a null that preserves position and sample size.
  2. **Data-driven choice of the time window** (rather than fixed) by community detection on time slices: applicable to choosing the segmentation of a Combine trace into phases (accel / top speed / decel / cut).
  3. A multilayer idea: layer 1 = Combine drill similarity graph among players, layer 2 = NFL role/matchup graph; link them to study whether "athletic neighbours" have similar NFL outcomes. Speculative.
- **Transfer potential: 2/5.** Conceptually useful, but no concrete algorithm for individual-level prediction.
- **Winner/prize:** no.

## 7. Influence of Players' Maximum Running Speed on Team Ranking in LaLiga (Del Coso, Brito de Souza, Moreno-Perez, Buldu, Nevado, Resta, Lopez-Del Campo, 2020, IJERPH 17:8815)

- **Citation:** IJERPH 2020, 17(23), 8815.
- **Core idea:** Test whether a team's top-end speed predicts final league rank (it does not).
- **Method:** Peak speed per player per match (>= 30 min) and season maximum; repeated-measures ANOVA across fixtures, two-way ANOVA (fixture x rank group; position x rank), Pearson r between team mean max speed and rank, stepwise regression, Cohen's d.
- **Data:** LaLiga 2017/18, 475 outfield players, 7,838 match peak values, Mediacoach multicamera tracking at 25 Hz, 19 of 20 teams (13th missing).
- **Key results:** Forwards 33.03 > defenders 32.72 > midfielders 32.08 km/h. 94.3% of players exceed 30 km/h; team max speed vs rank r = -0.356 (p = 0.135), only 7.5% of rank variance. Match peak speed stable (~30.7 km/h) all season. Authors recommend focusing on repeated sub-maximal sprints, acceleration/deceleration capacity, and note that context (where/why/outcome of the sprint) is missing.
- **Transferable mechanism:**
  1. **A strong prior / cautionary result: top-speed alone is a weak predictor of performance; the range is truncated among professionals.** For NFL, the Combine 40-yard time probably has a ceiling effect in-game. So the interesting question is *how much of the Combine speed is actually used in games* (game peak speed / Combine peak speed, the "speed utilization ratio") and how it varies by role and play context.
  2. **Distinguish maximal capacity vs repeated high-intensity capacity** (the authors' own conclusion): use Combine shuttle/3-cone/accel segments (not just 40 time) and NFL in-game repeated-effort counts.
  3. The exact design (season-max vs match peak, minimum playing time filter, position-stratified comparison) is reusable as a baseline analysis.
  4. Beware the ecological fallacy: the paper correlates at team level with n = 19, so it tells us little about individuals; do individual-level analysis with a role and play context.
- **Transfer potential: 3/5.** Mostly a motivating negative result and a clean baseline metric (game-peak / Combine-peak), but it is conceptually the same question as our task and so is a useful sanity anchor.
- **Winner/prize:** no.

## 8. Defining a historic football team: Guardiola's F.C. Barcelona (Buldu, Busquets, Echegoyen, Seirul.lo, 2019, Sci. Rep. 9:13602)

- **Citation:** Sci Rep 2019, 9, 13602, doi:10.1038/s41598-019-49969-2.
- **Core idea:** Identify the "network signature" of Guardiola's Barcelona by comparing its passing-network metrics against all rivals, then show via *fixed-size sliding windows* that metric behavior just before scoring / conceding differs by team.
- **Method:**
  - Average passing network per match (11 nodes, weighted directed; substitutes inherit the node). Metrics: clustering coefficient, weighted shortest path (distance = 1/passes), lambda_1 of the adjacency matrix, algebraic connectivity lambda_2 of the Laplacian, eigenvector centrality (max and dispersion), centroid <X>,<Y>, dispersion, advance ratio <dy>/<dx>.
  - Fixed 50-pass networks (rolling) to remove the confound of pass volume/possession, then compare metric values at goals scored vs received (scatter against y = x for each team).
  - Significance tests FCB vs rivals.
- **Data:** Opta passes La Liga 2009/10, 380 matches.
- **Key results:** FCB had the highest clustering and lambda_1, lowest shortest path, most parallel passing; when volume is fixed, differences in some metrics persist and others reverse (e.g., lambda_2 lower in 50-pass networks). Team-specific behavior before goals (e.g., FCB dispersion rises before conceding, Valencia the opposite): one-size-fits-all conclusions fail.
- **Transferable mechanism:**
  1. **Volume-controlled comparison.** The paper's key methodological insight is that metrics can be artefacts of volume (number of passes); fix the count (50 passes) so comparisons are fair. For us: compare Combine-derived metrics at *fixed numbers of observations / fixed windows* (e.g., NFL: fixed number of snaps per player, not season totals), because players differ widely in snaps and roles, which mechanically inflates or deflates aggregates.
  2. **"State just before an event" analysis:** compute features in a window before a key event (a target, a pressure, a sack) and compare to windows before non-events, per player. This is a simple, interpretable pre-event-window design for tracking data.
  3. **Player-specific signatures / heterogeneity:** results vary by team, so fit per-player (or per-role) baselines, e.g., a player's "athletic signature" vs the population (analogue to FCB vs rivals comparison). Spectral features (lambda_2, centrality) could characterise offensive-line or coverage-unit connectivity from tracking proximity graphs, but this is far from the Combine link.
- **Transfer potential: 2/5.** The fixed-window / volume-control logic is the useful part; network metrics have little direct use for individual Combine -> NFL prediction.
- **Winner/prize:** no.

---

## Ranking of transferable ideas (details in the final message)

1. Hierarchical Bayesian shrinkage per player (paper 2): handles one-shot noisy Combine measures and rookies with few snaps.
2. Causal scaffolding: propensity/AIPW, balancing, E-values, placebo and synthetic ground truth (papers 3/4): handles selection into the NFL sample and context confounding.
3. Permutation entropy / complexity of 10 Hz traces (paper 5): novel movement-quality feature, model-free.
4. Speed-utilisation ratio and "max capacity vs repeated capacity" framing (paper 7).
5. Ablation with a traditional-metric block, SHAP, clean split by group (paper 1), and continuous speed-dependent latent constructs (paper 1).
6. Fixed-volume windows and pre-event windows (paper 8); null-model discipline (paper 6).
