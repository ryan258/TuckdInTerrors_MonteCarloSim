# Tuck’d-In Terrors: game improvement study

**Date:** October 9, 2026. **Decision owner:** Ryan. **Status:** completed exploratory study; no proposed game change adopted.

## Resume here

The most useful next work is to repair the Choir setup victory, establish a playable Loop recipe, and improve objective-aware player decisions before a larger balance campaign. The simulator exposes these issues clearly; it does not yet establish expert play or the game’s optimal difficulty.

- Finished: catalog validation, four focused smoke checks, the eight-objective × three-policy behavior matrix, verified replay exports, decision audits, and three numerical candidate comparisons.
- Evidence: 34 experiments and **1,462 new simulated games**, comprising 462 baseline games and 1,000 discovery games. The baseline plan allowed 480; the scoring Infinity cell stopped after its first diagnostic at game 2. Its remaining 18 seeds were not run.
- Diagnostics: two `BUDGET_TURNS` outcomes in Stitched Infinity. No `ENGINE_ERROR` or `BUDGET_ACTIONS` outcomes occurred in the attempted samples. Both diagnostic seeds have verified traces.
- No human playtests, full test suite, browser/keyboard/assistive-technology acceptance, installed-package checks, or large confirmation campaign were performed. None is marked passed.
- Base card/objective data and engine/policy code were left unchanged. Variants exist only in experiment snapshots. Existing local work was preserved; nothing was staged, committed, pushed, deployed, or published.

## Configuration and reproducibility

- Python/platform: see `environment.json`; the executed interpreter was Python 3.14.7.
- Git HEAD: `21511ab14721ce94d5089294c3e913cbc0269761`. The checkout already contained substantial modified and untracked rebuild work. The saved Git status and runtime archive capture that distinction.
- Rules version: `1.0.0`.
- Engine SHA-256: `a4ac136421160c06f44e6fd149198f2c5c365ba64cf5e83cf5928c3fe07d5a8f`.
- Base content SHA-256: `47a7b9da0c78256492d57c87f6c5e63e88d6023a47a6a3330dad887da98eb67a`.
- Baseline seeds: 0–19, with all three policies. Infinity/scoring contains only seeds 0–1 because its cell hit the diagnostic stop gate.
- Discovery seeds: 1000–1099, fixed before each comparison, with scoring and greedy policies. These are discovery data, **not held-out confirmation**.
- Database: `workbench.sqlite3`, isolated from Ryan’s default notebook. No browser server was started against this database.
- Definitions and predeclared questions: `candidate-plan.json`; all three variant JSON files are preserved, including unsuccessful candidates.
- Original executable snapshot: `runtime-snapshot.tar.gz`, captured before experiments. It contains current runtime source, data, assets, focused-test sources, and documentation; it is not a full project/environment backup.

Four documented gates passed: deck quantities/reserved duplicates, first-turn mana/deadline, non-mutating rejected action, and experiment persistence/pause/resume/replay. See `smoke-tests.txt`. These limited gates establish workflow readiness, not comprehensive rules fidelity.

## Baseline behavior matrix

Every row uses unchanged content and the named policy. Wins include primary and alternative victories; the columns keep those paths separate. Intervals are Wilson intervals over valid outcomes. Do not pool policy rows as independent evidence or interpret the diagnostic-excluded percentages as balance estimates.

