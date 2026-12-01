# 04 — Cross-domain papers (batch A): what transfers to Combine → NFL

Scope: six papers from `Various Domains Papers/`, read for abstract, method and results. For each one: citation, core idea, method, the **transferable mechanism** (what plays the role of what in Combine→NFL), how we would build it with our data, why it could fail, and a transfer rating from 1 to 5.

Setting reminder: about 500 prospects (2023–2025 classes). Combine drills at 10 Hz (x, y, s, a, dir) are closed, standardized tasks. NFL regular-season tracking at 10 Hz plus play-level metrics (separation, pressure, ...) are open and contextual. 10 Hz gives a 5 Hz Nyquist limit and a single centroid per player, so there is no posture data. Each position group has small n (about 40–90 per position across three classes). The 2025 class has at most one season.

Theme flag (**same latent capacity expressed in different environments**): marked with ★ where the paper frames it.

---

## 1. Aikens et al. (2024) — Learning shapes the development of migratory behavior

**Citation.** Aikens, E.O., Nourani, E., Fiedler, W., Wikelski, M., Flack, A. (2024). *Learning shapes the development of migratory behavior.* PNAS 121(12): e2306389121. doi:10.1073/pnas.2306389121

**Core idea.** This paper tests the *exploration–refinement hypothesis*. Young white storks explore and save energy. As they gain experience they switch to faster, more direct, more energetically costly migration, which means information is acquired early and exploited later. The sample is 40 storks and 301 migration events, tracked from fledging for up to 7 years with GPS and accelerometry.

**Method (brief).**
- Outcomes per migration event: duration (from Net Squared Displacement), cumulative ODBA (accelerometer-based energy proxy, a running-mean-detrended sum of |acc| over 3 axes), **route fidelity** = Dynamic Time Warping distance between an individual's route in year t−1 and year t, and **straightness** = Euclidean distance / path length, both for whole routes and for "deviation segments" where the bird left last year's corridor (99% Brownian-bridge utilization contour).
- Linear mixed-effects models: `outcome ~ age + season + wind support + crosswind + uplift + (1 + age | individual)`. CIs come from a semiparametric bootstrap (lme4 bootMer, 1000 sims). Paired t-tests compare straightness at t−1 and t.
- Results. Age reduces duration (std. β ≈ −0.35). Age increases ODBA. Age reduces DTW dissimilarity (β ≈ −0.6). Spring routes become straighter (mean diff −0.05, p<0.001). Survivorship is checked by refitting on long-lived birds only, and the conclusions held.

**Transferable mechanism.** Within-individual developmental refinement, with environmental confounders controlled and individual random slopes.
- Stork age → **NFL experience** (game or snap index within a career, rookie → year 2/3).
- Route fidelity (DTW year-to-year) → **route-execution consistency**: DTW between a WR/TE's repetitions of the same route concept (or a DB's backpedal-and-break) across games.
- Straightness of deviations → **efficiency of breaks** (path length vs chord, time lost at the stem-to-break transition).
- ODBA (energy) vs duration (time) trade-off → **∑|a| or jerk per yard** vs time to depth. Do rookies "save energy" and veterans "spend it to be quick"?
- Wind/uplift covariates → **context covariates** (coverage, press vs off, defender cushion, down & distance).
- The Combine slots in as a **baseline-capacity moderator**: `metric ~ exp × combine_feature + context + (1 + exp | player)`. The football question becomes: *does Combine agility (3-cone/shuttle tracking features) predict the starting level, or the learning slope, of in-game route efficiency?* An "intercept vs slope" result is decision-relevant. "High-agility players start efficient" and "high-agility players improve faster" carry different draft and development implications.

**Implementation with our data.** Route segmentation needs route labels or a clustering of routes (precomputed play metrics may help). DTW on time-normalized (x,y) relative to the line of scrimmage. Per player-game aggregation. lme4/statsmodels mixed model with bootstrap CIs. Figure: spaghetti plot of per-player route-fidelity trajectories coloured by Combine tercile. This maps directly onto the paper's Fig 3–4 and is a strong visual.

