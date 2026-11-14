# Tuck’d-In Terrors: simulation-led revision 1.1.0

**Date:** October 18, 2026. **Status:** implemented locally and evaluated; provisional game model. **Decision owner:** Ryan.

## Resume here

Choir no longer wins during setup. Standard Loop now has a legal recurrence recipe using its guaranteed starting cards and normal turn resources. A new tactical player reaches previously unobserved Storm and First Memory primary victories, but loses more Threadbare games overall than scoring. The original scoring player remains the default.

This is simulation-led iteration under Ryan’s instruction to proceed while human playtesting is unavailable. Human experience is an unknown, not a blocker on these local prototype changes and not a claimed result.

- **52 experiments / 2,622 new attempted games:** 622 smoke, 1,200 discovery, 800 fresh-seed confirmation.
- **Two diagnostics:** Infinity/random seed 19 and Infinity/scoring seed 1 reached 100 turns. The affected cells stopped at the first diagnostic; scoring ran 2 of its planned 20 games. All 2,000 discovery/confirmation games were valid.
- Original policies on the six unchanged scenarios retained outcomes, turn counts, action/dead-turn counts and final Spirit/Memory values in **342 matched seeds** from the October 9 study. New progress fields necessarily change state hashes, so this is a behavior check, not cross-version checksum equality.
- Targeted gameplay/persistence/replay checks passed (22 cases in `targeted-tests-final.txt`); a subsequent statistics edge-case selection passed (4 cases, including overlap). No full suite was run.
- Earlier exports and databases were preserved. Rules/package are now **1.1.0**. Prior experiments still require their archived engine for replay; no stored hashes were changed.

## What changed and why

### Choir: four generator slots

The alternative goal moved from three to four. Ghost Doll plus First Memory’s two slots can no longer satisfy the goal during setup. First Memory’s special counting rule, seven-Spirit primary goal, card quantities and Nightfall remain unchanged.

On confirmation seeds 40000–40099, the old goal won during setup in **93/100 games under each tested policy**. The revised goal had **0/100 setup wins under each policy**. Both revised players won 99/100 overall. Mean winning turns were 1.16 for scoring and 1.04 for tactical.

**Disposition:** keep this prototype correction. It fixes the specific setup defect, but Choir remains a very short scenario dominated by the alternative route. Confirmation scoring produced 2 primary / 97 alternative wins; tactical produced 0 primary / 99 alternative. It has not become a deeply strategic moderate scenario. A future change should address that route dominance, rather than claim this threshold alone completes balance.

### Loop: three lifetime returns of the same physical Toy

The old primary goal was five reentries of one Toy in one turn. The revised primary goal is **three reentries of the same physical Toy across the game**. This changes both the threshold and its time window; it is a structural rule revision, not a one-variable cost experiment.

Initial entrance does not count. A real departure followed by a return counts, including departure and return on different turns. The counter follows physical identity through hand, discard and exile; duplicate designs do not combine. Prevented departures do not count. The third and later returns create Memory. The once-per-turn restriction on Recurring Cuddles remains intact. Nightfall remains five; the six-different-Toys return-to-hand alternative remains unchanged.

**Legal starting-card recipe:** play the guaranteed Dirge Bear free on turn one. Activate the starting Recurring Cuddles ritual, sacrificing that Bear and choosing the same Bear to reanimate. On turns two and three, pay two mana to replay Cuddles and repeat the once-per-turn sacrifice/reanimation. The third return wins. The automated witness begins from natural setup and uses public legal actions; no counters, zones or resources are manufactured to make the recipe work.

Discovery and confirmation isolate the rule effect under each policy by running previous and revised objectives on the same runtime and seed blocks:

| Sample | Player | Previous five-in-one-turn goal | Revised three-over-game goal | Revised mean winning turns |
|---|---|---:|---:|---:|
| discovery | scoring_ai | 0/100 | 42/100 | 4.19 |
| discovery | tactical_ai | 0/100 | 100/100 | 3.02 |
| confirmation | scoring_ai | 0/100 | 48/100 | 4.15 |
| confirmation | tactical_ai | 0/100 | 100/100 | 3.01 |

