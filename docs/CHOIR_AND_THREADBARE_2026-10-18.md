# Choir and Threadbare: simulation round 1.2.0

**Date:** October 18, 2026. **Status:** confirmed changes implemented locally. **Decision owner:** Ryan.

## Resume here

Choir now gives its seven-Spirit primary time to matter: the four-generator alternative is available only at an end step in night round four or later. Threadbare’s current tactical player considers both recovery goals and preserves substantially more alternative wins. Its old First Memory-focused player remains available as `tactical_v1_ai`.

This round ran **26 experiments / 2,120 attempted games** across three preserved study folders. Six diagnostic outcomes exposed the same legal Memory-farming loop; the affected cells stopped at seed 5019. After the policy repair, all 1,400 games in the subsequent Choir studies were valid. Threadbare’s 600 discovery/confirmation games were also valid. No full suite or automatic 1,000-game campaign was launched.

Current rules/package: **1.2.0**. Scoring remains the default. Earlier study exports and source archives are retained. No staging, commit, push, deployment or publication occurred.

## Adopted Choir change: a later fallback

The primary goal remains **control seven Spirits**. It is checked at the normal action/begin/end boundaries and wins before an alternative condition when both are met. The alternative remains **four Spirit-generator slots**, with First Memory counting twice, but can be claimed only **at the end of your turn in night round four or later**. Extra turns use their current night round. Setup, Spirit-sacrifice restriction, generator eligibility, quantities and Nightfall seven are unchanged.

The rule is deliberately a later fallback. It gives Spirit building several turns before assembling four generator slots ends the game. It also adds a timing condition to remember; simulation does not measure whether that is enjoyable or intuitive.

### Independent confirmation: seeds 64000–64099

| Player | Previous immediate fallback: primary / alternative / loss | Timed fallback: primary / alternative / loss | Total wins | Mean winning turns, before → after |
|---|---:|---:|---:|---:|
| Scoring | 1 / 99 / 0 | **69 / 30 / 1** | 100 → **99/100** | 1.12 → **3.93** |
| Current tactical | 0 / 100 / 0 | **63 / 33 / 4** | 100 → **96/100** | 1.08 → **4.02** |

Under scoring, 68 previous alternative-win seeds became primary wins; 30 remained alternative wins and one became a loss. The one previous primary stayed primary. Under tactical, 63 previous alternative wins became primary, 33 stayed alternative and four became losses. This is a substantial route shift with a small observed reduction in overall success. It does not establish that the real difficulty is unchanged.

The predeclared acceptance gates required at least 25 primary wins and five alternative wins per 100, no more than 15 lost total wins against control, no setup wins and no diagnostics under **both** policies. These are practical study/design thresholds, not universal game-balance targets or a formal equivalence test. The timed candidate passed in discovery and confirmation. Discovery used 5000–5099 after the rejected numerical screen, so it is development evidence; confirmation was not reused for tuning.

The total-win paired approximate change was −1 percentage point for scoring (95% interval −2.96 to +0.96) and −4 points for tactical (−7.86 to −0.14). Only one and four discordant pairs contributed, respectively; those normal intervals are particularly approximate. Individual win-rate Wilson intervals are 94.6–99.8% for scoring’s 99/100 and 90.2–98.4% for tactical’s 96/100. Do not infer mathematical equivalence from the high observed win counts.

### Why raising the generator requirement was rejected

After resolving the diagnostic loop, the numerical discovery screen used the same 100 seeds and unchanged seven-Spirit goal:

| Generator slots | Scoring: primary / alternative / loss | Tactical: primary / alternative / loss | Disposition |
|---|---:|---:|---|
| 4, immediate control | 2 / 98 / 0 | 0 / 100 / 0 | Almost always bypasses the primary |
| 5, immediate | 17 / 80 / 3 | 8 / 85 / 7 | Too few primary wins for the declared gate |
| 6, immediate | 50 / 45 / 5 | 32 / 45 / 23 | Tactical lost 23 total wins; exceeded the 15-win guardrail |

