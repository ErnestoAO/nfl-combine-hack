# 05 — Cross-domain papers (B): what can move from robotics, animal collectives, traffic, soccer EPV and concept erasure to Combine → NFL

Scope: six papers read from `Various Domains Papers/` (abstract, method, results, limitations).
Our setting: NFL Combine drill tracking (10 Hz; x, y, s, a, dir; about 500 prospects, 2023–2025 classes), linked to the same players' NFL game tracking (10 Hz) and play-level metrics (separation, pressure, ...). Combine = closed, standardized task. Game = open, contextual task.

Rating scale (transfer to our problem): 1 = analogy only, 2 = one sub-idea is usable, 3 = usable mechanism with real caveats, 4 = directly implementable and defensible, 5 = should be the core of the submission.

---

## 1. RMA: Rapid Motor Adaptation for Legged Robots

**Citation.** Kumar, A., Fu, Z., Pathak, D., & Malik, J. (2021). *RMA: Rapid Motor Adaptation for Legged Robots.* Robotics: Science and Systems (RSS).

**Core idea.** A quadruped trained only in simulation walks on unseen terrain (sand, mud, oil, stairs, 12 kg payload). It does this by inferring, from the last 0.5 s of its own motion, a low-dimensional latent ("extrinsics") that describes the current environment, and feeding that latent to one fixed policy. There is no real-world fine-tuning.

**Method.**
- Phase 1 (RL in simulation): the environment vector e_t ∈ R^17 is privileged information (friction, payload, centre of mass, motor strength, terrain height). An encoder gives z_t = μ(e_t) ∈ R^8, and the base policy is a_t = π(x_t, a_{t-1}, z_t). π and μ are trained jointly with PPO on a reward built from bioenergetics: forward progress up to 0.35 m/s, minus penalties for work, ground impact, jerk, foot slip, and so on. A fractal terrain generator and parameter randomization make the training distribution wide.
- Phase 2 (supervised): an adaptation module ẑ_t = φ(x_{t−50:t−1}, a_{t−50:t−1}) is a 1-D CNN over 50 steps of state and action history, trained to minimise ‖ẑ_t − z_t‖². It is trained on-policy (DAgger-style): rollouts use ẑ from the current φ, so φ learns to recover from its own mistakes.
- Deployment: φ runs at 10 Hz and π at 100 Hz, asynchronously. This works because the extrinsics change slowly while the state changes fast.
- Results (Table II, simulation): RMA reaches 73.5% success against 76.2% for the oracle Expert that sees the true z. Domain-randomization "Robust" reaches 62.4%, SysID that predicts e_t directly reaches 56.5%, RMA without adaptation 52.1%, and AWR 41.7%. **Predicting the raw physical parameters (SysID) is worse than predicting a task-relevant latent.** The policy that ignores context (Robust) is "over-conservative". In the oil-slip analysis, the latent jumps at the slip and stays shifted afterwards, so it encodes the surface, not the transient.

**Transferable mechanism (what plays the role of what).**

| RMA | Combine → NFL |
|---|---|
| Simulator with known e_t | Combine: environment fixed and known (no opponent, set route, turf, rested) |
| Real world, e_t unknown | NFL game: opponent, coverage, route depth, fatigue, score, surface |
| Base policy π (capacity) | The player's movement capacity (accel, decel, COD mechanics) |
| Extrinsics z_t | Context factors that modulate the kinematics we observe |
| Sim-to-real gap | The gap between "timed speed" and "play speed" |
| Teacher (privileged e_t) → student (history only) | Train a context-aware model where context is labelled, then a model that infers context from motion alone |