Confirmation scoring’s improvement was +48 percentage points with an approximate paired 95% interval of +38.2 to +57.8 points. Tactical improved all 100 observed pairs; its revised win-rate Wilson interval is 96.3–100%, and no degenerate exact-width paired interval is asserted.

**Disposition:** keep this as the solvable standard prototype. Its reliable starting recipe makes it a recurrence lesson rather than proof of strategic depth. All 100 confirmation tactical games won in approximately three turns. The random player lost all 20 smoke games and greedy won 4/20, suggesting the recipe requires appropriate sequencing under these policies. Those small samples do not measure how humans will discover or enjoy it. The old five-in-one-turn component is retained for controls; there is no new browser challenge-mode switch. The alternative route still lacks a natural witness in this study.

### Tactical player: a specialized heuristic

`tactical_ai` is available in the player selector and CLI (`--ai tactical_ai`). It uses the current hand, public board/counters, legal actions and candidates a rule explicitly offers. It does not inspect hidden deck order or future environment RNG. Tests perturb hidden deck order and environment RNG while holding current information fixed, and check identical choices. Code review confirms the new tactical methods do not query hidden deck contents; authorized search/setup candidate lists remain available when a rule offers them.

It prioritizes cheap non-Toy enablers before Fluffstorm; scores repeated Toy/First Memory recovery; declines empty optional Memory Loop sacrifices; declines First Memory leave prevention in Threadbare; and penalizes sacrifices that undermine Infinity’s board before they reach the sacrifice goal. It emits decision alternatives and scores, accessible in the replay’s **Tactical action scores** filter.

It is a heuristic, not a planning search, independent rules implementation, or expert opponent. Goal pursuit can reduce overall success:

| Unchanged scenario, discovery seeds 2000–2099 | Scoring: primary / alternative / loss | Tactical: primary / alternative / loss | Interpretation |
|---|---:|---:|---|
| Whisper Before Wake | 0 / 60 / 40 | 5 / 61 / 34 | Primary Storm wins now occur; total wins 60→66/100, still exploratory |
| Threadbare Moon | 0 / 87 / 13 | 3 / 66 / 31 | First Memory primary is demonstrated, but total wins fall 87→69/100 |

Natural primary witnesses are Whisper seed **2060**, turn 6, outcome event **337** (`storm_event=true`); and Threadbare seed **2034**, turn 6, outcome event **226** (`fm_reanimated=3`). These begin from normal seeded setup. Separate tactical fixtures establish the expected sequencing/reanimation behavior in controlled legal states; the Storm fixture has extra test resources and is not used as evidence of natural starting difficulty.

In the 20-game smoke matrix, First Night tactical won 9/20 versus scoring 13/20. Infinity tactical won 20/20 with no diagnostics, versus the original scoring/random budget witnesses. This is preliminary evidence, not proof Infinity stalls are solved. No concession, no-progress game rule or new diagnostic outcome was added. Scoring remains the default because tactical is not universally stronger. Policy differences were not given a separate held-out confirmation block in this round.

### Statistics: withhold false exact-width intervals

The old normal approximation could return [0, 0] when all paired outcomes agreed. A constant difference can also produce [1, 1] or [-1, -1] when every sampled pair improves or declines. These samples have zero empirical variance, which does not establish zero true uncertainty. The workbench now withholds that interval and displays an explanation. Approximate intervals still require 30 valid pairs and varying observed differences; sparse discordance remains a limitation. Original win-rate Wilson intervals are unchanged.

## Study design and provenance