Neither numerical candidate passed all gates, so neither was promoted or confirmed. The timing candidate was declared afterward as one structural follow-up, with the same route/total-win gates and a new confirmation block. Its success is not presented as if it had been the only design tried.

### The seed-5019 diagnostic and repair

The initial screen stopped every Choir cell at game 20: Stitched Keeper as First Memory plus Dirge Bear could repeatedly sacrifice, return to hand and replay Keeper. Dirge’s doubled First Memory mana paid for each replay, and Keeper generated more Memory. This is a legal resource loop. The heuristic kept preferring it until **BUDGET_ACTIONS**, rather than using the resources or ending the turn. Six cells reached the same diagnostic under different thresholds/players; this is one distinct failure pattern, not six independent engine defects.

Scoring and current tactical now stop preferring that Keeper ability after banking enough Memory for the remaining seven-Spirit gap plus one Flashback. All actions remain legal and the cards’ text/costs are unchanged. The cap is a goal-directed heuristic, not a game rule or proof that surplus Memory never helps. The frozen Tactical 1.1 player retains its earlier choices, including its potential to repeat this loop. Both repaired players have a natural seed-5019 regression witness. All six truncated original exports remain in the first study folder.

## Adopted Threadbare policy change: preserve useful recovery

Threadbare’s game rules, setup, deadlines and **three First Memory / four different Toys** thresholds are unchanged. The current tactical player now:

- Chooses a useful entrance/recovery engine as First Memory rather than always preferring Cow.
- Takes a visible immediate primary reanimation win or an immediate distinct-Toy alternative win.
- Values new reanimated designs and Plushcaller chains instead of applying a blanket First Memory preference to every target.
- Avoids treating a Flashback/exile-marked sacrifice as a Toy that will return to discard for immediate reanimation.
- Uses its one-time First Memory protection when there is no currently legal, visible recovery route. Unaffordable cards or unknown future draws are not assumed to supply recovery.

It reads current hand, board, counters and rule-offered candidates. Hidden deck order and future environment RNG remain outside its decision inputs. Targeted tests perturb hidden information and test identical choices. The policy is a heuristic, not a search or expert model.

### Discovery and independent confirmation

| Block | Player | Primary / alternative / loss | Total wins |
|---|---|---:|---:|
| Discovery 5000–5099 | Scoring | 0 / 89 / 11 | 89/100 |
| Discovery 5000–5099 | Tactical 1.1 | 4 / 67 / 29 | 71/100 |
| Discovery 5000–5099 | Current tactical | 0 / 91 / 9 | **91/100** |
| Confirmation 60000–60099 | Scoring | 0 / 85 / 15 | 85/100 |
| Confirmation 60000–60099 | Tactical 1.1 | 2 / 69 / 29 | 71/100 |
| Confirmation 60000–60099 | Current tactical | 0 / 85 / 15 | **85/100** |

The acceptance gates required at least ten more total wins than Tactical 1.1, no more than five fewer than scoring, no more than eight old alternative-win seeds becoming losses, and no diagnostics. The candidate passed both blocks without retuning between them.

On confirmation, **66 of the old player’s 69 alternative-win seeds remained alternative wins; three became losses**. The current player rescued **17 old losses** and converted the old player’s two primary wins into alternative victories. That gives +14 percentage points versus Tactical 1.1, with an approximate paired 95% interval of **+5.63 to +22.37 points**, and the same 85/100 total as scoring. The comparison with scoring has only six discordant pairs and remains imprecise; matching totals do not prove identical strategies or equivalent true success rates.

**Tradeoff:** the new player had **no natural primary victories in either 100-game block**. It restores alternative wins, but it does not establish balanced pursuit of the two routes. Controlled legal-action fixtures still demonstrate the primary and test immediate primary recognition. Those fixtures do not substitute for natural seeded witnesses. Tactical 1.1 remains selectable for studying First Memory-focused lines. A later round should test explicitly choosing a route when a recurring engine is visible, rather than applying another blanket preference.

### Preserving controls across the Choir repair

