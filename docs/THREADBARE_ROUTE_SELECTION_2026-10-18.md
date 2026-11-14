# Threadbare: recognizing a First Memory route

**Date:** October 18, 2026. **Current model/package:** 1.3.0. **Status:** candidate C passed the declared confirmation gates and is the current local tactical player.

## Resume here

Threadbare’s current tactical player now recognizes a visible Recurring Cuddles line and can pursue First Memory without discarding the reliable distinct-Toy fallback. On 100 unused confirmation seeds it produced **34 primary / 53 alternative wins / 13 losses**, compared with the preserved 1.2 player’s **0 / 83 / 17**. Of the control’s 83 winning seeds, **82 remained wins**; 34 changed route to primary, 48 stayed alternative and one became a loss. Five previous losses became alternative wins.

**All game definitions are unchanged.** Threadbare still requires three First Memory reanimations or four different reanimated Toys. Choir’s delayed fallback, Loop’s lifetime returns, setup, quantities, timing and costs remain as in 1.2.0. Model identity advanced because replay must distinguish the new policy. Scoring stays the default. Current tactical is `tactical_ai`; the reliable alternative-focused 1.2 player is preserved as `tactical_v2_ai`, alongside the existing `tactical_v1_ai`.

The round contains **15 experiments / 1,500 attempted games**, all valid, across three archived candidate builds. These are not 1,500 independent confirmation samples: discovery reused development seeds, and control configurations repeat across builds. No full suite or automatic 1,000-game campaign was run. Everything remains local and uncommitted; there was no staging, push, deployment or publication.

## What the player recognizes

The policy first protects the possibility of recurrence. In the previous player, First Memory was commonly played through Flashback at setup even when the guaranteed held Plushcaller could recover it normally. Flashback marked the recurring body for exile on its next departure. A policy looking for a safe later sacrifice/reanimation engine then correctly rejected that body—but the earlier choice had already closed the route.

Current tactical penalizes that irreversible Flashback choice when a legal held Plushcaller can recover First Memory without the exile restriction. It then pursues recurrence only when public information supports the line:

- First Memory has already been reanimated, remains in play or discard, is not exile-marked, and its entrance is within a conservative supported set of Toys.
- Recurring Cuddles is visible in play or hand. The player considers its once-per-turn use, currently affordable casting and public next-turn mana/hand tax. A hidden copy in the deck is not an engine.
- Enough night rounds remain for the missing First Memory returns. An expired/late line is rejected.
- The ritual can be replayed into play or retained through the projected hand limit with a known affordable recast. Discard choices preserve the engine rather than cash it in for a high-value-looking card.

When those conditions hold, current tactical favors sacrificing/reanimating the recurring First Memory, reserves unrelated Toy Flashbacks as fallback options, and avoids unnecessary Plushcaller chains interrupting the chosen route. A harmless already-counted secondary Toy may be reanimated instead of another new design. When the known engine is missing, unaffordable, too late, or exile-marked, it uses the established alternative-focused choices.

The trace’s `protected_hand_slot` is a **policy estimate and discard priority**, not an added rules protection or larger hand size. Future draws and dice are not inspected. The forecast is a heuristic, not a proof of a guaranteed win: effects, mandatory secondary reanimation, extra turns and later state changes can alter the line. The calculation is revisited as the public state changes.

The player can defer a legal alternative win to follow a recognized recurrence line. That is a deliberate strategic tradeoff, bounded here by seed-paired loss guardrails. A mandatory entrance effect may still complete the alternative, and that remains a normal accepted victory. No game win check was disabled to manufacture primary wins.

## Fixed discovery and fresh confirmation

All cells used 100 games, identical content and the named policy. The final candidate was frozen before confirmation on **72000–72099**. Discovery **7100–7199** was reused during development; it is explicitly not holdout evidence.