- Plan: `study-plan.json`, frozen before the first new simulation. Smoke used seeds 0–19 across eight objectives and four players. These development seeds overlap the earlier study and are not independent confirmation.
- Discovery: seeds 2000–2099, 100 games per cell. OBJ02/05 compared scoring with tactical under unchanged scenario rules. OBJ03/04 crossed previous/revised rules with scoring/tactical, separating rule changes from player changes.
- Confirmation: seeds 40000–40099, 100 per cell, OBJ03/04 × previous/revised rules × scoring/tactical. The rules/policy engine was frozen before discovery and not tuned after seeing either block. Passing discovery gates triggered the predeclared confirmation block. The statistics presentation was repaired afterward without changing game outcomes; derived comparison JSON files were regenerated from the same saved game rows.
- Controls load previous objective JSON through the same new runtime. Every experiment embeds the actual catalog. Their empty numerical `changes` list means the supplied catalog snapshot is authoritative; structural catalog selection is recorded in names/notes and `study_configuration`.
- No card costs, quantities, alternative Loop threshold, or Nightfall deadlines were tuned in this round. No automatic 1,000-game campaign was launched. The earlier reserved 100000–100999 block remains unused.
- Diagnostic cells stop immediately. No diagnostic exclusion is treated as a balance success. Witness replay verifies the stored state checksum using the same engine, not a separate rules oracle.

Engine SHA-256: `30dab962866d73221a031e879cd61b18f321bd5c82b9ff3e16074b1fd126db8c`.

Revised content SHA-256: `be094b30c5ff01cf26870cbf900cea2618443a1f8f6cc40cd9dadd5ecf966d6c`.


## Exact experiment results

P/A/L means primary wins / alternative wins / Nightfall losses. Win intervals are Wilson intervals over valid outcomes. Means exclude diagnostics. The Infinity diagnostic rows are retained for inspection, not accepted as win-rate evidence.