The original tactical choice/score method bodies were preserved exactly under the baseline name, verified by AST comparison and 20 original 1.1 Threadbare state hashes. Threadbare confirmation preceded the Choir-only Memory guard/timing handler. All **300 Threadbare confirmation state hashes** were reproduced under the final engine with their original catalog snapshots; stored manifests were not modified. Final Threadbare definitions/cards are unchanged, so that later Choir repair does not invalidate the policy confirmation. Runtime hashes still differ, and archived source is required for replay through the normal version gate.

## Verification and limits

The final focused selection passed **31 tests**: immediate alternative and primary targets, visible/affordable protection decisions, exile-marked sacrifice evaluation, hidden-order/RNG boundaries, Choir timing and win priority, seed-5019 termination, previous Loop semantics/recipe, persistence/replay and old-engine rejection. Earlier eight-case and repair/timing selections are retained as development logs; they overlap and are not added as unique test counts. No full suite was run.

Catalog: 31 designs / 40 copies / eight objectives. The promoted catalog hash exactly equals the confirmed timing candidate’s manifest. Original policies/scenarios remain available; the scoring/current tactical Memory guard is limited to Choir, and new Threadbare tactical logic is limited to OBJ05. No new stopping rule or loss outcome was added to Infinity.

The new player choice and rules text use existing native UI controls. Static policy-option/trace wiring and JavaScript syntax were checked; no fresh browser, print, assistive-technology, wheel-install or cross-platform acceptance is claimed. These results do not independently verify every card branch, generator-eligibility interpretation, fun, fatigue, optimal play or human discoverability.

## Exact provenance and attempted runs

The three folders preserve the sequence rather than overwriting earlier results:

1. `2026-10-18-choir-threadbare`: initial two-threshold screen (six cells stopped after 20 games), plus Threadbare discovery and confirmation. **12 experiments / 720 games / six diagnostics.** `evaluated-runtime.tar.gz` reconstructs the initial evaluated engine by removing only the later Choir guard and verifies the resulting SHA-256 against the original manifest; its note documents that reconstruction.
2. `2026-10-18-choir-resolved`: the same numerical candidates after the policy-loop repair. **Six experiments / 600 games / zero diagnostics.** Both candidates failed adoption gates; no confirmation games were launched. Its evaluated runtime is archived.
3. `2026-10-18-choir-timing`: one structural timing candidate, discovery and independent confirmation. **Eight experiments / 800 games / zero diagnostics.** The current runtime/source snapshot is archived here.

All discovery cells use seeds 5000–5099; reusing them after development repairs is explicitly **not** new independent evidence. Threadbare confirmation uses 60000–60099. Choir timing confirmation uses 64000–64099. The earlier reserved 100000–100999 block remains unused. Per-cell diagnostic gates retain invalid attempts; no diagnostic-excluded percentage was used to adopt a candidate. Shared seeds across configurations are paired schedules, not pooled independent samples.

Engine SHA-256: `38ab15641b1c8d8560f4fe5b69deae41c5628d78ce2f611399f763219460f787`.

Promoted content SHA-256: `dd191d0570f5a5b14c042da89c9160ce43041382ff611d11bbab8e56b5b11e86`.

Every export contains its catalog, policy, seed schedule, content/rule/engine identifiers and individual outcomes. Structural timing definitions are embedded in the catalog, not represented as numerical changes. Rules/package identifiers are 1.2.0 for this local development round, while distinct engine hashes identify its evaluated builds. Existing 1.0/1.1 records were not rewritten.