**Sensible implementation (not literal RMA: we have no simulator, actions or rewards).**
1. **Context-normalised game kinematics ("game intrinsics").** For each player-play, extract kinematic summaries: peak acceleration in the first 1.0 s after the snap, deceleration into the route break, top speed, and turn rate at the break. Model each one as `kinematic ~ f(context e: route/assignment, alignment, defender distance & leverage, down/distance, snap number in game [fatigue], surface, temperature) + u_player + ε` with a mixed model or GBM plus a player random effect. The random effect u_player is the context-invariant capacity, the analog of the policy's intrinsic ability. **Test**: do Combine drill features predict u_player, position by position? This is a trait-to-trait link and far less noisy than linking to box-score outcomes.
2. **"Capacity utilisation" (the sim-to-real gap per player).** Compute game-realised top speed or acceleration divided by the Combine-measured envelope from the drill tracking. This is cheap, interpretable and easy to show in a chart. One caveat applies: Combine speeds are measured on a straight line with a standing start, so compare like with like (for example, straight-line segments of go routes or pursuit).
3. **Optional teacher-student step.** Train a small sequence model that reads 0.5–1.0 s of a player's game trajectory and predicts the labelled context (coverage type, press vs off). This is only worth doing if you want an "adaptation" story: how fast a receiver's kinematics shift after the defender's leverage is revealed. Measure adaptation latency in frames.

**Why it might fail.**
- No actions or commands: we see only outcomes, so capacity and context cannot be separated without assumptions. A player who never runs deep will have an under-identified top speed.
- Selection: game exposure depends on draft position, which depends on the Combine. Players with few snaps (many 2025 rookies, day-3 picks) give noisy u_player. Use shrinkage and report reliability.
- n ≈ 500 split across positions gives about 40–90 per position group. The 2025 class has only one season.
- Writing literal RL or neural "extrinsics" would be exotic for its own sake. The defensible core is **context adjustment plus a player random effect**, which football analysts will recognise.

**Transfer rating: 3** (strong conceptual frame and storytelling device, "Combine = simulator, game = deployment". The implementable part is context adjustment, which is standard and not novel in itself.)

---

## 2. Butail, Mwaffo & Porfiri (2016): transfer entropy for leader-follower in zebrafish pairs

**Citation.** Butail, S., Mwaffo, V., & Porfiri, M. (2016). Model-free information-theoretic approach to infer leadership in pairs of zebrafish. *Physical Review E*, 93, 042411.

**Core idea.** Infer who leads whom in a pair from trajectories alone, using transfer entropy (TE), an asymmetric, model-free measure of how much one series' past improves prediction of the other's future. They validate it on simulated pairs where the coupling is known.

**Method.**
- TE_{Y→X} = Σ p(x_k, x_{k−1}, y_{k−1}) log [p(x_k | x_{k−1}, y_{k−1}) / p(x_k | x_{k−1})] = I(Y_{k−1}; X_k | X_{k−1}), with first-order Markov embedding. **Net TE = TE_{Y→X} − TE_{X→Y}**: if it is positive, Y leads.
- The signal is the turn rate (heading change), estimated by binning. Results are checked over bin widths from 0.03 to 0.40, and the best separation is at 0.1.
- Ground truth: a jump persistent turning walker model of zebrafish, with alignment (k_v) and attraction (k_p) gains fitted to real fish. Leader-follower pairs are made by setting the leader's gains to 0.
- Comparators: cross-correlation time lag and extreme-event synchronisation (Q_ξ, q_ξ).
- Results: classifying 200 simulated pairs as leaderless, i leads, or j leads, net TE reaches **87.5%** accuracy, cross-correlation lag 72.5%, and event delay 53.5%. Net TE correlates with alignment gain (r = 0.56, p < 0.01) but only weakly with attraction gain (r = 0.25, n.s.).
- Limitations the authors state: TE is data-hungry (it needs density estimation), struggles with multiple timescales (they suggest wavelet TE), and in groups it confuses indirect transfer (1→2→3 looks like 1→3).