| Stage / objective / player / rules | Valid / attempted | P / A / L | Diagnostics | Wins / valid (95% interval) | Mean winning turns | Export |
|---|---:|---:|---:|---|---:|---|
| smoke-OBJ01-greedy_ai-revised | 20 / 20 | 14 / 2 / 4 | 0 | 16/20 (58.4–91.9%) | 3.12 | [254f1a45](../results/studies/2026-10-18-simulation-revision/smoke-OBJ01-greedy_ai-revised.json) |
| smoke-OBJ01-random_ai-revised | 20 / 20 | 10 / 1 / 9 | 0 | 11/20 (34.2–74.2%) | 3.18 | [8c004370](../results/studies/2026-10-18-simulation-revision/smoke-OBJ01-random_ai-revised.json) |
| smoke-OBJ01-scoring_ai-revised | 20 / 20 | 11 / 2 / 7 | 0 | 13/20 (43.3–81.9%) | 3.46 | [1327bcfe](../results/studies/2026-10-18-simulation-revision/smoke-OBJ01-scoring_ai-revised.json) |
| smoke-OBJ01-tactical_ai-revised | 20 / 20 | 7 / 2 / 11 | 0 | 9/20 (25.8–65.8%) | 3.22 | [5245702c](../results/studies/2026-10-18-simulation-revision/smoke-OBJ01-tactical_ai-revised.json) |
| smoke-OBJ02-greedy_ai-revised | 20 / 20 | 0 / 15 / 5 | 0 | 15/20 (53.1–88.8%) | 5.27 | [a77247a5](../results/studies/2026-10-18-simulation-revision/smoke-OBJ02-greedy_ai-revised.json) |
| smoke-OBJ02-random_ai-revised | 20 / 20 | 0 / 3 / 17 | 0 | 3/20 (5.2–36.0%) | 6.00 | [a7b824bb](../results/studies/2026-10-18-simulation-revision/smoke-OBJ02-random_ai-revised.json) |
| smoke-OBJ02-scoring_ai-revised | 20 / 20 | 0 / 16 / 4 | 0 | 16/20 (58.4–91.9%) | 5.44 | [b1705026](../results/studies/2026-10-18-simulation-revision/smoke-OBJ02-scoring_ai-revised.json) |
| smoke-OBJ02-tactical_ai-revised | 20 / 20 | 1 / 12 / 7 | 0 | 13/20 (43.3–81.9%) | 5.08 | [3f685f84](../results/studies/2026-10-18-simulation-revision/smoke-OBJ02-tactical_ai-revised.json) |
| smoke-OBJ03-greedy_ai-revised | 20 / 20 | 0 / 20 / 0 | 0 | 20/20 (83.9–100.0%) | 1.15 | [bdbc4fc1](../results/studies/2026-10-18-simulation-revision/smoke-OBJ03-greedy_ai-revised.json) |
| smoke-OBJ03-random_ai-revised | 20 / 20 | 1 / 18 / 1 | 0 | 19/20 (76.4–99.1%) | 1.68 | [d5d4e703](../results/studies/2026-10-18-simulation-revision/smoke-OBJ03-random_ai-revised.json) |
| smoke-OBJ03-scoring_ai-revised | 20 / 20 | 0 / 20 / 0 | 0 | 20/20 (83.9–100.0%) | 1.25 | [94361dfb](../results/studies/2026-10-18-simulation-revision/smoke-OBJ03-scoring_ai-revised.json) |
| smoke-OBJ03-tactical_ai-revised | 20 / 20 | 0 / 20 / 0 | 0 | 20/20 (83.9–100.0%) | 1.10 | [6523d2d3](../results/studies/2026-10-18-simulation-revision/smoke-OBJ03-tactical_ai-revised.json) |
| smoke-OBJ04-greedy_ai-revised | 20 / 20 | 4 / 0 / 16 | 0 | 4/20 (8.1–41.6%) | 5.00 | [8792d1fa](../results/studies/2026-10-18-simulation-revision/smoke-OBJ04-greedy_ai-revised.json) |
| smoke-OBJ04-random_ai-revised | 20 / 20 | 0 / 0 / 20 | 0 | 0/20 (0.0–16.1%) | — | [52ee388f](../results/studies/2026-10-18-simulation-revision/smoke-OBJ04-random_ai-revised.json) |
| smoke-OBJ04-scoring_ai-revised | 20 / 20 | 14 / 0 / 6 | 0 | 14/20 (48.1–85.5%) | 4.29 | [834af72b](../results/studies/2026-10-18-simulation-revision/smoke-OBJ04-scoring_ai-revised.json) |
| smoke-OBJ04-tactical_ai-revised | 20 / 20 | 20 / 0 / 0 | 0 | 20/20 (83.9–100.0%) | 3.00 | [cd89a11f](../results/studies/2026-10-18-simulation-revision/smoke-OBJ04-tactical_ai-revised.json) |
| smoke-OBJ05-greedy_ai-revised | 20 / 20 | 0 / 19 / 1 | 0 | 19/20 (76.4–99.1%) | 3.74 | [4325a23d](../results/studies/2026-10-18-simulation-revision/smoke-OBJ05-greedy_ai-revised.json) |
| smoke-OBJ05-random_ai-revised | 20 / 20 | 0 / 8 / 12 | 0 | 8/20 (21.9–61.3%) | 6.00 | [ec3cd542](../results/studies/2026-10-18-simulation-revision/smoke-OBJ05-random_ai-revised.json) |
| smoke-OBJ05-scoring_ai-revised | 20 / 20 | 0 / 18 / 2 | 0 | 18/20 (69.9–97.2%) | 3.00 | [494dac09](../results/studies/2026-10-18-simulation-revision/smoke-OBJ05-scoring_ai-revised.json) |
| smoke-OBJ05-tactical_ai-revised | 20 / 20 | 1 / 16 / 3 | 0 | 17/20 (64.0–94.8%) | 3.12 | [6326befe](../results/studies/2026-10-18-simulation-revision/smoke-OBJ05-tactical_ai-revised.json) |
| smoke-OBJ06-greedy_ai-revised | 20 / 20 | 7 / 13 / 0 | 0 | 20/20 (83.9–100.0%) | 3.25 | [b9ec39a5](../results/studies/2026-10-18-simulation-revision/smoke-OBJ06-greedy_ai-revised.json) |
| smoke-OBJ06-random_ai-revised | 20 / 20 | 5 / 6 / 9 | 0 | 11/20 (34.2–74.2%) | 4.45 | [ea58720a](../results/studies/2026-10-18-simulation-revision/smoke-OBJ06-random_ai-revised.json) |
| smoke-OBJ06-scoring_ai-revised | 20 / 20 | 10 / 9 / 1 | 0 | 19/20 (76.4–99.1%) | 2.11 | [e4588262](../results/studies/2026-10-18-simulation-revision/smoke-OBJ06-scoring_ai-revised.json) |
| smoke-OBJ06-tactical_ai-revised | 20 / 20 | 5 / 15 / 0 | 0 | 20/20 (83.9–100.0%) | 3.40 | [bbf97743](../results/studies/2026-10-18-simulation-revision/smoke-OBJ06-tactical_ai-revised.json) |
| smoke-OBJ07-greedy_ai-revised | 20 / 20 | 5 / 15 / 0 | 0 | 20/20 (83.9–100.0%) | 8.60 | [595d52eb](../results/studies/2026-10-18-simulation-revision/smoke-OBJ07-greedy_ai-revised.json) |
| smoke-OBJ07-random_ai-revised | 19 / 20 | 3 / 16 / 0 | 1 | 19/19 (83.2–100.0%) | 9.63 | [fdca37e4](../results/studies/2026-10-18-simulation-revision/smoke-OBJ07-random_ai-revised.json) |
| smoke-OBJ07-scoring_ai-revised | 1 / 2 | 1 / 0 / 0 | 1 | 1/1 (20.7–100.0%) | 7.00 | [1a3852e1](../results/studies/2026-10-18-simulation-revision/smoke-OBJ07-scoring_ai-revised.json) |
| smoke-OBJ07-tactical_ai-revised | 20 / 20 | 3 / 17 / 0 | 0 | 20/20 (83.9–100.0%) | 9.80 | [fbf7abf5](../results/studies/2026-10-18-simulation-revision/smoke-OBJ07-tactical_ai-revised.json) |
| smoke-OBJ08-greedy_ai-revised | 20 / 20 | 12 / 8 / 0 | 0 | 20/20 (83.9–100.0%) | 3.95 | [d8abe6a6](../results/studies/2026-10-18-simulation-revision/smoke-OBJ08-greedy_ai-revised.json) |
| smoke-OBJ08-random_ai-revised | 20 / 20 | 13 / 6 / 1 | 0 | 19/20 (76.4–99.1%) | 5.00 | [86846507](../results/studies/2026-10-18-simulation-revision/smoke-OBJ08-random_ai-revised.json) |
| smoke-OBJ08-scoring_ai-revised | 20 / 20 | 19 / 1 / 0 | 0 | 20/20 (83.9–100.0%) | 3.05 | [df51bba4](../results/studies/2026-10-18-simulation-revision/smoke-OBJ08-scoring_ai-revised.json) |
| smoke-OBJ08-tactical_ai-revised | 20 / 20 | 19 / 1 / 0 | 0 | 20/20 (83.9–100.0%) | 3.10 | [f7e0112d](../results/studies/2026-10-18-simulation-revision/smoke-OBJ08-tactical_ai-revised.json) |
| discovery-OBJ02-scoring_ai-revised | 100 / 100 | 0 / 60 / 40 | 0 | 60/100 (50.2–69.1%) | 4.95 | [d3afb68b](../results/studies/2026-10-18-simulation-revision/discovery-OBJ02-scoring_ai-revised.json) |
| discovery-OBJ02-tactical_ai-revised | 100 / 100 | 5 / 61 / 34 | 0 | 66/100 (56.3–74.5%) | 5.21 | [bdf5ec63](../results/studies/2026-10-18-simulation-revision/discovery-OBJ02-tactical_ai-revised.json) |
| discovery-OBJ03-scoring_ai-legacy | 100 / 100 | 0 / 100 / 0 | 0 | 100/100 (96.3–100.0%) | 0.08 | [69ee33c6](../results/studies/2026-10-18-simulation-revision/discovery-OBJ03-scoring_ai-legacy.json) |
| discovery-OBJ03-scoring_ai-revised | 100 / 100 | 1 / 98 / 1 | 0 | 99/100 (94.6–99.8%) | 1.13 | [9b5fe4c4](../results/studies/2026-10-18-simulation-revision/discovery-OBJ03-scoring_ai-revised.json) |
| discovery-OBJ03-tactical_ai-legacy | 100 / 100 | 0 / 100 / 0 | 0 | 100/100 (96.3–100.0%) | 0.08 | [3e4db167](../results/studies/2026-10-18-simulation-revision/discovery-OBJ03-tactical_ai-legacy.json) |
| discovery-OBJ03-tactical_ai-revised | 100 / 100 | 1 / 99 / 0 | 0 | 100/100 (96.3–100.0%) | 1.11 | [df3963b7](../results/studies/2026-10-18-simulation-revision/discovery-OBJ03-tactical_ai-revised.json) |
| discovery-OBJ04-scoring_ai-legacy | 100 / 100 | 0 / 0 / 100 | 0 | 0/100 (0.0–3.7%) | — | [a1fa53cc](../results/studies/2026-10-18-simulation-revision/discovery-OBJ04-scoring_ai-legacy.json) |
| discovery-OBJ04-scoring_ai-revised | 100 / 100 | 42 / 0 / 58 | 0 | 42/100 (32.8–51.8%) | 4.19 | [5f1d1230](../results/studies/2026-10-18-simulation-revision/discovery-OBJ04-scoring_ai-revised.json) |
| discovery-OBJ04-tactical_ai-legacy | 100 / 100 | 0 / 0 / 100 | 0 | 0/100 (0.0–3.7%) | — | [1106530d](../results/studies/2026-10-18-simulation-revision/discovery-OBJ04-tactical_ai-legacy.json) |
| discovery-OBJ04-tactical_ai-revised | 100 / 100 | 100 / 0 / 0 | 0 | 100/100 (96.3–100.0%) | 3.02 | [555b43a5](../results/studies/2026-10-18-simulation-revision/discovery-OBJ04-tactical_ai-revised.json) |
| discovery-OBJ05-scoring_ai-revised | 100 / 100 | 0 / 87 / 13 | 0 | 87/100 (79.0–92.2%) | 3.92 | [2a45aaf7](../results/studies/2026-10-18-simulation-revision/discovery-OBJ05-scoring_ai-revised.json) |
| discovery-OBJ05-tactical_ai-revised | 100 / 100 | 3 / 66 / 31 | 0 | 69/100 (59.4–77.2%) | 4.33 | [25ccae44](../results/studies/2026-10-18-simulation-revision/discovery-OBJ05-tactical_ai-revised.json) |
| confirmation-OBJ03-scoring_ai-legacy | 100 / 100 | 0 / 100 / 0 | 0 | 100/100 (96.3–100.0%) | 0.07 | [61390e5b](../results/studies/2026-10-18-simulation-revision/confirmation-OBJ03-scoring_ai-legacy.json) |
| confirmation-OBJ03-scoring_ai-revised | 100 / 100 | 2 / 97 / 1 | 0 | 99/100 (94.6–99.8%) | 1.16 | [98f3e077](../results/studies/2026-10-18-simulation-revision/confirmation-OBJ03-scoring_ai-revised.json) |
| confirmation-OBJ03-tactical_ai-legacy | 100 / 100 | 0 / 100 / 0 | 0 | 100/100 (96.3–100.0%) | 0.07 | [f09d44d4](../results/studies/2026-10-18-simulation-revision/confirmation-OBJ03-tactical_ai-legacy.json) |
| confirmation-OBJ03-tactical_ai-revised | 100 / 100 | 0 / 99 / 1 | 0 | 99/100 (94.6–99.8%) | 1.04 | [994939f3](../results/studies/2026-10-18-simulation-revision/confirmation-OBJ03-tactical_ai-revised.json) |
| confirmation-OBJ04-scoring_ai-legacy | 100 / 100 | 0 / 0 / 100 | 0 | 0/100 (0.0–3.7%) | — | [ce1afbcd](../results/studies/2026-10-18-simulation-revision/confirmation-OBJ04-scoring_ai-legacy.json) |
| confirmation-OBJ04-scoring_ai-revised | 100 / 100 | 48 / 0 / 52 | 0 | 48/100 (38.5–57.7%) | 4.15 | [d077c038](../results/studies/2026-10-18-simulation-revision/confirmation-OBJ04-scoring_ai-revised.json) |
| confirmation-OBJ04-tactical_ai-legacy | 100 / 100 | 0 / 0 / 100 | 0 | 0/100 (0.0–3.7%) | — | [27fe0ded](../results/studies/2026-10-18-simulation-revision/confirmation-OBJ04-tactical_ai-legacy.json) |
| confirmation-OBJ04-tactical_ai-revised | 100 / 100 | 100 / 0 / 0 | 0 | 100/100 (96.3–100.0%) | 3.01 | [93f28317](../results/studies/2026-10-18-simulation-revision/confirmation-OBJ04-tactical_ai-revised.json) |