| Block | Player | Primary / alternative / loss | Total wins | Mean winning turns | Mean actions, all valid games |
|---|---|---:|---:|---:|---:|
| discovery | Scoring | 0 / 85 / 15 | 85/100 | 4.16 | 23.45 |
| discovery | Preserved 1.2 tactical | 0 / 84 / 16 | 84/100 | 3.83 | 21.57 |
| discovery | Current route-aware tactical | 31 / 55 / 14 | 86/100 | 4.23 | 21.58 |
| confirmation | Scoring | 0 / 85 / 15 | 85/100 | 3.75 | 21.84 |
| confirmation | Preserved 1.2 tactical | 0 / 83 / 17 | 83/100 | 3.61 | 21.16 |
| confirmation | Current route-aware tactical | 34 / 53 / 13 | 87/100 | 4.08 | 21.44 |

### Preserving winning seeds

In discovery, all 84 of the old player’s alternative-win seeds stayed wins: 31 became primary and 53 stayed alternative. The candidate also rescued two losses.

On independent confirmation:

| Previous 1.2 outcome → current outcome | Seeds |
|---|---:|
| Alternative → primary | **34** |
| Alternative → alternative | **48** |
| Alternative → Nightfall loss | **1** |
| Nightfall loss → alternative | **5** |
| Nightfall loss → Nightfall loss | **12** |

The lower alternative count is therefore largely a route change, not discarded victories. Overall success was 87/100 versus the control’s 83/100 and scoring’s 85/100. The paired estimated change against 1.2 was +4 percentage points with an approximate 95% interval **−0.76 to +8.76 points**. Against scoring it was +2 points, approximately **−0.76 to +4.76**. Both include zero; this study does **not** establish a higher true overall win rate or formal noninferiority. Primary route use increased substantially while meeting the practical win-preservation gates.

The gates, fixed before the first discovery block, required at least five more primary wins per 100 than the 1.2 control; no more than five fewer total wins than either control/scoring; no more than five old alternative-win seeds turning into losses; and no diagnostics. Candidate C passed in discovery and confirmation. These are prototype acceptance thresholds, not universal targets for fun or balance.

Pacing changed modestly: current winning games averaged **4.08 elapsed turns** versus 3.61 for the 1.2 control on confirmation. Mean actions across all valid games were 21.44 versus 21.16. More recurrence is observed; whether that repetition is satisfying or tiring remains unknown.

## Failed candidates remain visible

| Candidate | Development result | Confirmation result | Disposition |
|---|---|---|---|
| A: recognize a safe engine after the first reanimation | 0 primary, 84 total wins; identical outcomes to 1.2 | Not run | Failed discovery primary gate |
| B: also avoid unnecessary First Memory Flashback | 7 primary, 86 total wins | 1 primary, 91 total wins on 68000–68099 | Preserved wins, but failed the five-primary confirmation gate |
| C: reserve the visible next-turn engine and its fallback resources | 31 primary, 86 total wins | **34 primary, 87 total wins on new 72000–72099** | Adopted locally |

Candidate A’s observation-only replay audit reproduced all 100 stored state hashes. Every game ended with one First Memory reanimation; the recurring body was exile-marked in the inspected engine states. The audit explained why later recurrence recognition never activated. A remains archived rather than being rewritten to include B’s safeguard.

B’s confirmation block was consumed and was not reused as confirmation for C. C’s changes were developed on the original discovery seeds, with a new frozen plan and new unused confirmation block. B’s 91/100 total success is retained as a real tradeoff, not hidden because it failed the primary-route objective. This is one bounded follow-up to that failure, not a claim to have found the best possible player.

## Natural witnesses and the remaining loss