| Objective | Policy | Valid / attempted | Primary / alternative / Nightfall | Diagnostic | Win rate (95% interval) | Mean turns to win | Mean actions / dead turns |
|---|---|---:|---:|---|---|---:|---:|
| OBJ01 | greedy_ai | 20 / 20 | 14 / 2 / 4 | 0 | 80.0% (58.4–91.9%) | 3.12 | 12.75 / 0.00 |
| OBJ01 | random_ai | 20 / 20 | 10 / 1 / 9 | 0 | 55.0% (34.2–74.2%) | 3.18 | 8.75 / 0.60 |
| OBJ01 | scoring_ai | 20 / 20 | 11 / 2 / 7 | 0 | 65.0% (43.3–81.9%) | 3.46 | 13.60 / 0.10 |
| OBJ02 | greedy_ai | 20 / 20 | 0 / 15 / 5 | 0 | 75.0% (53.1–88.8%) | 5.27 | 26.00 / 0.05 |
| OBJ02 | random_ai | 20 / 20 | 0 / 3 / 17 | 0 | 15.0% (5.2–36.0%) | 6.00 | 19.20 / 0.90 |
| OBJ02 | scoring_ai | 20 / 20 | 0 / 16 / 4 | 0 | 80.0% (58.4–91.9%) | 5.44 | 24.80 / 0.00 |
| OBJ03 | greedy_ai | 20 / 20 | 0 / 20 / 0 | 0 | 100.0% (83.9–100.0%) | 0.05 | 0.10 / 0.00 |
| OBJ03 | random_ai | 20 / 20 | 0 / 20 / 0 | 0 | 100.0% (83.9–100.0%) | 0.20 | 0.45 / 0.05 |
| OBJ03 | scoring_ai | 20 / 20 | 0 / 20 / 0 | 0 | 100.0% (83.9–100.0%) | 0.05 | 0.10 / 0.00 |
| OBJ04 | greedy_ai | 20 / 20 | 0 / 0 / 20 | 0 | 0.0% (0.0–16.1%) | — | 28.25 / 0.05 |
| OBJ04 | random_ai | 20 / 20 | 0 / 0 / 20 | 0 | 0.0% (0.0–16.1%) | — | 18.75 / 0.90 |
| OBJ04 | scoring_ai | 20 / 20 | 0 / 0 / 20 | 0 | 0.0% (0.0–16.1%) | — | 29.65 / 0.00 |
| OBJ05 | greedy_ai | 20 / 20 | 0 / 19 / 1 | 0 | 95.0% (76.4–99.1%) | 3.74 | 21.75 / 0.00 |
| OBJ05 | random_ai | 20 / 20 | 0 / 8 / 12 | 0 | 40.0% (21.9–61.3%) | 6.00 | 26.80 / 0.90 |
| OBJ05 | scoring_ai | 20 / 20 | 0 / 18 / 2 | 0 | 90.0% (69.9–97.2%) | 3.00 | 17.45 / 0.00 |
| OBJ06 | greedy_ai | 20 / 20 | 7 / 13 / 0 | 0 | 100.0% (83.9–100.0%) | 3.25 | 25.25 / 0.00 |
| OBJ06 | random_ai | 20 / 20 | 5 / 6 / 9 | 0 | 55.0% (34.2–74.2%) | 4.45 | 25.20 / 0.75 |
| OBJ06 | scoring_ai | 20 / 20 | 10 / 9 / 1 | 0 | 95.0% (76.4–99.1%) | 2.11 | 20.05 / 0.00 |
| OBJ07 | greedy_ai | 20 / 20 | 5 / 15 / 0 | 0 | 100.0% (83.9–100.0%) | 8.60 | 36.40 / 1.35 |
| OBJ07 | random_ai | 19 / 20 | 3 / 16 / 0 | BUDGET_TURNS: 1 | 100.0% (83.2–100.0%) | 9.63 | 32.26 / 2.42 |
| OBJ07 | scoring_ai | 1 / 2 | 1 / 0 / 0 | BUDGET_TURNS: 1 | 100.0% (20.7–100.0%) | 7.00 | 35.00 / 0.00 |
| OBJ08 | greedy_ai | 20 / 20 | 12 / 8 / 0 | 0 | 100.0% (83.9–100.0%) | 3.95 | 20.95 / 0.55 |
| OBJ08 | random_ai | 20 / 20 | 13 / 6 / 1 | 0 | 95.0% (76.4–99.1%) | 5.00 | 18.45 / 1.25 |
| OBJ08 | scoring_ai | 20 / 20 | 19 / 1 / 0 | 0 | 100.0% (83.9–100.0%) | 3.05 | 10.50 / 0.85 |

## Findings and proposed game changes

### 1. Choir of Forgotten Things ends before there is a game to play

In the 20-seed baseline, **19/20 games per policy won during setup**, and all 20 eventually won through the alternative route. The scenario starts Ghost Doll in play and reveals First Memory into play. First Memory counts as two generator slots; a different Ghost Doll design supplies the third slot. The threshold is three. The setup checks victory before turn 1. When First Memory shares Ghost Doll’s design, distinct-design counting delays the win; this occurred in one baseline seed.

This follows the current documented interpretation. It is a **scenario setup/goal interaction**, not evidence of a random engine crash. Generator eligibility still needs a precise tabletop definition: the implementation inspects effect identifiers and always includes First Memory under this scenario’s special rule.

**Tested candidate C01:** increase alternative generator threshold from 3 to 4. Across the discovery blocks, turn-zero wins changed from **94/100 to 0/100 for each of scoring and greedy**. All 100/100 games still won under each policy. Mean winning turns changed from 0.06 to 1.09 for scoring and 0.07 to 1.35 for greedy. Primary victories were only 1/100 and 3/100 under the candidate; the alternative route still dominates.

**Recommendation:** threshold 4 is a reasonable prototype patch for the narrow goal “require actual play.” It is insufficient evidence of a satisfying moderate scenario. For the fuller redesign, make assembling seven Spirits the intended experience, then adjust starting generators or the alternative goal so it rewards a different strategy and takes meaningful development. Those structural changes were not simulated here.

**Witness:** baseline OBJ03/scoring seed 0, event 9, records alternative victory at turn 0. On discovery seed 1000, baseline wins during setup; C01 plays Whispering Doll free on turn 1 (event 17) and wins at event 18. The candidate’s rare primary witness is seed 1002, event 83, with eight Spirits after Fluffstorm resolves. These are separate versioned configurations.

### 2. The Loop scenario needs a demonstrated route, not simply more time

All **60/60 unchanged baseline games** across three policies lost. In the observation-only replays of those games, the greatest same-Toy re-entry count seen in any turn was **two**, versus the primary goal of five. The alternate route requires six different Toy designs returned from discard to hand; the largest final count was two. Reanimating a Toy directly to play does not advance that alternate goal.

The supplied Recurring Cuddles ritual is once per physical copy per turn, including bouncing and recasting. Therefore a single starting copy is not a repeatable five-loop engine. This does not prove the scenario impossible: additional cards or better sequencing may create a route. It does show that its starting recipe, goals and tested policies are poorly aligned.