**Transferable mechanism.** Leadership in a pair becomes **who dictates whom in a WR–CB (or RB–LB, OL–DL) pair**. Net TE from the receiver's heading to the defender's heading means the defender is reacting. A good press or man corner shows *lower* lag and *symmetric* coupling (mirroring). A good route runner shows high WR→CB net TE at the break (he forces the reaction).
- Implementation: take man-coverage snaps (or nearest defender within N yards) and turn-rate series at 10 Hz for the WR and the matched defender. Pooling within a player across reps is mandatory: one route is about 30–50 frames, far too few for a binned TE. Use **Gaussian/linear TE (equivalent to Granger causality)** or a k-NN (KSG) estimator on pooled windows.
- **Combine link**: Combine drills are solo, with no partner, so TE cannot be computed there. The link must be indirect. Hypothesis: change-of-direction mechanics in drill tracking (deceleration slope into the cut, speed retained out of the cut, turn radius in 3-cone and shuttle and in DB backpedal-and-break drills) predict a defender's game-level coupling lag and a receiver's ability to induce lag.

**Why it might fail.**
- TE estimates are biased with short series. Bin-width tuning adds researcher degrees of freedom, and 10 Hz is coarse for 0.2–0.4 s reaction delays.
- WR–CB coupling is driven by the scheme (zone vs man, leverage rules), not only by ability. You must condition on coverage.
- Simulated validation in the paper only shows TE can recover a *known* coupling. In football nobody knows the truth, so validity must come from correlation with outcomes such as separation at the throw.
- The pigeon-style delay correlation (paper 5) achieves most of this more simply and more interpretably (a lag in seconds rather than bits). In practice, use TE as a robustness check, not as the headline.

**Transfer rating: 3** on the game side (measuring influence in WR–CB pairs is sensible and there is football precedent for "mirroring"), 2 for the Combine link.

---

## 3. Stern et al. (2018): dissipating stop-and-go waves with one autonomous vehicle

**Citation.** Stern, R. E., Cui, S., Delle Monache, M. L., et al., Work, D. B. (2018). Dissipation of stop-and-go waves via control of autonomous vehicles: Field experiments. *Transportation Research Part C*, 89, 205–221 (arXiv:1705.01693).

**Core idea.** On a ring road with about 21 human drivers, "phantom" stop-and-go waves appear with no external trigger. Controlling the speed of **one** vehicle (under 5% penetration) dampens them.

**Method.**
- **FollowerStopper**: in gap (Δx) versus relative speed (Δv) phase space, region boundaries are parabolas Δx_k = Δx⁰_k + (Δv⁻)²/(2d_k), which are constant-deceleration stopping curves (d = 1.5, 1.0, 0.5 m/s²). The commanded speed v_cmd is 0, interpolated, or the desired speed U depending on the region.
- **PI with saturation**: U is the AV's own mean speed over the last 38 s (one lap). v_target = U + v_catch · clip((Δx − g_l)/(g_u − g_l)). The command is a gap-dependent weighted average of the target and the lead vehicle's speed.
- A trained human driver also implemented a speed-holding strategy.
- Results: velocity standard deviation fell 80.8% / 49.5% / 54.7% in Experiments A, B and C; fuel use fell 42.5% / 22.1% / 28.1%; excessive braking fell 74–76%; throughput changed +14.1% / +9.8% / −2.5%.

**Transferable mechanism (honestly weak).** The wave-dampening story (a single agent stabilising a collective) has no clean Combine → NFL analog. Ideas such as "a center stabilises the OL" are tactical metaphors without the physics. One sub-idea is usable: **gap versus closing-speed phase space with braking-distance boundaries Δx = Δv²/(2d)**.
- Analog: a pursuing defender closing on a ball carrier (or a CB driving on a hitch). Whether he can arrive under control and not overrun depends on whether the gap exceeds the stopping envelope set by **his own deceleration capacity d**.
- Implementation: estimate each player's maximal sustained deceleration d_i from Combine drill tracking (deceleration phases in shuttle, 3-cone, position drills; finish of the 40 if it is tracked). In games, map closing trajectories into (Δx, Δv) space and mark each player's personal stopping parabola. Test whether being outside one's envelope predicts missed tackles, broken tackles or yards after contact, and whether Combine-measured d explains the share of closing approaches that are "under control".
- This is a sensible physics-informed feature with a strong chart (personal braking parabola over game approaches). It should be framed as one feature in a broader study, not as a standalone line.

