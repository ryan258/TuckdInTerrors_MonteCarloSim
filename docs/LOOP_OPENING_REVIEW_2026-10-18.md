# Loop: a visible opening, two plans, and a useful deadline

**Date:** October 18, 2026. **Current model:** 1.11.1. **Status:** retained locally as a rules prototype for playtesting; human enjoyment and accessibility acceptance remain open. Final simulation confirmation was frozen under 1.11.0. The subsequent 1.11.1 Threadbare repair preserves all 300 final Loop hashes. This review does not change game source or relabel old manifests.

## The game change

The earlier standard Loop guaranteed Dirge Bear in hand and Recurring Cuddles in play. Repeating that starting engine won in round three. Its six-design hand-recovery alternative had only a generous controlled-position witness. That was legal but weak evidence of an interesting, replayable scenario.

The current opening starts **Memory Loop of Scratched Records in play**, with no other named card guaranteed. Draw five and choose First Memory from the Toys in that visible hand. If all five are non-Toys, keep them, find only the first Toy from the deck, and choose it. This is finite and does not offer the whole deck as a tutor. Place the chosen Toy in discard, shuffle the remaining deck, refill to five, then resolve Memory Loop's entrance: First Memory comes to hand and creates one Memory. The resulting setup has **six hand cards and one Memory**. The first normal draw makes seven at the first main-phase request.

The primary still requires **three actual returns of the same physical Toy to play** after it leaves. Initial entrance does not count. The alternative now requires **three different Toy designs returned from discard to hand**, including First Memory's setup recovery. Repeated copies of one design do not add diversity credit. Reanimation alone does not count toward this alternative.

Nightfall is **round six**. The one-draw-per-turn limit remains. Creep begins at effective round four; from effective round five it takes a Spirit and a random hand card. Successful Memory Loop trades advance effective Creep. Without extra turns, ordinary Memory Loop offers occur in rounds three and five, leaving round six for a final recovery. The player must prepare discard targets and find enough useful return/replay actions before the deadline. Ending a main phase early is not the only relevant choice: setup, targets, optional effects and discards also matter.

The Play page explains the saved catalog's opening instructions. Visible Toys show their own return counter and whether their design has already counted toward hand recovery. Face-down exile still hides these fields. These provisions have automated checks; no rendered-browser or actual voice/device acceptance is claimed.

## Rejected drafts are part of the evidence

| Stage | Evidence and disposition |
|---|---|
| Earlier fixed Keeper/two-origin proposal | Another fixed round-three template; rejected in the earlier Loop probe. |
| Opening-hand screen, 20 seeds per cell | Two seven-round candidates: three hand-return designs, or a broader hand/play recovery goal. Both routes appeared. Kept the hand-return identity; the broader version overlapped Threadbare. The initial all-non-Toy redraw was replaced before confirmation with keeping the original five and finding the first Toy. |
| Refined seven-round confirmation, 50 seeds per cell | Scoring 14 primary / 12 alternative / 24 losses; tactical 25 / 7 / 18. Initially promising. A later mostly-pass counterexample won **40/50**, so this draft was rejected despite both routes being observed. |
| Six rounds without a tactical cue, 50 fresh seeds per cell | Scoring 20 / 2 / 28; tactical 25 / 0 / 25. The patient routine won 0/50, but tactical never reached the alternative. Failed the declared both-routes-per-purposeful-profile gate. |
| Six rounds with a visible immediate-win cue, 100 fresh seeds per cell | Both routes observed for scoring and tactical; patient routine 0/100. Frozen for the current review. No source tuning followed this confirmation. |

The final tactical addition is narrow: use Wisp when an offered discard Toy supplies the third fresh hand-return design, or when Wisp's currently available free replay completes the physical Toy's third return. A known immediate primary replay takes priority. It does not forecast a draw, hidden deck order or future RNG. The new cue applies only to the new Loop setup mode; old policy method bodies remain unchanged.

## Final fixed-block observations

These cells use **111000–111099**, frozen before running. All 300 attempts are valid. P/A/L means primary / alternative / Nightfall loss. Each is a policy-specific prototype observation, not an estimate of human difficulty.

| Player | P / A / L | Total wins | Observed winning night rounds |
|---|---:|---:|---|
| Random | 6 / 6 / 88 | 12/100 | 5–6 |
| Scoring | 38 / 10 / 52 | 48/100 | 3–6 |
| Tactical | 54 / 12 / 34 | 66/100 | 2–6 |

The separate patient counterfactual uses those already consumed seeds. It maintains a free Toy body, passes main actions, makes simple fresh-design discard/return choices, and accepts printed automatic free plays. It casts no non-Toys, uses no activated abilities, Flashback or evolution. It loses all 100. This refutes that specific sampled routine as an easy fallback; it does not prove that every passive or repetitive strategy fails.