**C02:** reducing five loops to three produced only **3/100 scoring wins** and **1/100 greedy wins**, all primary. Their paired approximate differences were +3 percentage points (95% interval −0.36 to +6.36) and +1 point (−0.96 to +2.96). Both intervals include zero. No alternate victory was observed.

**C03:** extending Nightfall from round 5 to round 7 produced **0/100 wins under either policy**, matching each baseline. Mean actions grew from 28.58 to 39.28 for scoring and from 26.96 to 37.03 for greedy. This added execution without demonstrated success.

**Recommendation:** keep five same-turn loops as an advanced challenge until there is a legal, repeatable example. For the standard scenario, first provide a starting combination and explicit example that can reach its target. Possible redesigns include tracking repeat returns across the game or supplying enough complementary recovery effects; neither was implemented or tested. Choose between returning to hand and direct reanimation deliberately so the two objectives teach coherent strategies. Do not adopt the extra deadline as a standalone fix.

**Witness pair:** C02/scoring seed 1012 reaches its third re-entry on turn 5, earns Memory at event 185, and wins at event 191. Its unchanged baseline is saved as `paired-baseline-OBJ04-scoring_ai-seed-1012.json` and loses with the five-loop goal. The greedy changed outcome uses seed 1033, C02 event 183, with a matching baseline export. The starting ritual and its once-per-turn restriction are visible in the catalog snapshots.

### 3. The simulated players obscure Storm and First Memory objectives

Whisper Before Wake had **no primary victories in 60 baseline games**. All observed wins were the ten-total-Spirits alternative. In the replay audit there were 27 Fluffstorm casts: 19 at Storm 0, four at Storm 1, three at Storm 2, and one at Storm 3. Scoring’s four casts were at Storm 2 or 3; none approached the required Storm 5.

This is evidence of poor demonstrated sequencing, not proof that Storm 5 is impossible. Scoring increases Fluffstorm’s score as Storm rises, but it does not plan a complete five-cast chain. The policy named `greedy_ai` prioritizes a free Toy and otherwise selects a random non-pass action; it is not a strategy expert. Optional choices generally take a fixed beneficial-looking action rather than evaluate the final objective.

Threadbare Moon similarly showed **no First Memory primary wins in 60 baseline games**, despite 18/20 scoring and 19/20 greedy games winning through four different reanimations. This suggests an alternative-route dominance or targeting-policy question. It does not establish a need to lower every objective threshold.

**Recommendation:** add tactical examples for reaching Storm 5 and for reanimating the same First Memory three times. Evaluate a player that reserves combo pieces, selects reanimation targets by goal progress, and considers when to decline optional protection/sacrifices. Keep the current policies as baselines. In the tabletop rules, include an explicit Storm sequencing example and explain the difference between repeated First Memory reanimation and collecting different designs. Then tune the deadlines against competent play and Ryan’s desired experience.

### 4. Infinity can continue after meaningful progress has stopped

Scoring seed 1 hit the 100-turn budget with **93 dead turns**, an empty deck, zero Toys in play, two Rituals, six counted sacrifices and 174 Memory. It had already used its one Flashback and could not meet the empty-deck board requirement. Its remaining hand card was Fluffstorm. At turn 100, decision event 641, playing it was legal but scored −12 versus pass at −1. The policy kept passing. Casting it alone would not restore the missing Toys, so this witness does **not** prove that one overlooked action would win.

The same seed wins through the sacrifice alternative under greedy, but different actions consume randomness differently; that is a policy-comparison observation, not a controlled single-decision rescue. Random seed 19 also reached the budget, with an empty deck, five sacrifices and insufficient Rituals for primary victory. Both configurations retain the diagnostic outcome; neither is relabeled as a loss.

**Recommendation:** improve board preservation and recovery planning first. For tabletop play, consider a clearly written concession/no-recovery endpoint so the unlimited scenario does not require repetitive passing after its routes close. Define this with actual legal recovery options; a fixed turn cap or a repeated board snapshot alone is not enough. For the workbench, add a separate no-progress diagnostic and explain negative action scores in the replay. These are untested proposals.

### 5. Difficulty labels and alternative wins need an experience pass

Wild Night, labeled Hard, won **20/20 scoring, 20/20 greedy and 19/20 random baseline games**, with mean victory turns of 3.05, 3.95 and 5.00. Choirbox showed both victory routes and won 19/20 scoring, 20/20 greedy and 11/20 random. First Night retained wins and losses across policies: 13/20 scoring, 16/20 greedy and 11/20 random.

The setup guarantees Whispering Doll in Wild Night, and repeated entrance/start-turn rolls advance its primary goal. That may support a generous finale, which is a valid design choice. If Hard is meant to indicate strategic difficulty, the current behavior does not support that label well. These small samples have wide intervals, and human enjoyment/tension was not measured.

**Recommendation:** decide whether the sequence is an escalating challenge, a mechanic tutorial, or a story with a generous finale. Give each objective a clear intended experience. Make alternative victories a distinct rewarding route rather than an automatic shortcut that hides the featured mechanic. Preserve First Night and Choirbox as useful comparison scenarios while repairing the more pronounced problems. Use a simple progress aid for each scenario so different Toys, current Spirits, total created Spirits, same-turn loops and First Memory repetitions are not conflated.