**Why it might fail.**
- Short horizon: 2025 draftees have ≤1 season, so the slope is estimable mainly for the 2023–24 classes.
- **Survivorship and selection.** Players who don't get snaps vanish, much as storks that died are excluded. Snap share is itself a function of perceived development. Mitigate with a Heckman-style or snap-threshold sensitivity analysis, mirroring the paper's long-lived-only refit.
- Scheme/coordinator changes confound "learning". Route consistency may reflect play-calling rather than skill.
- Rookie vs vet differences in a cross-section are not development, so within-player slopes are required.

**Transfer rating: 4/5.** This is the most "sports-sensible" import. It is a mixed-effects learning-curve design with Combine as the moderator, it is interpretable, and it can be visualized well.
★ Partial theme match: the same bird under different environmental conditions, with environment entered as covariates. It does not explicitly frame closed vs open tasks.

---

## 2. Smaragdis & Brown (2003) — NMF for Polyphonic Music Transcription

**Citation.** Smaragdis, P., Brown, J.C. (2003). *Non-Negative Matrix Factorization for Polyphonic Music Transcription.* IEEE WASPAA 2003, pp. 177–180 (MERL TR2003-139).

**Core idea.** Factor a magnitude spectrogram X (freq × time, ≥0) as X ≈ W·H. Columns of W are note spectra and rows of H are note activations over time. Notes are learned purely from observation, with no music-theory priors.

**Method (brief).**
- Costs: Frobenius ‖X − WH‖ (Eq. 1), or a KL-like divergence D = ‖X⊗ln(X/WH) − X + WH‖ (Eq. 2). Optionally a sparsity/energy penalty C₂ = ‖X − WH‖ + λ‖H‖ (Eq. 4).
- Updates: gradient with non-negativity clipping, or the Lee–Seung multiplicative rules (Eq. 7).
- Rank R controls summarization. With R > #notes, the KL cost pushes extras into spiky low-energy "noise" components that are easy to discard.
- **Key failure and fix.** Two notes that always sound together are learned as *one* component. Adding passages where those notes appear in isolation separates them. The first 6 bars of a Bach fugue were transcribed with only two errors.

**Transferable mechanism.** ★ *A clean, isolated rendition teaches the parts that are then used to read a mixed signal.* This is the closest analog in this batch to closed → open.
- Musical notes → **movement primitives** (acceleration burst, deceleration/plant, lateral cut, re-acceleration, curvilinear run).
- Isolated notes (fugue bar 1) → **Combine drills**. The 3-cone, shuttle, 40 and position drills present primitives in isolation.
- Polyphonic passage → **game play**, where primitives overlap and are modulated by context.
- Practical recipe: build a non-negative representation per player-window, for example a short-time spectrum or binned histograms of [speed, |accel|+, |accel|−, |angular velocity|] at 10 Hz. Learn **W on Combine windows** (league-wide or per position). Then **freeze W and fit only H on game windows** (NNLS / multiplicative H-update).
- Outputs: (i) the *game activation profile* of each primitive, i.e. how often and how intensely a player uses "Combine-type" moves in games; (ii) **game reconstruction error with the Combine dictionary**, a direct measure of *how much of what the player does in games the Combine sampled at all*. The paper's lesson about fused components implies something testable: primitives that the Combine never isolates (e.g., deceleration while tracking a receiver) cannot be learned from Combine data alone.

**Why it might fail.**
- Combine data per player are tiny: a few reps of each drill, many seconds of data in total. A per-player W is not identifiable, so W must be position-pooled.
- At 10 Hz with centroid-only data, "spectra" are coarse (≤5 Hz). The spectral harmonic structure that makes NMF work for piano has no clear analog in kinematics.
- NMF is non-unique and sensitive to R and initialization. Results need stability checks (consensus NMF across seeds).
- The football value is in the *coverage/reconstruction* framing, not in the factorization itself. The sensible version can be done with simpler binned-feature NMF or plain clustering.