## Verification, limits and next simulation work

- Focused tests cover natural starting-card Loop victory, just-below/reaching thresholds, separate physical copies, cross-turn identity, prevented departure, old per-turn control semantics, Storm/First Memory tactics, seeded trace equality, persistent replay and version rejection. Source catalog validates at 31 designs / 40 copies / eight objectives. JavaScript syntax and scoped tracked-file whitespace checks passed. Source files/docs added during the rebuild remain untracked and are included in snapshots.
- The added policy choice/trace filter and rules text use existing UI mechanisms. No fresh browser, assistive-technology, print, wheel-install or cross-platform acceptance is claimed. Full-suite execution remains an optional operator-run check at a later milestone.
- The study does not independently certify every card branch or all objective paths. It demonstrates natural revised Loop, Storm and First Memory wins while retaining the model’s existing interpretation limits. It does not establish fun, fatigue, human discoverability or optimal difficulty.
- **Next simulation priority:** give Choir’s primary Spirit goal room to matter without inventing a universal target win rate. Keep the repaired setup as the control.
- **Next policy priority:** improve Threadbare’s objective selection/optional protection decisions so pursuing First Memory does not unnecessarily forfeit alternative wins. Compare against both frozen players on new seeds; do not declare tactical an oracle.
- **Next Loop priority:** assess whether the guaranteed three-turn line is the desired teaching experience. If a deeper challenge is wanted, add meaningful alternative sequences/constraints as a separately versioned candidate. Do not silently call a solved starting line balanced.
- **Infinity remains open:** its old budget witnesses are preserved. Test recovery-aware decisions or a distinct no-progress diagnostic before changing tabletop stopping rules. Twenty tactical successes do not close that question.

## Files and recovery

The `results/` folder is Git-ignored. The evidence bundle must accompany any handoff explicitly. `before-revision.tar.gz` preserves the starting runtime and dirty-worktree state is recorded separately; `after-revision.tar.gz` preserves the evaluated source/data/assets/tests/docs. Neither archive includes credentials or unrelated project folders.

`workbench.sqlite3` is this study’s isolated notebook. `study.py` uses the public experiment service; completed cells return their existing exports instead of rerunning. `*-witnesses.json` maps each observed outcome category to an exported trace and checksum result. `*-pair-*.json` contains a matched changed-outcome pair when one existed. `original-policy-control-check.json` records the 342 unchanged-scenario behavior comparisons. `evidence-manifest.json` records export sizes/checksums and experiment IDs. Do not resume diagnostic cells merely to fill a table.

To inspect the saved study in the workbench, with no other process using this database:

```sh
python3 main.py serve --database results/studies/2026-10-18-simulation-revision/workbench.sqlite3
```

The prior October 9 report remains historical evidence; its recommendation status is superseded only for the local changes described here. Nothing was staged, committed, pushed, deployed or published.