## Fixed discovery results

All rows below used 100 valid games, seeds 1000–1099; there were no diagnostics. The immutable numerical change is in the manifest. Baseline rows are reused for the two OBJ04 candidates, not rerun as separate samples.

| Configuration | Policy | Primary / alternative / loss | Win rate (95% interval) | Mean turns to win | Mean actions | Setup wins |
|---|---|---:|---|---:|---:|---:|
| C01-choir-generators-4 OBJ03 | greedy_ai | 3 / 97 / 0 | 100.0% (96.3–100.0%) | 1.35 | 3.25 | 0 |
| C01-choir-generators-4 OBJ03 | scoring_ai | 1 / 99 / 0 | 100.0% (96.3–100.0%) | 1.09 | 2.04 | 0 |
| C02-loop-count-3 OBJ04 | greedy_ai | 1 / 0 / 99 | 1.0% (0.2–5.4%) | 3.00 | 26.80 | 0 |
| C02-loop-count-3 OBJ04 | scoring_ai | 3 / 0 / 97 | 3.0% (1.0–8.5%) | 5.00 | 28.54 | 0 |
| C03-loop-nightfall-7 OBJ04 | greedy_ai | 0 / 0 / 100 | 0.0% (0.0–3.7%) | — | 37.03 | 0 |
| C03-loop-nightfall-7 OBJ04 | scoring_ai | 0 / 0 / 100 | 0.0% (0.0–3.7%) | — | 39.28 | 0 |
| discovery-baseline OBJ03 | greedy_ai | 0 / 100 / 0 | 100.0% (96.3–100.0%) | 0.07 | 0.15 | 94 |
| discovery-baseline OBJ03 | scoring_ai | 0 / 100 / 0 | 100.0% (96.3–100.0%) | 0.06 | 0.11 | 94 |
| discovery-baseline OBJ04 | greedy_ai | 0 / 0 / 100 | 0.0% (0.0–3.7%) | — | 26.96 | 0 |
| discovery-baseline OBJ04 | scoring_ai | 0 / 0 / 100 | 0.0% (0.0–3.7%) | — | 28.58 | 0 |

The workbench’s approximate paired difference interval prints [0, 0] when every observed pair has the same win indicator. That follows from zero empirical variance; it **does not prove the true difference is exactly zero**. The Choir comparison changed pacing without changing win indicators, illustrating why win rate alone is inadequate. The Loop deadline comparison supplied no observed wins and a 0–3.7% individual Wilson range per policy; it does not prove mathematical impossibility. Improve the zero-discordance uncertainty presentation before treating it as an acceptance gate.

## Coverage and interpretation limits

- Baseline gameplay observed **11 of 16 objective victory paths**. Unobserved paths: OBJ02 primary, OBJ03 primary, both OBJ04 paths, and OBJ05 primary. C01 later observed OBJ03 primary under changed content, and C02 observed the reduced three-loop goal; these do not certify the original thresholds.
- All 462 baseline games were replayed with observation-only decision hooks. Every final-state hash matched its stored result. The hooks recorded legal alternatives and scores without changing decisions or consuming randomness. Replay equality establishes repeatability, not independently correct rules.
- Each distinct observed outcome category in each baseline/discovery cell has a saved checksum-verified witness. Missing categories remain absent. Annotated examples above focus on the most informative seeds; the complete witness index follows below.
- All 31 printed card definitions are preserved. A complete independently specified branch/edge-case fixture checklist was not executed. Existing tests and handler presence do not close that coverage. The seven-spirit human naming requirement was not simulated as a human experience.
- Generator eligibility, evolution, Memory Anchor, exile doubling, delayed “remains” timing and hand-limit wording still carry the ledger’s interpretation limits. No new design approval is inferred from this study.
- Policies use the same seed schedules but may diverge in later random events. Candidate intervals describe these recorded policies/content and do not measure fun, accessibility, expert strategy, or universal tabletop difficulty.
- Larger confirmation seeds 100000–100999 were reserved and remain unused. There is no reason to launch that campaign until the scenario/policy work produces a credible candidate. The runbook assigns the larger campaign and full suite to deliberate human operation.

## Prioritized next work

1. **Choir:** prototype threshold 4 for the setup-victory defect, then review whether its alternative still bypasses the intended Spirit-building experience. Acceptance: no setup victory and a meaningful demonstrated game before completion.
2. **Loop:** author a legal worked combination for the default goal, or redesign the standard goal/setup. Acceptance: a human-understandable route with bounded, meaningful actions; preserve five-loop mode only if its recipe is demonstrated.
3. **Player decisions:** tactical Storm/First Memory/board-preservation examples, optional-choice evaluation and objective progress scoring. Acceptance: known examples reached without hidden information; compare unchanged scenarios on fresh seeds.
4. **Infinity:** define recovery-aware stopping/concession and diagnostic behavior. Acceptance: distinguish recoverable waiting from a closed route without converting computation limits into game losses.
5. **Human experience:** play repaired Choir and Loop first. Record turns, meaningful choices, confusing bookkeeping, and fatigue. Calibrate the difficulty labels and alternative victories from that evidence.