**Transfer rating: 3/5.** The conceptual analogy is excellent and useful for the write-up: "the Combine plays isolated notes, the game is the fugue". The method is usable in a pooled form. A per-player dictionary is not credible.

---

## 3. Kobak, Brendel et al. (2014) — Demixed PCA (dPCA)

**Citation.** Kobak, D., Brendel, W., Constantinidis, C., Feierstein, C.E., Kepecs, A., Mainen, Z.F., Romo, R., Qi, X.-L., Uchida, N., Machens, C.K. (2014). *Demixed principal component analysis of population activity in higher cortical areas reveals independent representation of task parameters.* arXiv:1410.6031 (later eLife 2016).

**Core idea.** Neurons show "mixed selectivity". dPCA finds a low-dimensional linear decomposition whose components each carry variance from **one** task parameter (stimulus, decision, time, or interaction) while still reconstructing the data nearly as well as PCA.

**Method (brief).**
- Trial-averaged, centred data X (N neurons × S·Q·T). ANOVA-style **marginalization** X = X_t + X_st + X_dt + X_sdt, where X_t = ⟨X⟩_sd and so on.
- Loss L = Σ_φ ‖X_φ − F_φ D_φ X‖² + λ‖D_φ‖². Decoder D and encoder F are not constrained to be orthogonal. The problem is solved as reduced-rank regression: A = X_φX⁺, project to the top-q singular subspace of AX, factor. λ is chosen by held-out "pseudo-trial" cross-validation.
- Findings: **condition-independent components dominate (70–90% of variance)**. Task parameters are demixable with near-orthogonal axes. Parameter-coding subspaces *rotate over time within a trial*.
- Stated limits: discrete parameters only, with all combinations present. Needs roughly ≥100 neurons. Uses trial averages and ignores trial-to-trial variability.

**Transferable mechanism.** ★ Separating "who" from "where/when" in the variance of a high-dimensional behavioral signal.
- Neurons → **kinematic features** (or feature × time-bin), e.g. speed, accel, |turn rate|, distance to nearest defender, for a position group.
- Task parameters → **context** (man vs zone, press vs off, route family; for edge rushers: run vs pass, chip vs no chip) and **player type** (Combine-derived tercile/cluster).
- Time → **play phase** aligned to snap (and throw/pressure events, with piecewise-linear time-warping as the paper did for self-paced rat trials).
- Questions it answers: *how much of in-game kinematic variance is generic play-phase structure* (the expected "condition-independent" share is huge), how much is context, and how much is **player-type** that the Combine could plausibly predict? Does a Combine-type × context *interaction* exist? An example would be explosive players expressing their burst only versus off coverage.
- Visual payoff: a single dPCA summary figure (component traces coloured by condition, plus a variance pie) is an elegant, judge-friendly graphic.

**Why it might fail.**
- Too few "neurons". Our feature set has maybe 10–40 dims, while dPCA needs high dimensionality for its demixing guarantees.
- Every context × Combine-tier cell must be populated *within position*. With n≈60 WRs and 3 tiers × 2–3 contexts, the cells get thin.
- Continuous Combine measures must be discretized, which loses information. The paper itself notes that regression-based demixing (Mante et al. 2013) handles continuous parameters.
- **Sensible alternative:** crossed random-effects / variance-components models (player, context, player×context) give the same "how much is the player" answer with uncertainty. dPCA is best used as the *exploratory visual* on top of that.

**Transfer rating: 3/5.** The framing is right: demixing latent capacity from environment. The method is borderline for our dimensionality and n. Use it as viz and exploration, and keep mixed models as the inferential backbone.

---

## 4. Berman, Choi, Bialek & Shaevitz (2014) — Mapping the stereotyped behaviour of freely-moving fruit flies