**Why it might fail.** Tracking deceleration at 10 Hz is noisy (it is the derivative of a derivative), and the provided `a` may not be signed along the direction of travel, so check it. Tackling depends on angle, technique and contact, not only braking. Combine drill deceleration is submaximal for some players. Few tackle-approach events per player in the first season.

**Transfer rating: 2** (one good physics feature; the main idea does not transfer.)

---

## 4. Fernández, Bornn & Cervone (2021): a decomposed, calibrated EPV framework for soccer

**Citation.** Fernández, J., Bornn, L., & Cervone, D. (2021). A framework for the fine-grained evaluation of the instantaneous expected value of soccer possessions. *Machine Learning*, 110, 1389–1427.

**Core idea.** Expected possession value EPV_t = E[G | T_t], with G ∈ {1, −1, 0} for which team scores next. The authors decompose it into interpretable, separately learned and separately calibrated components: action selection (pass, drive, shot) × destination × success × value given outcome. This yields both accuracy and coach-readable surfaces.

**Method.**
- EPV_t = Σ_a P(A = a | T_t) E[G | A = a, T_t]. For passes the term is integrated over every destination D: P(D | T) · [P(O = 1 | D, T) E[G | O = 1, D, T] + P(O = 0 | D, T) E[G | O = 0, D, T]], and similarly for ball drives. The shot term is xG.
- Pass components: fully convolutional "SoccerMap" networks produce 104×68 surfaces from 13 spatial input layers, trained from **single-pixel supervision** (the loss is taken only at the observed destination). Drive, shot and selection components use shallow nets on hand-built spatial and contextual features: pitch control, pressure, opponent block lines.
- Labels: a goal within ε = 15 s of the action. Data: 633 EPL matches (2013/14–2014/15), split by match 379/127/127.
- **Calibration** as a first-class requirement: temperature scaling on validation (T = 0.82 and 0.5), and ECE reported for every component. Pass-probability ECE is 0.0047, and the joint EPV is calibrated.
- Applications: a "control room", a risk-reward view of passes, off-ball advantage against pressing structures, and pair-wise on-ball and off-ball value with a playmaker (Silva).
- Limitation stated by the authors: **player-specific skill features** are not included, and adding them "could make the attribution of value more challenging."

**Transferable mechanism.** Two transfers are directly useful.
1. **Link Combine traits to *components*, not aggregates.** Do not link Combine traits to noisy end outcomes (yards, PFF grade, AV). Decompose game value into mechanism-level stages that a physical trait could plausibly drive. For WR: release (separation at 1.0 s), stem, separation at the break, separation at arrival, YAC over expected. For edge rushers: get-off time, time to pressure, pressure probability. Each stage gets a calibrated context model. The player's **residual over expectation per stage** is the target that Combine features try to explain. This also tells the reader *where* in the rep athleticism shows up, which is the football-usefulness payoff.
2. **"Player-feature augmentation" as the incremental-value test, which is the paper's own future work.** Fit a context-only component model (for example P(separation ≥ 2 yd at the throw | route, coverage, depth, defender leverage)). Then add the player's Combine-derived features and measure the out-of-sample change in log-loss and ECE (player-grouped CV). This is a clean, well-calibrated, standard way to show that Combine traits add information *in context*.
- Visual analog: their probability surfaces correspond to our per-player "separation-expected vs observed" by route-depth heatmaps.

