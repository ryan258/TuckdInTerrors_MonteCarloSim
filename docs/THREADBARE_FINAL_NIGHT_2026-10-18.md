# Threadbare: a final-night alternative finish

**Date:** October 18, 2026. **Current model/package:** 1.5.0. **Status:** final-night candidate B passed the declared gates and is adopted locally. All game definitions/content are unchanged.

## Resume here

The current tactical player can use **Last Goodbye → return First Memory Plushcaller to hand → replay it → reanimate the missing fourth Toy design**, only in the final Nightfall round, when that line is visible and affordable and no secured primary route is active.

It recovers **six of the 40 losses** from the four preceding 100-seed blocks, retaining every previous win and all 148 primary final-state hashes in those blocks. Additional development seeds supply four more recovered losses. New discovery and untouched confirmation each supply one more recovery, with no existing win lost and no primary converted to alternative. Across all seven paired blocks, **all 624 previous wins remain wins**, including exact state hashes for **all 256 primary wins**. The twelve added wins are alternatives.

The original 40-loss set still has **34 losses**. This is one bounded tactical improvement, not a claim that the player is optimal or the game balanced. The new confirmation gain is one game out of 100; its sparse paired interval includes zero.

## Diagnosis and tactical line

All 40 original losses were reproduced with their recorded final-state hashes under 1.4. Every one ended with **one First Memory reanimation and three different reanimated designs**. None of the decision-state observations showed a secured primary commitment. Their shared problem was completing the fourth design, rather than completing an attempted Cuddles recurrence.

A direct Chair/Wisp return-and-replay probe changed some already-winning lines but recovered none of these losses. The useful opening was Last Goodbye's printed First Memory return-to-hand bonus. The previous sacrifice heuristic generally preferred a lower-value Toy, preserving the high-value Plushcaller body but missing its useful entrance on replay.

The new helper requires all of the following visible conditions:

- Current night round has reached this objective's Nightfall round: **round 8** for standard Threadbare. Extra elapsed turns use their actual night round.
- First Memory is a Plushcaller in play and is not marked for exile.
- Exactly one design is missing from the alternative threshold, and a fresh Toy design is actually in discard.
- There is no currently secured primary route.
- Replaying First Memory is affordable after paying for the spell, using either the unused free Toy play or known ordinary/restricted Toy mana. The returned card's old hand tax clears normally.
- No Theater replacement or attached protector could interrupt the intended return.

For a legal Last Goodbye cast meeting those conditions, action scoring prioritizes it before spending the free Toy play. During that specific spell's resolution, targeting chooses First Memory and its optional departure prevention is declined. The printed spell returns it to hand. Existing replay/reanimation choices then supply the fourth design; an immediate alternative Flashback can also finish if available. No stored plan flag, future draw assumption, hidden deck lookup or RNG inspection is used.

**Returning from discard to hand and playing from hand do not count as First Memory reanimations.** The entrance reanimates another Toy from discard. Natural witnesses finish with the First Memory counter still at one and four distinct designs counted. Neither objective threshold nor victory priority changed.

## Why the earlier versions were rejected

The unrestricted development probe recovered 14 of the original 40 losses but converted five known primary wins into alternatives. Restricting it to the last three night rounds still converted one. These are developer counterfactual probes, not independent confirmation experiments.

Frozen candidate A used the last **two** night rounds. It recovered nine original losses and preserved all wins in the original four blocks. However, fresh development **8300–8399** exposed seed **8369**: its previous primary became an alternative. Total wins increased from 91 to 95, but primary wins fell from 45 to 44. The per-seed primary gate failed, so A was rejected without confirmation. Both paired traces, exports, failed gate and evaluated source remain preserved.

Candidate B waits until the final night round. It preserves 8369's exact primary state hash, retains earlier rounds for recurrence, and accepts a smaller fallback opportunity. Development/diagnosis used all five earlier blocks; those are regression evidence. B was frozen before discovery **8400–8499**. Only after regression and discovery passed was untouched confirmation **78000–78099** run. No tuning followed confirmation.

## Paired results

Each row uses 100 paired seeds, the exact frozen 1.4 control and current 1.5 candidate, with identical game content. P/A/L means primary wins / alternative wins / Nightfall losses.

| Block | Seeds | 1.4 P/A/L | 1.5 P/A/L | Recovered losses |
|---|---|---:|---:|---:|
| old-confirmation | 72000–72099 | 34 / 54 / 12 | 34 / 55 / 11 | 1 |
| old-development | 8100–8199 | 28 / 64 / 8 | 28 / 66 / 6 | 2 |
| old-discovery | 8200–8299 | 46 / 46 / 8 | 46 / 48 / 6 | 2 |
| old-new-confirmation | 76000–76099 | 40 / 48 / 12 | 40 / 49 / 11 | 1 |
| old-failed-development | 8300–8399 | 45 / 46 / 9 | 45 / 50 / 5 | 4 |
| discovery | 8400–8499 | 32 / 56 / 12 | 32 / 57 / 11 | 1 |
| confirmation | 78000–78099 | 31 / 54 / 15 | 31 / 55 / 14 | 1 |

The original-six recovered seeds are **72029, 8111, 8173, 8262, 8275 and 76075**. Development seed rescues are **8308, 8313, 8331 and 8367**. New discovery rescues **8410**, and untouched confirmation rescues **78024**. Seed **72032**, repaired in the preceding round, remains an alternative win.

