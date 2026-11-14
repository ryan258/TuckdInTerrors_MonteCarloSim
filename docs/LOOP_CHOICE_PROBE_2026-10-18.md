# Loop: a rejected change that only replaces the recipe

**Date:** October 18, 2026. **Evaluated canonical model:** 1.9.0. **Decision:** reject the two-origin proposal; no Loop rules or card data changed.

Loop's guaranteed Cuddles/Dirge opening wins by repeating the same physical Toy through discard three times. In the current 20-seed screen, tactical wins all 20 on turn three, before Creep begins. A previous simulation repair made the route legally reachable; that alone did not establish replayability.

The proposed change required the repeated Toy to return through **both hand and discard**, while retaining three actual returns. The unobserved six-design discard-to-hand alternative was provisionally lowered to three designs for the development probe. Neither change was adopted. The evaluation asked whether the additional condition creates a branch, rather than merely adding counters or changing the preferred starting Toy.

It fails that check. A fixed Keeper setup/opening wins all 20 tested seeds, **90000–90019**, on turn three under the proposed primary condition:

| Turn | Ordinary legal sequence | Keeper returns counted |
|---|---|---:|
| Setup | Choose Stitched Keeper as First Memory in discard. Keep the scenario's guaranteed Cuddles in play and Dirge in hand. | 0 |
| 1 | Play Dirge free. Activate Cuddles, sacrificing Dirge and reanimating Keeper. This is Keeper's first entrance, so it is not a return. | 0 |
| 2 | Use Keeper's tap/sacrifice ability to return itself to hand. Replay it free. Pay two mana to cast Cuddles, then sacrifice/reanimate Keeper. | 2: hand, discard |
| 3 | Use Keeper to return itself to hand and replay it free. | 3: hand, discard, hand |

The script uses visible legal actions, normal starting resources and actual physical-card identity. It does not manufacture counters, reorder the deck or search future draws. The recipe deliberately uses Keeper's ability at most once per turn even though the underlying card does not impose that restriction. Initial development code needed that sequencing guard; using the ability again immediately after the free replay strands Keeper in hand instead of completing the planned Cuddles step.

The 20 canonical control games also win on turn three. Thus the proposed gate has a legal deterministic replacement recipe before Creep. These are already-used development seeds, not fresh population-rate evidence. The result is a counterexample to the claim that the new requirement removes fixed opening play; it does not measure human enjoyment or prove a globally optimal strategy. The proposed variety alternative was not independently established and receives no viability claim from this test.

`results/studies/2026-10-18-loop-choice/probe.py` preserves the separate development subclasses. `prototype-catalog.json`, the catalog/driver/base-engine hashes, all 40 outcome rows, `keeper-recipe-witness.json` and `evaluated-runtime.tar.gz` identify what ran. The subclass's origin sets are separately exported in `probe-results.json`; they are not included in the base engine's ordinary state hash. This is explicitly a developer counterfactual, not a persisted workbench experiment or a strict-engine replay of a new canonical version.

The next useful step is direct play of the actual choices and pressure, supported by the new [guided Play mode](GUIDED_PLAY.md), plus independent route examples. A replacement Loop design must change the decision structure without simply forcing Keeper as the new best setup, adding busywork or making the game depend on finding one random enabler. The current Loop repetition problem remains open in [game completion evidence](GAME_COMPLETION.md).