These are recommendations, not adopted rules or claims of completed optimization. Ryan’s preference for a forgiving or demanding experience remains a design decision; no universal win-rate target was invented.

## Evidence index

- `run_study.py`: bounded matrix runner using the public experiment service; stops a configuration at its first diagnostic.
- `run_candidates.py`, `candidate-plan.json`, `C01/C02/C03-*-variant.json`: fixed exploratory candidate plan and exact numerical changes.
- `audit_decisions.py`, `decision-audit-summary.json`, `decisions-*.json`: observation-only legal-action/score replay audit.
- `matrix-log.jsonl`, `candidate-log.jsonl`: concise execution summaries; full identifiers are in the exports.
- `baseline-*.json`, `discovery-baseline-*.json`, `C01/C02/C03-*-1000.json`: complete manifests, catalog snapshots and individual results.
- `*-witnesses.json`: outcome-to-seed/game/file mapping and replay checksum verification.
- `*-game-*.json`, `paired-baseline-*.json`: verified traces and matched changed-outcome witnesses.
- `git-head.txt`, `git-status.txt`, `git-diff-summary.txt`, `environment.json`, `smoke-tests.txt`, `runtime-snapshot.tar.gz`: source/environment/gate provenance.
- `workbench.sqlite3`: persistent experiments, including the paused Infinity/scoring cell. Do not resume it merely to fill a table; its diagnostic remains under investigation.
- `evidence-manifest.json`: sizes and SHA-256 checksums for saved study files. Evidence under `results/` is ignored by Git and must accompany a handoff explicitly.

## Replay witness observations

The event numbers below are the engine’s zero-based `seq` values. Nightfall and turn-budget endings may be represented by the final turn snapshot rather than an explicit outcome event. Extra turns explain elapsed turns exceeding a scenario’s Nightfall round. Each linked file is a real exported witness, not a substitute for an independent rule fixture.