- **Confirmation seed 72000:** current tactical recognizes the held Cuddles line on turn one at event **22**, before it is affordable in that turn (`ready_this_turn=false`). It reaches three First Memory reanimations and primary victory at event **142**, elapsed turn 3 / night round 2. The extra elapsed turn is a real earned turn. The matched 1.2 control wins by the alternative; both traces are exported.
- **Discovery seed 7102:** a separate natural primary witness reaches the third First Memory reanimation at elapsed turn 3 / night round 3, outcome event **151**. No fixture board or manufactured resources were used for either seeded witness.
- **Confirmation seed 72001:** current tactical wins the alternative with two First Memory reanimations and four different reanimated designs. The route was eligible earlier, but a resolving entrance chain completes the alternative at event **81**. The game accepts it normally; route preference does not override mandatory effects or outcome priority.
- **Confirmation seed 72032:** the one old alternative win that became a loss. The current player ends with one First Memory reanimation and three distinct reanimated designs; the control reached four. The candidate trace records no primary commitment in this game, so it would be incorrect to attribute that loss specifically to a failed Cuddles plan. The opening safeguard and later decisions changed the subsequent game/random-event stream. Both traces are preserved.

Trace `route` events explain local eligibility, not final outcomes. Win checks occur after compound effects finish. Some post-threshold eligibility wording still describes the generic first-reanimation gate; use the recorded counter/outcome to interpret those late events, not the wording as a separate rule.

## Verification and provenance

- Final focused selection: **31 passed**, covering visible recurrence, legal primary completion, next-turn affordability, hand capacity, exile/late/no-engine fallback, hidden-order/environment-RNG boundaries, the natural setup safeguard, old immediate-win behavior, Loop’s legal recipe, seeded replay, persistence and engine-version rejection. Seven parameterized checks confirm current tactical matches preserved 1.2 state hashes outside Threadbare on seed 4. These are targeted checks, not a full suite or exhaustive semantic certification.
- The four 1.2 tactical helper/method bodies were preserved exactly under their baseline names, checked by AST comparison. The baseline reproduced 20 original 1.2 Threadbare state hashes, including under the final build. Existing 1.1/1.2 records were not migrated or edited to bypass replay checks.
- Catalog validation remains 31 designs / 40 copies / eight objectives. Content hash is unchanged from 1.2.0. Model/package 1.3.0 identifies different policies so old experiments cannot silently replay under changed decisions.
- The native player selector keeps scoring as default, with current players first and historical tactical players grouped as study controls. A **Threadbare route choice** trace filter exposes the new explanations. Static selector/trace wiring and JavaScript syntax were checked. No fresh browser, assistive-technology, print, installed-package or cross-platform acceptance is claimed.
- Game invariants/replays are evidence of this implementation, not independent rules correctness. No expert-play, optimal strategy, human enjoyment or universal difficulty claim is made. Known future mana/hand-tax estimates are conditional plans; the player is not a full future-turn search engine.

### Source identity

Engine SHA-256: `07c5cccec8931d3a9c45099d43ae0ef2c268ac1df832e2b2b7529c386dfced7c`.

Unchanged content SHA-256: `dd191d0570f5a5b14c042da89c9160ce43041382ff611d11bbab8e56b5b11e86`.


All three candidates use model identifier 1.3.0 as local development builds; their distinct engine hashes and source archives identify the evaluated code. `before-runtime.tar.gz` preserves the 1.2 starting point. A and B each have `evaluated-runtime.tar.gz`; C has `final-runtime.tar.gz`. Current confirmed experiments replay with the final current engine; A/B require their archived builds. No hashes were altered in stored manifests.

The 1,500 attempted games comprise A’s 300 discovery attempts, B’s 300 discovery + 300 confirmation, and C’s 300 discovery + 300 confirmation. Repeated controls/development seeds are deliberately not pooled to claim extra precision. All attempts were valid; no diagnostic exclusions occurred. The earlier 100000–100999 reserved block remains unused.