Scoring's primary wins include 22 Cuddles-only, nine Keeper-only, six using both, and one other ability pattern. Tactical's include 37 Cuddles-only, seven Keeper-only, nine using both, and one other pattern. These classify abilities actually used, not exclusive causal explanations. Cuddles is still prominent. Different First Memories or pattern labels do not establish human strategic variety.

The two tactical round-two wins, **111040 and 111093**, both assemble Keeper and Dirge from the deal, then repeat legal Keeper returns. This strong synergy remains legal. The former guaranteed opening has been removed, but fast/repetitive assembled combinations have not been eliminated or concealed.

## Normal-opening play and recovery examples

These are automated fixtures that choose only offered public options through the human transcript layer. They are neither actual human feedback nor optimal strategies. No fixture mana, prepared zones or injected progress is supplied.

| Example | Seed | Result | Accepted choices |
|---|---:|---|---:|
| Primary | 98003 | Third physical Toy return, round five | 28 |
| Alternative | 98005 | Third distinct hand-return design, round five | 25 |
| Ordinary recovery comparison | 98007 | Primary, round three | 12 |
| Skip the second main phase | 98007 | Primary, round four | 17 |

All four export/restore with exact current engine/adapter/catalog identity. Each also cold-reopens halfway through its transcript and completes to the exact recorded final hash. The current sixteen-route matrix now uses the first two current examples. The old guaranteed primary and six-design/30-mana alternative remain separately labeled legacy tests; their historical evidence is preserved.

An 18-run development probe compares skipped main phases on these three consumed example seeds. Some earlier skips in 98003 and 98005 produce losses; later skips may retain a win. Some named phases are never reached or originally contain no non-pass action, and the saved counts identify them. This is limited counterfactual recovery evidence, not a single-move mistake experiment, a controlled future-randomness comparison, or a claim of universal forgiveness. No tuning follows it.

## Verification and recovery

The final audit strictly replays **all 300 original confirmation games** under their frozen 1.11.0 runtime. The current 1.11.1 engine independently matches all 300 final hashes and route observations. Another **140 paired hashes per runtime** match the old 1.10 control across the other seven scenarios. All 31 card definitions and the other seven objective dictionaries are unchanged by the Loop redesign.

At the engine-method AST level, Loop changes only `_setup`, `tactical_choice` and `tactical_score`. Removing their new-setup-mode branches restores the corresponding 1.10 method ASTs exactly. The only subsequent engine-method change is the separately verified Threadbare reservation repair. Human adapter identity is recorded separately.

**64 focused checks passed in 12.16 seconds.** They cover the visible opening and finite all-non-Toy fallback, current primary/alternative goals, Wisp priority and exclusions, physical-card counters, old contracts, all eight setup bans and human-adapter completion paths, HTTP requests in memory, exact persistence/replay, stale/illegal input, undo, hidden exile and old-build protection. Sixteen current route witnesses and two separately labeled legacy Loop witnesses were exported. JavaScript syntax also passed. No full suite, listening HTTP server, browser render or human acceptance test was run.

The structured experiments across all retained stages comprise **27 experiment IDs and 1,050 valid attempts**. Those include controls, rejected candidates and development/confirmation cells; they are not pooled into one independent estimate. Patient probes, source/compatibility audits, scripted Play examples and missed-turn branches are separate investigations.

Evidence is in `results/studies/2026-10-18-loop-opening/`, with the final review in `return-cue/`. Earlier root-level audits, human examples and archives belong to the seven-round draft; they are not current six-round evidence. `pressure-six/` retains the failed no-cue draft. `return-cue/frozen-loop-runtime.tar.gz` recovers the actual final-confirmation engine; `return-cue/current-runtime.tar.gz` preserves the current integrated build. No old engine hashes or stored results are migrated.

Open final frozen experiments with their frozen runtime. In the supplied working checkout, the extracted runtime is already present:

```sh
python3 results/studies/2026-10-18-loop-opening/return-cue/frozen-runtime/main.py serve --database results/studies/2026-10-18-loop-opening/return-cue/workbench.sqlite3
```

After unpacking the portable ZIP, recover that runtime first:

```sh
python3 -m tarfile -e results/studies/2026-10-18-loop-opening/return-cue/frozen-loop-runtime.tar.gz results/studies/2026-10-18-loop-opening/return-cue/frozen-runtime
```

These paths assume the study is restored under the project's `results/studies/` directory; the ZIP's top-level folder is `2026-10-18-loop-opening/`. Current Play examples are in `return-cue/scripted-play.sqlite3` and the exported `*-play-session.json` files. The portable `2026-10-18-loop-opening-round.zip` contains stage plans, rejected drafts, databases, archives, strict witnesses, current examples, tests and a SHA-256 manifest. Expanded runtimes and caches are omitted. `results/` is Git-ignored, so handoff must include the ZIP explicitly.

The current prototype is better supported as a candidate for interesting play: both goals occur from ordinary openings, a fixed guaranteed recipe is gone, and one obvious waiting routine was tested and rejected. Actual clarity, rewarding difficulty, fatigue cost and repeated-play preference remain unverified. This does not complete the overall game goal.