**Citation.** Berman, G.J., Choi, D.M., Bialek, W., Shaevitz, J.W. (2014). *Mapping the stereotyped behaviour of freely moving fruit flies.* J. R. Soc. Interface 11: 20140672. arXiv:1310.4249. (Code: MotionMapper.)

**Core idea.** An unsupervised behavioural map. Postural time series are turned into multi-scale spectral features and embedded in 2-D. Density peaks are stereotyped behaviours, about 100 of them. Flies are stereotyped about 50% of the time. Groups (males vs females) are compared pixel-wise on the map.

**Method (brief).**
1. Register images, then PCA to 50 postural modes (count chosen against a column-shuffled null eigenvalue).
2. Morlet wavelet amplitudes at 25 dyadic frequencies (1–50 Hz) per mode, giving a 1,250-D vector per time point. Each vector is normalized to sum to 1 so it can be treated as a distribution.
3. Distance = KL divergence. Embedding with **t-SNE** (perplexity ≈ 32 via entropy H=5) on 35k sampled points; remaining points are re-embedded.
4. Gaussian-smoothed density, then **watershed** segmentation into 122 regions. Trajectory speed in the map is bimodal (pause vs move), and pauses define stereotyped bouts. Phase reconstruction shows periodic orbits (gaits).
5. Group differences: a Wilcoxon rank-sum per map location on individual densities.

**Transferable mechanism.** ★ A **shared behavioural vocabulary** into which both environments are projected.
- Fly posture modes → **player kinematic channels** (speed, signed tangential accel, angular velocity/curvature, lateral accel). There is no posture at 10 Hz.
- Wavelet spectrogram → wavelet/multi-window features over 0.2–5 Hz on those channels, giving short "movement syllables" of roughly 0.5–2 s.
- Embed **Combine windows and game windows jointly** (or fit the map on games and project Combine windows into it), then compute per-player densities in each environment. This yields three football-useful outputs:
  1. **Construct coverage map**: which regions of the *game* movement repertoire the Combine samples (3-cone ≈ plant-and-cut regions, 40 ≈ linear-acceleration regions) and which it never touches (backpedal-to-break, mirror steps, re-acceleration after contact). This is a direct, visual critique of what the Combine measures.
  2. **Individual signature transfer**: does a player's within-Combine density in the shared regions predict his within-game density in the same regions? A test of "same capacity, different environment" on common ground.
  3. Group contrasts (drafted round, position, starter vs not) via per-location rank tests, as the paper does for males vs females.

**Why it might fail.**
- 10 Hz centroid data lose most "posture". Frequencies above about 3 Hz are noisy, so stereotypy will be coarse.
- t-SNE distances are not metric and the map is seed-dependent. Statistics should be done in the high-D space or with UMAP plus stability checks. Watershed region labels are partly subjective (the authors admit their region grouping was visual).
- Combine "stereotypy" is imposed by the drill, so density peaks there are trivial. The interesting part is only the *overlap* region.
- Pixel-wise tests on about 500 players need multiple-comparison control.

**Transfer rating: 4/5** for the shared-map/coverage idea. Its football utility and visual quality are high and the claims stay modest. It is weaker (2/5) if used to predict NFL performance directly.

---

## 5. Reiss, Schulze, Sesterhenn & Mehrmann (2018) — The shifted proper orthogonal decomposition (sPOD)

**Citation.** Reiss, J., Schulze, P., Sesterhenn, J., Mehrmann, V. (2018). *The shifted proper orthogonal decomposition: a mode decomposition for multiple transport phenomena.* SIAM J. Sci. Comput. 40(3); arXiv:1512.01985v3.

**Core idea.** POD/SVD handles transport badly. A moving pulse is a diagonal in space-time and is not low-rank, so it needs more than 80 POD modes where the truth is 2. sPOD adds time-dependent shifts T^{c_k} so that each transported structure is low-rank *in its own co-moving frame*: X ≈ Σ_k T^{c_k}(U^k Σ^k V^{kᵀ}).