**Why it might fail.** The authors had about 1,400 actions per match across 633 matches. We have far fewer *players* (the unit of the Combine link), so many plays per player give precise per-play models but a small n for the player-level link. The NFL's precomputed separation and pressure metrics already carry some context adjustment, so check their definitions to avoid double-adjusting. Interactions between player features and context can absorb role and usage effects (coaches put fast players on deep routes), which confounds "trait → outcome" with "trait → deployment".

**Transfer rating: 4** (the design principle (decompose, calibrate, link traits to stages) is the most sensible structural lesson in this batch for both data-science and football-usefulness scores.)

---

## 5. Nagy, Ákos, Biro & Vicsek (2010): hierarchical group dynamics in pigeon flocks

**Citation.** Nagy, M., Ákos, Z., Biro, D., & Vicsek, T. (2010). Hierarchical group dynamics in pigeon flocks. *Nature*, 464, 890–893.

**Core idea.** From GPS tracks of flocks of up to 10 pigeons, the authors build **pairwise leader-follower relations from time-delayed directional correlation**. The resulting networks are almost perfectly hierarchical (transitive), and leadership rank correlates with position at the front of the flock.

**Method.**
- Data: GPS at 5 Hz, Gaussian smoothing (σ = 0.4 s) plus cubic B-spline. Accuracy is 1–2 m in position, but **direction changes are much more accurate than positions**, so the analysis uses velocities and headings, not positions.
- **Directional correlation function** C_ij(τ) = ⟨v̂_i(t) · v̂_j(t + τ)⟩_t (unit velocity vectors). τ*_ij = argmax_τ C_ij(τ). If τ*_ij > 0, j follows i with delay τ*_ij. An edge is kept only if C_ij(τ*) ≥ C_min (0.5 to 0.99).
- Network: directed edges from leader to follower. Hierarchy check: number of directed loops versus an Erdős–Rényi null (P < 0.001). Per-bird leadership score τ_i is its mean delay relative to the rest of the flock.
- Results: 63% of pairs give clearly directed edges at C_min = 0.5. Mean delay is 0.37 ± 0.27 s (C_min = 0.5) and 0.32 ± 0.20 s (C_min = 0.9). Only 3 of 15 flights have loops, and the share of consistently directed edges is 0.99. Leadership ranks in free and homing flights correlate (r = 0.797, n = 8), so leadership is **trait-like across contexts**. Rank against front position: r = 0.863, n = 9. Laterality: birds react faster to partners seen with the left eye. Link to solo homing efficiency is only suggestive (r = −0.71, n = 7, p = 0.074, and only after removing an outlier). **The authors themselves flag tiny n.**

**Transferable mechanism.** Delay-correlation is the most practical "who reacts to whom, and how fast" tool for football tracking. It is simpler and more interpretable than TE (seconds instead of bits).
- **Game side, defensive "reaction delay" τ\*.** For a CB in man coverage, compute C(τ) between the WR's heading and the CB's heading over each route, pooled per player. τ* is the CB's reaction delay, and the peak C(τ*) is mirroring fidelity. For a LB in run fits use the RB's heading, and for an OL use the DL's lateral velocity. For WRs the mirror quantity is "induced delay", the τ* their defender shows against them.
- **Combine link, and a split that football people will like.** Game τ* mixes **perception and decision** (reading the cut) with **mechanics** (how fast the body re-orients and re-accelerates). Combine drills isolate the mechanics: re-orientation time in 3-cone and shuttle, and transition time in DB/LB position drills, all from drill tracking. Model τ*_game = β · mechanics_combine + residual. The **residual is a candidate "processing / anticipation" trait**, the analytic version of "plays faster than he times". This is novel, sensible and directly useful.
- Borrow the paper's validation logic: (i) **stability across contexts** (for example τ* across season halves, against different opponent tiers, man versus zone) before calling it a trait, as with their free versus homing r; (ii) a null model (shuffle pairings across plays) to show the delays are not artefacts; (iii) a hierarchy view of team units is optional and lower value.