| Configuration | Seed / game index | Outcome | Elapsed turn / night round | Outcome or final snapshot event | Replay |
|---|---|---|---:|---:|---|
| C01-choir-generators-4-OBJ03-greedy_ai-1000 | 1000 / 0 | ALTERNATIVE_WIN | 1 / 1 | 17 | [C01-choir-generators-4-OBJ03-greedy_ai-1000-game-1-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/C01-choir-generators-4-OBJ03-greedy_ai-1000-game-1-ALTERNATIVE_WIN.json) |
| C01-choir-generators-4-OBJ03-greedy_ai-1000 | 1002 / 2 | PRIMARY_WIN | 2 / 2 | 81 | [C01-choir-generators-4-OBJ03-greedy_ai-1000-game-3-PRIMARY_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/C01-choir-generators-4-OBJ03-greedy_ai-1000-game-3-PRIMARY_WIN.json) |
| C01-choir-generators-4-OBJ03-scoring_ai-1000 | 1000 / 0 | ALTERNATIVE_WIN | 1 / 1 | 18 | [C01-choir-generators-4-OBJ03-scoring_ai-1000-game-1-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/C01-choir-generators-4-OBJ03-scoring_ai-1000-game-1-ALTERNATIVE_WIN.json) |
| C01-choir-generators-4-OBJ03-scoring_ai-1000 | 1002 / 2 | PRIMARY_WIN | 2 / 2 | 83 | [C01-choir-generators-4-OBJ03-scoring_ai-1000-game-3-PRIMARY_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/C01-choir-generators-4-OBJ03-scoring_ai-1000-game-3-PRIMARY_WIN.json) |
| C02-loop-count-3-OBJ04-greedy_ai-1000 | 1000 / 0 | LOSS_NIGHTFALL | 5 / 5 | 157 | [C02-loop-count-3-OBJ04-greedy_ai-1000-game-1-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/C02-loop-count-3-OBJ04-greedy_ai-1000-game-1-LOSS_NIGHTFALL.json) |
| C02-loop-count-3-OBJ04-greedy_ai-1000 | 1033 / 33 | PRIMARY_WIN | 3 / 3 | 183 | [C02-loop-count-3-OBJ04-greedy_ai-1000-game-34-PRIMARY_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/C02-loop-count-3-OBJ04-greedy_ai-1000-game-34-PRIMARY_WIN.json) |
| C02-loop-count-3-OBJ04-scoring_ai-1000 | 1000 / 0 | LOSS_NIGHTFALL | 5 / 5 | 160 | [C02-loop-count-3-OBJ04-scoring_ai-1000-game-1-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/C02-loop-count-3-OBJ04-scoring_ai-1000-game-1-LOSS_NIGHTFALL.json) |
| C02-loop-count-3-OBJ04-scoring_ai-1000 | 1012 / 12 | PRIMARY_WIN | 5 / 5 | 191 | [C02-loop-count-3-OBJ04-scoring_ai-1000-game-13-PRIMARY_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/C02-loop-count-3-OBJ04-scoring_ai-1000-game-13-PRIMARY_WIN.json) |
| C03-loop-nightfall-7-OBJ04-greedy_ai-1000 | 1000 / 0 | LOSS_NIGHTFALL | 7 / 7 | 194 | [C03-loop-nightfall-7-OBJ04-greedy_ai-1000-game-1-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/C03-loop-nightfall-7-OBJ04-greedy_ai-1000-game-1-LOSS_NIGHTFALL.json) |
| C03-loop-nightfall-7-OBJ04-scoring_ai-1000 | 1000 / 0 | LOSS_NIGHTFALL | 7 / 7 | 218 | [C03-loop-nightfall-7-OBJ04-scoring_ai-1000-game-1-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/C03-loop-nightfall-7-OBJ04-scoring_ai-1000-game-1-LOSS_NIGHTFALL.json) |
| baseline-OBJ01-greedy_ai-0 | 0 / 0 | LOSS_NIGHTFALL | 4 / 4 | 160 | [baseline-OBJ01-greedy_ai-0-game-1-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ01-greedy_ai-0-game-1-LOSS_NIGHTFALL.json) |
| baseline-OBJ01-greedy_ai-0 | 1 / 1 | PRIMARY_WIN | 3 / 3 | 75 | [baseline-OBJ01-greedy_ai-0-game-2-PRIMARY_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ01-greedy_ai-0-game-2-PRIMARY_WIN.json) |
| baseline-OBJ01-greedy_ai-0 | 3 / 3 | ALTERNATIVE_WIN | 5 / 3 | 120 | [baseline-OBJ01-greedy_ai-0-game-4-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ01-greedy_ai-0-game-4-ALTERNATIVE_WIN.json) |
| baseline-OBJ01-random_ai-0 | 0 / 0 | LOSS_NIGHTFALL | 4 / 4 | 38 | [baseline-OBJ01-random_ai-0-game-1-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ01-random_ai-0-game-1-LOSS_NIGHTFALL.json) |
| baseline-OBJ01-random_ai-0 | 1 / 1 | PRIMARY_WIN | 4 / 4 | 66 | [baseline-OBJ01-random_ai-0-game-2-PRIMARY_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ01-random_ai-0-game-2-PRIMARY_WIN.json) |
| baseline-OBJ01-random_ai-0 | 4 / 4 | ALTERNATIVE_WIN | 2 / 2 | 26 | [baseline-OBJ01-random_ai-0-game-5-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ01-random_ai-0-game-5-ALTERNATIVE_WIN.json) |
| baseline-OBJ01-scoring_ai-0 | 0 / 0 | LOSS_NIGHTFALL | 4 / 4 | 159 | [baseline-OBJ01-scoring_ai-0-game-1-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ01-scoring_ai-0-game-1-LOSS_NIGHTFALL.json) |
| baseline-OBJ01-scoring_ai-0 | 1 / 1 | PRIMARY_WIN | 4 / 4 | 83 | [baseline-OBJ01-scoring_ai-0-game-2-PRIMARY_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ01-scoring_ai-0-game-2-PRIMARY_WIN.json) |
| baseline-OBJ01-scoring_ai-0 | 3 / 3 | ALTERNATIVE_WIN | 5 / 4 | 120 | [baseline-OBJ01-scoring_ai-0-game-4-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ01-scoring_ai-0-game-4-ALTERNATIVE_WIN.json) |
| baseline-OBJ02-greedy_ai-0 | 0 / 0 | ALTERNATIVE_WIN | 6 / 6 | 150 | [baseline-OBJ02-greedy_ai-0-game-1-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ02-greedy_ai-0-game-1-ALTERNATIVE_WIN.json) |
| baseline-OBJ02-greedy_ai-0 | 3 / 3 | LOSS_NIGHTFALL | 8 / 6 | 224 | [baseline-OBJ02-greedy_ai-0-game-4-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ02-greedy_ai-0-game-4-LOSS_NIGHTFALL.json) |
| baseline-OBJ02-random_ai-0 | 0 / 0 | LOSS_NIGHTFALL | 6 / 6 | 132 | [baseline-OBJ02-random_ai-0-game-1-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ02-random_ai-0-game-1-LOSS_NIGHTFALL.json) |
| baseline-OBJ02-random_ai-0 | 11 / 11 | ALTERNATIVE_WIN | 6 / 6 | 138 | [baseline-OBJ02-random_ai-0-game-12-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ02-random_ai-0-game-12-ALTERNATIVE_WIN.json) |
| baseline-OBJ02-scoring_ai-0 | 0 / 0 | ALTERNATIVE_WIN | 5 / 5 | 110 | [baseline-OBJ02-scoring_ai-0-game-1-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ02-scoring_ai-0-game-1-ALTERNATIVE_WIN.json) |
| baseline-OBJ02-scoring_ai-0 | 7 / 7 | LOSS_NIGHTFALL | 6 / 6 | 169 | [baseline-OBJ02-scoring_ai-0-game-8-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ02-scoring_ai-0-game-8-LOSS_NIGHTFALL.json) |
| baseline-OBJ03-greedy_ai-0 | 0 / 0 | ALTERNATIVE_WIN | 0 / 0 | 9 | [baseline-OBJ03-greedy_ai-0-game-1-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ03-greedy_ai-0-game-1-ALTERNATIVE_WIN.json) |
| baseline-OBJ03-random_ai-0 | 0 / 0 | ALTERNATIVE_WIN | 0 / 0 | 9 | [baseline-OBJ03-random_ai-0-game-1-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ03-random_ai-0-game-1-ALTERNATIVE_WIN.json) |
| baseline-OBJ03-scoring_ai-0 | 0 / 0 | ALTERNATIVE_WIN | 0 / 0 | 9 | [baseline-OBJ03-scoring_ai-0-game-1-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ03-scoring_ai-0-game-1-ALTERNATIVE_WIN.json) |
| baseline-OBJ04-greedy_ai-0 | 0 / 0 | LOSS_NIGHTFALL | 5 / 5 | 153 | [baseline-OBJ04-greedy_ai-0-game-1-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ04-greedy_ai-0-game-1-LOSS_NIGHTFALL.json) |
| baseline-OBJ04-random_ai-0 | 0 / 0 | LOSS_NIGHTFALL | 5 / 5 | 124 | [baseline-OBJ04-random_ai-0-game-1-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ04-random_ai-0-game-1-LOSS_NIGHTFALL.json) |
| baseline-OBJ04-scoring_ai-0 | 0 / 0 | LOSS_NIGHTFALL | 5 / 5 | 187 | [baseline-OBJ04-scoring_ai-0-game-1-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ04-scoring_ai-0-game-1-LOSS_NIGHTFALL.json) |
| baseline-OBJ05-greedy_ai-0 | 0 / 0 | ALTERNATIVE_WIN | 5 / 5 | 174 | [baseline-OBJ05-greedy_ai-0-game-1-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ05-greedy_ai-0-game-1-ALTERNATIVE_WIN.json) |
| baseline-OBJ05-greedy_ai-0 | 16 / 16 | LOSS_NIGHTFALL | 9 / 8 | 335 | [baseline-OBJ05-greedy_ai-0-game-17-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ05-greedy_ai-0-game-17-LOSS_NIGHTFALL.json) |
| baseline-OBJ05-random_ai-0 | 0 / 0 | LOSS_NIGHTFALL | 9 / 8 | 200 | [baseline-OBJ05-random_ai-0-game-1-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ05-random_ai-0-game-1-LOSS_NIGHTFALL.json) |
| baseline-OBJ05-random_ai-0 | 2 / 2 | ALTERNATIVE_WIN | 8 / 7 | 178 | [baseline-OBJ05-random_ai-0-game-3-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ05-random_ai-0-game-3-ALTERNATIVE_WIN.json) |
| baseline-OBJ05-scoring_ai-0 | 0 / 0 | ALTERNATIVE_WIN | 5 / 5 | 170 | [baseline-OBJ05-scoring_ai-0-game-1-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ05-scoring_ai-0-game-1-ALTERNATIVE_WIN.json) |
| baseline-OBJ05-scoring_ai-0 | 10 / 10 | LOSS_NIGHTFALL | 8 / 8 | 383 | [baseline-OBJ05-scoring_ai-0-game-11-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ05-scoring_ai-0-game-11-LOSS_NIGHTFALL.json) |
| baseline-OBJ06-greedy_ai-0 | 0 / 0 | ALTERNATIVE_WIN | 5 / 5 | 285 | [baseline-OBJ06-greedy_ai-0-game-1-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ06-greedy_ai-0-game-1-ALTERNATIVE_WIN.json) |
| baseline-OBJ06-greedy_ai-0 | 2 / 2 | PRIMARY_WIN | 2 / 2 | 71 | [baseline-OBJ06-greedy_ai-0-game-3-PRIMARY_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ06-greedy_ai-0-game-3-PRIMARY_WIN.json) |
| baseline-OBJ06-random_ai-0 | 0 / 0 | ALTERNATIVE_WIN | 5 / 5 | 199 | [baseline-OBJ06-random_ai-0-game-1-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ06-random_ai-0-game-1-ALTERNATIVE_WIN.json) |
| baseline-OBJ06-random_ai-0 | 1 / 1 | PRIMARY_WIN | 3 / 3 | 65 | [baseline-OBJ06-random_ai-0-game-2-PRIMARY_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ06-random_ai-0-game-2-PRIMARY_WIN.json) |
| baseline-OBJ06-random_ai-0 | 2 / 2 | LOSS_NIGHTFALL | 6 / 6 | 149 | [baseline-OBJ06-random_ai-0-game-3-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ06-random_ai-0-game-3-LOSS_NIGHTFALL.json) |
| baseline-OBJ06-scoring_ai-0 | 0 / 0 | PRIMARY_WIN | 1 / 1 | 48 | [baseline-OBJ06-scoring_ai-0-game-1-PRIMARY_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ06-scoring_ai-0-game-1-PRIMARY_WIN.json) |
| baseline-OBJ06-scoring_ai-0 | 4 / 4 | ALTERNATIVE_WIN | 3 / 3 | 210 | [baseline-OBJ06-scoring_ai-0-game-5-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ06-scoring_ai-0-game-5-ALTERNATIVE_WIN.json) |
| baseline-OBJ06-scoring_ai-0 | 10 / 10 | LOSS_NIGHTFALL | 6 / 6 | 333 | [baseline-OBJ06-scoring_ai-0-game-11-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ06-scoring_ai-0-game-11-LOSS_NIGHTFALL.json) |
| baseline-OBJ07-greedy_ai-0 | 0 / 0 | PRIMARY_WIN | 7 / 7 | 231 | [baseline-OBJ07-greedy_ai-0-game-1-PRIMARY_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ07-greedy_ai-0-game-1-PRIMARY_WIN.json) |
| baseline-OBJ07-greedy_ai-0 | 1 / 1 | ALTERNATIVE_WIN | 15 / 15 | 216 | [baseline-OBJ07-greedy_ai-0-game-2-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ07-greedy_ai-0-game-2-ALTERNATIVE_WIN.json) |
| baseline-OBJ07-random_ai-0 | 0 / 0 | PRIMARY_WIN | 10 / 9 | 241 | [baseline-OBJ07-random_ai-0-game-1-PRIMARY_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ07-random_ai-0-game-1-PRIMARY_WIN.json) |
| baseline-OBJ07-random_ai-0 | 1 / 1 | ALTERNATIVE_WIN | 17 / 17 | 223 | [baseline-OBJ07-random_ai-0-game-2-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ07-random_ai-0-game-2-ALTERNATIVE_WIN.json) |
| baseline-OBJ07-random_ai-0 | 19 / 19 | BUDGET_TURNS:None | 100 / 100 | 958 | [baseline-OBJ07-random_ai-0-game-20-BUDGET_TURNS.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ07-random_ai-0-game-20-BUDGET_TURNS.json) |
| baseline-OBJ07-scoring_ai-0 | 0 / 0 | PRIMARY_WIN | 7 / 7 | 290 | [baseline-OBJ07-scoring_ai-0-game-1-PRIMARY_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ07-scoring_ai-0-game-1-PRIMARY_WIN.json) |
| baseline-OBJ07-scoring_ai-0 | 1 / 1 | BUDGET_TURNS:None | 100 / 100 | 642 | [baseline-OBJ07-scoring_ai-0-game-2-BUDGET_TURNS.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ07-scoring_ai-0-game-2-BUDGET_TURNS.json) |
| baseline-OBJ08-greedy_ai-0 | 0 / 0 | PRIMARY_WIN | 2 / 2 | 133 | [baseline-OBJ08-greedy_ai-0-game-1-PRIMARY_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ08-greedy_ai-0-game-1-PRIMARY_WIN.json) |
| baseline-OBJ08-greedy_ai-0 | 1 / 1 | ALTERNATIVE_WIN | 5 / 5 | 228 | [baseline-OBJ08-greedy_ai-0-game-2-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ08-greedy_ai-0-game-2-ALTERNATIVE_WIN.json) |
| baseline-OBJ08-random_ai-0 | 0 / 0 | PRIMARY_WIN | 5 / 4 | 114 | [baseline-OBJ08-random_ai-0-game-1-PRIMARY_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ08-random_ai-0-game-1-PRIMARY_WIN.json) |
| baseline-OBJ08-random_ai-0 | 1 / 1 | ALTERNATIVE_WIN | 7 / 7 | 298 | [baseline-OBJ08-random_ai-0-game-2-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ08-random_ai-0-game-2-ALTERNATIVE_WIN.json) |
| baseline-OBJ08-random_ai-0 | 11 / 11 | LOSS_NIGHTFALL | 9 / 9 | 274 | [baseline-OBJ08-random_ai-0-game-12-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ08-random_ai-0-game-12-LOSS_NIGHTFALL.json) |
| baseline-OBJ08-scoring_ai-0 | 0 / 0 | PRIMARY_WIN | 4 / 4 | 129 | [baseline-OBJ08-scoring_ai-0-game-1-PRIMARY_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ08-scoring_ai-0-game-1-PRIMARY_WIN.json) |
| baseline-OBJ08-scoring_ai-0 | 7 / 7 | ALTERNATIVE_WIN | 4 / 4 | 167 | [baseline-OBJ08-scoring_ai-0-game-8-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/baseline-OBJ08-scoring_ai-0-game-8-ALTERNATIVE_WIN.json) |
| discovery-baseline-OBJ03-greedy_ai-1000 | 1000 / 0 | ALTERNATIVE_WIN | 0 / 0 | 10 | [discovery-baseline-OBJ03-greedy_ai-1000-game-1-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/discovery-baseline-OBJ03-greedy_ai-1000-game-1-ALTERNATIVE_WIN.json) |
| discovery-baseline-OBJ03-scoring_ai-1000 | 1000 / 0 | ALTERNATIVE_WIN | 0 / 0 | 10 | [discovery-baseline-OBJ03-scoring_ai-1000-game-1-ALTERNATIVE_WIN.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/discovery-baseline-OBJ03-scoring_ai-1000-game-1-ALTERNATIVE_WIN.json) |
| discovery-baseline-OBJ04-greedy_ai-1000 | 1000 / 0 | LOSS_NIGHTFALL | 5 / 5 | 157 | [discovery-baseline-OBJ04-greedy_ai-1000-game-1-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/discovery-baseline-OBJ04-greedy_ai-1000-game-1-LOSS_NIGHTFALL.json) |
| discovery-baseline-OBJ04-scoring_ai-1000 | 1000 / 0 | LOSS_NIGHTFALL | 5 / 5 | 160 | [discovery-baseline-OBJ04-scoring_ai-1000-game-1-LOSS_NIGHTFALL.json](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/studies/2026-10-09-game-improvement/discovery-baseline-OBJ04-scoring_ai-1000-game-1-LOSS_NIGHTFALL.json) |