The fixed gates require every prior primary-winning seed to remain primary, every other winning seed to remain a win, zero diagnostics, and at least one recovered regression loss. This is stronger than preserving aggregate counts, which could conceal losses offset by gains. B passed every gate in every block.

On fresh discovery, the control had 32 primary / 56 alternative / 12 losses; the candidate has **32 / 57 / 11**. On untouched confirmation, the control had 31 / 54 / 15; the candidate has **31 / 55 / 14**. The confirmation transitions are 31 primary retained, 54 alternatives retained, 14 losses retained and one loss recovered. The paired +1 point estimate has an approximate 95% interval **−0.96 to +2.96 points**, with a sparse-pair warning. It does not establish a higher population win rate or formal noninferiority.

The seven blocks are not pooled into one independent rate estimate. Five were used for development/regression, and historical controls are reused. Final-night play can still preempt a hypothetical later primary route that this conservative recognizer cannot see, including effects/extra turns; no guarantee is claimed for untested seeds. Whether players enjoy this line remains unknown.

## Natural witnesses

- **72029:** original loss recovered on elapsed turn 8 / night round 8. Route explanation event **318** identifies the finishing choice; **outcome 340** records the alternative.
- **8173:** original loss recovered on turn 8 / round 8, explanation **384**, outcome **416**.
- **8410:** new-discovery recovery on elapsed turn **11 / night round 8**, explanation **315**, outcome **341**. Earned extra turns explain the elapsed/night difference.
- **78024:** untouched-confirmation recovery on turn 8 / round 8, explanation **343**, outcome **364**. First Memory remains at one reanimation.
- **8369:** A's lost primary is retained under B with its exact 1.4 final-state hash. Its A-control and A-candidate traces are saved separately.

These are ordinary seeded games, with no manufactured setup or resources. The route explanation is a local decision record; the subsequent outcome event proves the observed finish in that replay.

## Verification and provenance

- **59 focused tests passed in 0.41 seconds.** New checks cover legal free/paid/restricted-mana replay, final-night timing, fresh-design count, unsafe/protected/exile-marked bodies, post-spell affordability, secured primary priority, prevention/targeting scope, hidden-state independence, natural rescues and the previous 72032 repair. Existing route, Choir/Loop, tax, legal-action, persistence and old-engine checks remain in the focused selection. No full suite was run.
- Three initial fixture assertions expected Plushcaller replay while leaving a direct winning Flashback unused; the player correctly selected that immediate alternative. The fixture now spends Flashback to isolate the intended replay sequence. Both initial and final receipts are retained. No evaluated engine change was made for this fixture correction.
- **68 checksum-verified witness replays** cover all changed-outcome seeds, the rejected A primary, 72032 and representatives of each outcome. The frozen 1.4 controls reproduce the 500 previous result hashes. All 256 primary state hashes match across seven blocks.
- Source AST comparison shows changes only to current tactical scoring, targeting and prevention, plus two visible-state recognition helpers. The recurrence recognizer, preserved players and game-mechanics methods are unchanged. Catalog validation remains 31 designs / 40 copies / eight objectives, with unchanged content hash.
- There are **19 distinct experiment IDs / 1,900 recorded attempts**, all valid: A's 1,000 attempts, then B's 500 new regression-candidate attempts and 400 new discovery/confirmation attempts. B reuses 500 verified A-control results and original manifests instead of rerunning them. Development probes and replay audits are separate from that count, and are not treated as extra independent samples.
- Scoring stays the default. No new permanent player option was added. Model/package 1.5.0 distinguishes changed decisions for replay. Existing manifest hashes were not migrated or edited. No browser, human-play, accessibility-device, installed-package, print or optimal-strategy acceptance is claimed.
- Work remains local and uncommitted, with no staging, push, deployment or publication. Unrelated working-tree changes, including inherited CRLF/whitespace findings, remain preserved.

### Identity and recovery

Current engine SHA-256: `bf79519129d021be61841add8356a49a8786639b41246d1bc5e0e71281aabd25`.

Frozen 1.4 engine SHA-256: `b7900527cb383f0c86e666bbc89dd7e403760f26ea0129eacf7d843a1e9a69cc`.

Unchanged content SHA-256: `dd191d0570f5a5b14c042da89c9160ce43041382ff611d11bbab8e56b5b11e86`.

The current notebook is `results/studies/2026-10-18-threadbare-remaining-losses-b/candidate.sqlite3`:

```sh
python3 main.py serve --database results/studies/2026-10-18-threadbare-remaining-losses-b/candidate.sqlite3
```

Its `study.py` verifies frozen hashes and per-seed gates. `audit.py` verifies traces and primary hashes. `before-runtime.tar.gz` recovers the exact 1.4 control; A's `evaluated-runtime.tar.gz` recovers the rejected 1.5 development build; B's `final-runtime.tar.gz` preserves the adopted 1.5 build. Both development builds are identified by their distinct engine hashes. Control databases require the archived control runtime for replay.

`evidence-manifest.json` hashes the included evidence. The ZIP contains both candidate folders, diagnosis/probe records, source archives, experiment exports, databases, witnesses and this report. Expanded control runtimes and caches are omitted because the archives recover them. Since `results/` is Git-ignored, include the ZIP explicitly in a handoff. The next round should treat these seeds as consumed and retain 1.5 as the control.