**Why it might fail.**
- **10 Hz resolution**: delays of 0.2–0.4 s are only 2–4 frames. Spline-interpolate headings and use parabolic interpolation of the C(τ) peak for sub-frame τ*, then bootstrap CIs per player.
- Heading is undefined at low speed: mask frames under about 1 yd/s.
- Scheme and leverage confounding: a CB in off-coverage *should* lag. Condition on coverage (man only) and alignment depth.
- Small number of man-coverage reps for rookies, and selection on who plays.
- The pigeon paper's own small-n caveats (n = 7–9) are a warning: report effect sizes with CIs and do not over-claim.

**Transfer rating: 4** for the game-side metric. The Combine link (the mechanics versus processing split) is a 3 but is the most interesting hypothesis in this batch.

---

## 6. LEACE: perfect linear concept erasure in closed form

**Citation.** Belrose, N., Schneider-Joseph, D., Ravfogel, S., Cotterell, R., Raff, E., & Biderman, S. (2023). LEACE: Perfect linear concept erasure in closed form. *NeurIPS 2023*.

**Core idea.** Edit a representation X so that **no linear predictor can recover concept Z better than a constant** ("linear guardedness"), while changing X as little as possible. This has a closed form.

**Method.**
- Key theorems: X linearly guards Z ⟺ every class has the same mean of X ⟺ **Cov(X, Z) = 0** (Theorem 3.4). An affine map r(x) = Px + b guards Z ⟺ ker(P) ⊇ colsp(Σ_XZ) (Theorem 4.1).
- Among such maps, the one that minimises E‖r(X) − X‖²_M for every inner-product norm (Euclidean, Mahalanobis) at once is
  **r_LEACE(x) = x − W⁺ P_{WΣ_XZ} W (x − E[X])**, with W = (Σ_XX^{1/2})⁺ the whitening matrix and P the orthogonal projection onto colsp(WΣ_XZ). In words: whiten, project out the directions correlated with Z, unwhiten, subtract.
- **Continuous Z is supported** under OLS loss (Section 4.3). This matters for us because 40 time and weight are continuous.
- Results: it is the only method to bring gender-probe accuracy in BERT to chance with a small edit (against INLP and RLACE), about 100× faster. Concept scrubbing (layer-by-layer erasure in LLMs) shows models rely on linearly encoded part-of-speech, and a **random-subspace erasure of equal rank** is the control.
- Limitations stated by the authors: **linear only**. Nonlinear adversaries may still recover Z, and the authors conjecture nonlinear erasure is intractable without knowing the data-generating process.

**Transferable mechanism.** This is a direct statistical tool for the central skeptical question: **does Combine tracking add anything beyond the traditional numbers?**
- X = movement embedding per prospect from drill tracking: acceleration-curve shape and time-to-peak in the 40; entry and exit deceleration and turn radius in 3-cone and shuttle; path efficiency; jerk and smoothness; position-drill features. Hand-crafted features are better than a deep embedding at n ≈ 500. Z = traditional profile: height, weight, arm length, 40 time and splits, vertical, broad, 3-cone, shuttle, bench (and optionally position dummies).
- Apply LEACE, **fit inside each CV fold**, to get X⊥ (no linear trace of size or stopwatch numbers). Then test whether X⊥ predicts the NFL targets (the context-adjusted game traits from papers 1, 4 and 5; separation-over-expected; pressure-over-expected), and compare with (a) Z alone, (b) Z + X⊥, and (c) **the paper's own control: erase a random subspace of the same rank** to show the drop is concept-specific.
- Visualisation: a UMAP or 2-D projection of X before erasure (clusters by weight and speed) and after (what remains is "movement style"). Plus a probe-accuracy chart showing recovery of 40 time and weight from X falling from high R² to about 0 after erasure. This is a compact, persuasive figure.