**Method (brief).**
- Multi-Shift & Reduce: for each candidate velocity c_k, shift back with T^{−c_k}, run an SVD and truncate. The sPOD iteration then repeatedly decomposes the residual R = X − X̃ in each frame, solves a least-squares fit of the mode amplitudes, re-SVDs and updates, until ‖R‖ stops decreasing.
- **Velocity detection**: scan the shift velocity and look for maxima of the leading singular value of the shifted snapshot matrix. Since ‖X‖_F is shift-invariant, energy concentrates in the leading mode when the frame is right.
- Results: 2 modes reach about 10⁻¹³ error on the wave-equation pulse, vs more than 80 POD modes. Gains are smaller on a 2-D vortex pair. The decomposition is non-unique (offsets, redundant frames).

**Transferable mechanism.** Mostly a *methodological warning plus a registration trick*, not a model.
- The lesson: **align before you reduce.** PCA on raw x,y or on unregistered speed curves mixes "when" and "what". In our data the analogs are: (a) **temporal registration** of drill and route speed curves (start/reaction offset, time-to-break) before functional PCA; (b) **re-expressing game motion in a co-moving frame** (relative to the ball carrier, target receiver or nearest defender) so that the same skill becomes low-rank across plays. This is essentially what separation metrics already do.
- The "scan the shift and maximize the leading singular value" idea becomes: **choose the reference frame or alignment event** (snap, break, throw, defender's hip turn) that makes the players' curves most low-rank. This is a principled, data-driven way to pick the event alignment for curves.

**Why it might fail.** Our data are per-player trajectories, not spatial fields with multiple superposed transports, so the sPOD machinery is overkill. Standard functional-data curve registration (time-warping, landmark alignment) does the job with known statistical properties. Non-uniqueness and periodic boundary assumptions do not fit football.

**Transfer rating: 2/5.** Keep the principle ("low-rank in the right frame"). Do not import the algorithm.
★ Weak theme match: the same structure looks different in different frames of reference. That is a frame issue, not an environment issue.

---

## 6. Cheng, Liu, Yau & Ré (2026) — Plato's Key (Hazy Research blog)

**Citation.** Cheng, V., Liu, J., Yau, M., Ré, C. (Nov 25, 2026). *Plato's Key.* Hazy Research blog, Stanford. This is a **blog post, not peer-reviewed.**

**Core idea.** It tests the Platonic Representation Hypothesis *functionally*. Can one LLM use another's hidden state? A closed-form **rotation + one global scale** maps a donor LLM's subject "key" into a recipient LLM's space well enough to flip factual recall ("France" → recipient answers "Paris").

**Method (brief).**
- Centre the keys. Orthogonal Procrustes: Z̃_B Z̃_Aᵀ = UΣVᵀ, R = UVᵀ, s = ‖Z̃_B‖_F/‖Z̃_A‖_F, and ẑ_B = μ_B + sR(z_A − μ_A). The map is fit on fewer than 5,000 facts that both models know. Layers are chosen on validation by *transfer accuracy*.
- Results across 12 LLMs and 20 pairs: median transfer 41% vs a **self-swap ceiling of 55%** (i.e., 73% of ceiling), with controls ≤2.2%. **More flexible maps (ridge, MLP, whitened) rarely beat the rotation**, and least-squares scaling underestimates the scale. **Geometric similarity ≠ functional transfer**: choosing layers by mutual-kNN similarity gives about 4.5% transfer, roughly a tenth of what choosing by transfer gives. Rotations chain A→B→C with 99% retention. Using 256 PCs retains 74%. Rotated donor keys recover 18% of "dark memories" (facts the recipient stores but fails to recall).

**Transferable mechanism.** ★★ This is the most explicit statement in the batch of "same latent content, different coordinate system".
- Donor LLM → **Combine representation space** (per-player vector from drill tracking: phase-wise speed/accel features, curve-FPCA scores).
- Recipient LLM → **game representation space** (per-player vector from game tracking: route/rush kinematic profile, for example from the Berman-style map densities or summary kinematics).
- Paired facts → **players observed in both** (training split). The map is low-capacity Procrustes + scale, possibly after PCA to the same k. That suits n≈500 *better* than flexible learners, a point the paper's "rotations beat MLPs" result supports.
- **Functional test, not similarity test.** Do not stop at CCA/RSA similarity between spaces. Measure (a) **identification**: for held-out players, does the mapped Combine vector retrieve the player's own game vector (top-k rank among same-position peers, compared with a shuffled-rotation control)? (b) **downstream utility**: plug the mapped vector into a game-outcome model (separation, pressure rate) and compare with the player's actual game vector as the "self-swap" ceiling. "Fraction of ceiling" is a clean, communicable metric.
- **"Dark memories" analog → "dark athleticism"**: players whose mapped Combine vector predicts a game profile they do not show. Candidate explanations are usage, scheme, injury or skill bottlenecks, and this is a football-useful scouting/development flag. It must be presented as hypothesis-generating, not as a verdict.

**Why it might fail.**
- n per position is about 50–90 and dims must be small (k≈3–8 after PCA). With so few dimensions, Procrustes is close to "constrained linear regression", so the novelty sits in the *evaluation protocol*, not in the map.
- Shared latent structure may be essentially 1–2 dims (size/speed). Retrieval accuracy then reduces to "fast players stay fast", which is true but not new. Report it against a baseline of plain 40-time/weight.
- Game vectors are contaminated by role and scheme (slot vs outside WR, coverage mix). Residualize them on context first (see dPCA / mixed models).
- Survivorship: only players with enough snaps have stable game vectors.
- The source is a 2026 blog with no peer review. Cite it as inspiration and lean on established Procrustes/representation-alignment literature for rigor.

**Transfer rating: 4/5.** It provides the cleanest conceptual spine for the project ("Combine and game are two coordinate systems for one athlete; test whether a simple change of coordinates lets one stand in for the other"). Its key methodological lesson ("functional transfer, not geometric similarity, and simple maps beat flexible ones at small n") is exactly right for our data.

---

## Synthesis: a sensible research line built from this batch

| Paper | Role in the project | Rating |
|---|---|---|
| Plato's Key | Spine: Combine space → game space via Procrustes; evaluate by held-out identification and fraction-of-ceiling; "dark athleticism" residuals | 4 |
| Berman MotionMapper | Shared movement vocabulary; **construct-coverage map** (what game movement the Combine samples) | 4 |
| Aikens storks | Within-player learning curves; Combine as moderator of intercept vs slope; DTW route fidelity | 4 |
| Smaragdis NMF | "Isolated notes vs fugue" framing; Combine-dictionary reconstruction error as coverage metric (pooled only) | 3 |
| dPCA | Demix player vs context vs play-phase; one-figure viz (mixed models carry inference) | 3 |
| sPOD | Principle: align/register before reducing; choose alignment event by low-rankness | 2 |

**Proposed line (sensible, not exotic).** *"Same athlete, two coordinate systems."*
1. Build per-player kinematic representations in both environments on a **shared movement map** (Berman-style, at modest resolution). This shows which game movements the Combine actually samples, which is football-useful in its own right.
2. Fit a **low-capacity alignment** (Procrustes + scale, within position) from Combine to game space. Evaluate it **functionally** on held-out players (identification rank, fraction of self-ceiling for predicting separation/pressure) against a 40-time/weight baseline and shuffled controls.
3. Model **development**: within-player mixed models of in-game efficiency/consistency over experience, with Combine features moderating intercept vs slope, and survivorship sensitivity checks.
4. Report "dark athleticism" residuals cautiously, as context-adjusted hypotheses.

**Common risks across all six:** small n per position; at most 1–2 seasons for later classes; selection into snaps; scheme confounding; 10 Hz centroid-only resolution. Pre-register a simple baseline (40/weight/RAS-like) and require every fancy method to beat it out-of-sample.