| Candidate folder | Configuration | Primary / alternative / loss | Experiment export |
|---|---|---:|---|
| 2026-10-18-threadbare-routing | discovery-scoring_ai | 0 / 85 / 15 | [030c744b](../results/studies/2026-10-18-threadbare-routing/discovery-scoring_ai.json) |
| 2026-10-18-threadbare-routing | discovery-tactical_ai | 0 / 84 / 16 | [a4c4a29b](../results/studies/2026-10-18-threadbare-routing/discovery-tactical_ai.json) |
| 2026-10-18-threadbare-routing | discovery-tactical_v2_ai | 0 / 84 / 16 | [991f73ce](../results/studies/2026-10-18-threadbare-routing/discovery-tactical_v2_ai.json) |
| 2026-10-18-threadbare-routing-b | confirmation-scoring_ai | 0 / 91 / 9 | [51e5ac84](../results/studies/2026-10-18-threadbare-routing-b/confirmation-scoring_ai.json) |
| 2026-10-18-threadbare-routing-b | confirmation-tactical_ai | 1 / 90 / 9 | [f0725617](../results/studies/2026-10-18-threadbare-routing-b/confirmation-tactical_ai.json) |
| 2026-10-18-threadbare-routing-b | confirmation-tactical_v2_ai | 0 / 89 / 11 | [e6334a55](../results/studies/2026-10-18-threadbare-routing-b/confirmation-tactical_v2_ai.json) |
| 2026-10-18-threadbare-routing-b | discovery-scoring_ai | 0 / 85 / 15 | [02722e45](../results/studies/2026-10-18-threadbare-routing-b/discovery-scoring_ai.json) |
| 2026-10-18-threadbare-routing-b | discovery-tactical_ai | 7 / 79 / 14 | [5ace0844](../results/studies/2026-10-18-threadbare-routing-b/discovery-tactical_ai.json) |
| 2026-10-18-threadbare-routing-b | discovery-tactical_v2_ai | 0 / 84 / 16 | [40b74c92](../results/studies/2026-10-18-threadbare-routing-b/discovery-tactical_v2_ai.json) |
| 2026-10-18-threadbare-routing-c | confirmation-scoring_ai | 0 / 85 / 15 | [8ef5c8e7](../results/studies/2026-10-18-threadbare-routing-c/confirmation-scoring_ai.json) |
| 2026-10-18-threadbare-routing-c | confirmation-tactical_ai | 34 / 53 / 13 | [82e64a20](../results/studies/2026-10-18-threadbare-routing-c/confirmation-tactical_ai.json) |
| 2026-10-18-threadbare-routing-c | confirmation-tactical_v2_ai | 0 / 83 / 17 | [b6704406](../results/studies/2026-10-18-threadbare-routing-c/confirmation-tactical_v2_ai.json) |
| 2026-10-18-threadbare-routing-c | discovery-scoring_ai | 0 / 85 / 15 | [879fe580](../results/studies/2026-10-18-threadbare-routing-c/discovery-scoring_ai.json) |
| 2026-10-18-threadbare-routing-c | discovery-tactical_ai | 31 / 55 / 14 | [3e245eb5](../results/studies/2026-10-18-threadbare-routing-c/discovery-tactical_ai.json) |
| 2026-10-18-threadbare-routing-c | discovery-tactical_v2_ai | 0 / 84 / 16 | [144f432f](../results/studies/2026-10-18-threadbare-routing-c/discovery-tactical_v2_ai.json) |

## Recover and continue

The evidence bundle includes all three studies, plans, gates, comparison tables, per-game exports, failed candidates, source archives and witness indexes. `*-alternative-to-primary-*-candidate/control.json` preserves matched route changes, `*-alternative-lost-*` preserves the downside, and `*-witnesses.json` maps each observed outcome to a verified trace. The SQLite notebook in the C folder is the current replayable study. `results/` is Git-ignored, so include the evidence bundle explicitly when handing work off.

To inspect the confirmed notebook, with no other process using this database:

```sh
python3 main.py serve --database results/studies/2026-10-18-threadbare-routing-c/workbench.sqlite3
```

The next useful simulation work is to identify which projected recurrence lines fail or finish through the alternative and improve the explanation/forecast for those states. Keep this confirmed player as the next control. Additional optimization should use a new question and untouched confirmation seeds rather than retuning on 72000–72099.