**Skeptical notes (important).**
- For a *linear* incremental-validity question, LEACE is close to the textbook **Frisch–Waugh–Lovell residualisation** (X regressed on Z), and a nested model comparison Y ~ Z against Y ~ Z + X with grouped CV gives the same answer. LEACE adds real value in three places: (i) it produces a **Z-free embedding usable without Z at inference** and minimal in Mahalanobis distance, which is good for viz and for downstream nonlinear models; (ii) a citable optimality guarantee; (iii) the random-subspace control. Present it as a principled residualisation, not magic.
- **Nonlinear leakage**: speed could be recoverable through nonlinear functions of X. After erasure, run a nonlinear probe (GBM, k-NN) predicting Z from X⊥ and report its R². If it is far above 0, use richer erasure on polynomial features or say so honestly.
- Small n with large d: Σ_XX is poorly estimated, so use shrinkage (Ledoit–Wolf) before whitening, keep d well below n, and fit within folds.
- **Missing Z**: many top prospects skip Combine tests. Missingness is informative, so handle it with indicators, imputation, or a subset analysis. Do not drop rows silently.
- Erasing Z from X does not make X⊥ "causal". Y can still depend on Z, which is why model (b) keeps Z.

**Transfer rating: 4** (a sensible, rigorous, cheap headline analysis for the data-science score. It is novel in sports analytics framing even though mathematically close to residualisation.)

---

## Synthesis: recommended research line from this batch

**Working title:** *"Beyond the stopwatch: what Combine movement reveals that the 40 doesn't, and where it shows up on Sundays."*

1. **Combine side.** Build interpretable movement features X from drill tracking. Use LEACE (paper 6) to remove the linear content of traditional measures Z, which gives X⊥ "movement beyond size and speed". Report the probe charts and the random-subspace control.
2. **Game side: link to traits and stages, not to box scores.**
   - Context-adjusted kinematic capacity per player, the "game intrinsics" with a player random effect (RMA framing, paper 1).
   - Reaction delay τ* and mirroring fidelity from delay-correlation in WR–CB pairs (pigeons, paper 5), with TE as a robustness check (paper 2).
   - Stage residuals over a calibrated context model: separation at release, break and arrival; get-off time and time-to-pressure (EPV decomposition, paper 4). Optionally use personal braking envelopes for pursuit (paper 3).
3. **Tests.** (i) Incremental out-of-sample value of X⊥ over Z for each game trait, by position, with player-grouped CV, bootstrap CIs and a permutation null. (ii) The **mechanics versus processing split**: what share of game τ* is explained by Combine mechanics, and whether the residual predicts separation or coverage outcomes.
4. **Guard-rails the judges will look for.** Reliability of each game metric (split-half), with correlations disattenuated or bounded by it. Selection on playing time (report who is missing; IPW or at least a sensitivity analysis). Few players per position, so pre-specify a short list of hypotheses. The 2025 class has a single season.

What to avoid: literal RL or sim-to-real modelling (no simulator, actions or rewards), traffic-wave "collective stabilisation" metaphors, and team-level hierarchy networks. All three are exotic and their football payoff is weak.

| Paper | Transferable piece | Rating |
|---|---|---|
| RMA (Kumar et al. 2021) | Context-adjusted game capacity; "Combine = simulator" framing; teacher→student only if needed | 3 |
| Butail et al. 2016 (TE) | Net transfer entropy for WR–CB influence (robustness check) | 3 |
| Stern et al. 2018 (traffic waves) | Δx–Δv phase space with personal braking parabolas from Combine deceleration | 2 |
| Fernández, Bornn & Cervone 2021 (EPV) | Decompose outcomes into calibrated stages; test player-feature augmentation | 4 |
| Nagy et al. 2010 (pigeons) | Delay-correlation τ* as reaction delay; trait-stability checks; mechanics vs processing split | 4 |
| LEACE (Belrose et al. 2023) | Erase traditional measures from the movement embedding; incremental validity with random-subspace control | 4 |