| Study | Configuration | Attempted / planned | Primary / alternative / loss | Diagnostics | Export |
|---|---|---:|---:|---:|---|
| 2026-10-18-choir-threadbare | confirmation-OBJ05-scoring_ai | 100 / 100 | 0 / 85 / 15 | 0 | [10aadc57](../results/studies/2026-10-18-choir-threadbare/confirmation-OBJ05-scoring_ai.json) |
| 2026-10-18-choir-threadbare | confirmation-OBJ05-tactical_ai | 100 / 100 | 0 / 85 / 15 | 0 | [fcdbb203](../results/studies/2026-10-18-choir-threadbare/confirmation-OBJ05-tactical_ai.json) |
| 2026-10-18-choir-threadbare | confirmation-OBJ05-tactical_v1_ai | 100 / 100 | 2 / 69 / 29 | 0 | [f249a6a6](../results/studies/2026-10-18-choir-threadbare/confirmation-OBJ05-tactical_v1_ai.json) |
| 2026-10-18-choir-threadbare | discovery-OBJ03-scoring_ai-generators-4 | 20 / 100 | 1 / 18 / 0 | 1 | [5ccef6d7](../results/studies/2026-10-18-choir-threadbare/discovery-OBJ03-scoring_ai-generators-4.json) |
| 2026-10-18-choir-threadbare | discovery-OBJ03-scoring_ai-generators-5 | 20 / 100 | 6 / 12 / 1 | 1 | [71b4070f](../results/studies/2026-10-18-choir-threadbare/discovery-OBJ03-scoring_ai-generators-5.json) |
| 2026-10-18-choir-threadbare | discovery-OBJ03-scoring_ai-generators-6 | 20 / 100 | 11 / 6 / 2 | 1 | [dadd7225](../results/studies/2026-10-18-choir-threadbare/discovery-OBJ03-scoring_ai-generators-6.json) |
| 2026-10-18-choir-threadbare | discovery-OBJ03-tactical_ai-generators-4 | 20 / 100 | 0 / 19 / 0 | 1 | [3f8976c9](../results/studies/2026-10-18-choir-threadbare/discovery-OBJ03-tactical_ai-generators-4.json) |
| 2026-10-18-choir-threadbare | discovery-OBJ03-tactical_ai-generators-5 | 20 / 100 | 3 / 15 / 1 | 1 | [babdcbdb](../results/studies/2026-10-18-choir-threadbare/discovery-OBJ03-tactical_ai-generators-5.json) |
| 2026-10-18-choir-threadbare | discovery-OBJ03-tactical_ai-generators-6 | 20 / 100 | 7 / 7 / 5 | 1 | [a617fbb4](../results/studies/2026-10-18-choir-threadbare/discovery-OBJ03-tactical_ai-generators-6.json) |
| 2026-10-18-choir-threadbare | discovery-OBJ05-scoring_ai | 100 / 100 | 0 / 89 / 11 | 0 | [c0976149](../results/studies/2026-10-18-choir-threadbare/discovery-OBJ05-scoring_ai.json) |
| 2026-10-18-choir-threadbare | discovery-OBJ05-tactical_ai | 100 / 100 | 0 / 91 / 9 | 0 | [27d650a2](../results/studies/2026-10-18-choir-threadbare/discovery-OBJ05-tactical_ai.json) |
| 2026-10-18-choir-threadbare | discovery-OBJ05-tactical_v1_ai | 100 / 100 | 4 / 67 / 29 | 0 | [49c94d01](../results/studies/2026-10-18-choir-threadbare/discovery-OBJ05-tactical_v1_ai.json) |
| 2026-10-18-choir-resolved | discovery-OBJ03-scoring_ai-generators-4 | 100 / 100 | 2 / 98 / 0 | 0 | [e29824b6](../results/studies/2026-10-18-choir-resolved/discovery-OBJ03-scoring_ai-generators-4.json) |
| 2026-10-18-choir-resolved | discovery-OBJ03-scoring_ai-generators-5 | 100 / 100 | 17 / 80 / 3 | 0 | [b8c2f4ca](../results/studies/2026-10-18-choir-resolved/discovery-OBJ03-scoring_ai-generators-5.json) |
| 2026-10-18-choir-resolved | discovery-OBJ03-scoring_ai-generators-6 | 100 / 100 | 50 / 45 / 5 | 0 | [cb43299d](../results/studies/2026-10-18-choir-resolved/discovery-OBJ03-scoring_ai-generators-6.json) |
| 2026-10-18-choir-resolved | discovery-OBJ03-tactical_ai-generators-4 | 100 / 100 | 0 / 100 / 0 | 0 | [a0b6cf41](../results/studies/2026-10-18-choir-resolved/discovery-OBJ03-tactical_ai-generators-4.json) |
| 2026-10-18-choir-resolved | discovery-OBJ03-tactical_ai-generators-5 | 100 / 100 | 8 / 85 / 7 | 0 | [25c0dc65](../results/studies/2026-10-18-choir-resolved/discovery-OBJ03-tactical_ai-generators-5.json) |
| 2026-10-18-choir-resolved | discovery-OBJ03-tactical_ai-generators-6 | 100 / 100 | 32 / 45 / 23 | 0 | [0c8fe6ad](../results/studies/2026-10-18-choir-resolved/discovery-OBJ03-tactical_ai-generators-6.json) |
| 2026-10-18-choir-timing | confirmation-scoring_ai-control4 | 100 / 100 | 1 / 99 / 0 | 0 | [3b4cdc72](../results/studies/2026-10-18-choir-timing/confirmation-scoring_ai-control4.json) |
| 2026-10-18-choir-timing | confirmation-scoring_ai-timed4 | 100 / 100 | 69 / 30 / 1 | 0 | [169bb49f](../results/studies/2026-10-18-choir-timing/confirmation-scoring_ai-timed4.json) |
| 2026-10-18-choir-timing | confirmation-tactical_ai-control4 | 100 / 100 | 0 / 100 / 0 | 0 | [62b6eb3b](../results/studies/2026-10-18-choir-timing/confirmation-tactical_ai-control4.json) |
| 2026-10-18-choir-timing | confirmation-tactical_ai-timed4 | 100 / 100 | 63 / 33 / 4 | 0 | [fdd5ebbe](../results/studies/2026-10-18-choir-timing/confirmation-tactical_ai-timed4.json) |
| 2026-10-18-choir-timing | discovery-scoring_ai-control4 | 100 / 100 | 2 / 98 / 0 | 0 | [21666fed](../results/studies/2026-10-18-choir-timing/discovery-scoring_ai-control4.json) |
| 2026-10-18-choir-timing | discovery-scoring_ai-timed4 | 100 / 100 | 60 / 37 / 3 | 0 | [1510ba28](../results/studies/2026-10-18-choir-timing/discovery-scoring_ai-timed4.json) |
| 2026-10-18-choir-timing | discovery-tactical_ai-control4 | 100 / 100 | 0 / 100 / 0 | 0 | [e6075e13](../results/studies/2026-10-18-choir-timing/discovery-tactical_ai-control4.json) |
| 2026-10-18-choir-timing | discovery-tactical_ai-timed4 | 100 / 100 | 49 / 38 / 13 | 0 | [7c43f78a](../results/studies/2026-10-18-choir-timing/discovery-tactical_ai-timed4.json) |

## Witnesses and recovery

The timing study’s confirmation seed **64000** wins primary at elapsed turn 5 / night round 4, event 115 under scoring and event 135 under tactical. Those extra elapsed turns are earned turns; they do not advance the night clock. Seed **64002** wins the alternative at the round-4 end step: event 118 under scoring and event 96 under tactical. Both paths have checksum-verified exports. The paired files show seeds changing from early alternative victories to primary victories under the timing rule.

Each study has its own SQLite notebook and outcome-to-seed witness index. The Threadbare folder also contains paired old-loss/new-win traces, frozen-method/replay checks and the original pre-round runtime. `final-runtime.tar.gz` in the timing folder preserves current source, data, tests, assets and docs. Evidence under `results/` is Git-ignored and must accompany handoff explicitly; the combined bundle includes all three studies and this report. No credentials or unrelated project folders are included.

Next simulation work should test Threadbare route selection when a credible recurring engine is visible. The current change successfully recovers alternative wins; its zero natural primary wins should remain visible as that next question. Choir’s new timing rule can serve as the control rather than reopening the rejected five/six-generator candidates without a new hypothesis.
