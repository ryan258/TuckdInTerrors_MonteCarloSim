# Card truth and victory examples — October 18, 2026

**Current model/package:** 1.10.0. **Result:** one concrete rules defect corrected, representative behavior/base-cost examples for every design, and sixteen explicitly scoped victory examples. The full game goal remains open.

## What improved

Fluffstorm's printed bonus empowers the first Spirit **created by that spell**. Under 1.9, when a tapped Shadow Puppet replaced that creation with Memory, the engine could grant the ability to a Spirit already on the board. That provided an unsupported resource option and weakened the intended Spirit-versus-Memory tradeoff.

The corrected engine counts actual Spirits created in the current resolution context. Replaced creation contributes zero; only newly created Spirits can receive this empowerment. An existing valid empowerment is preserved. A later cast receives a fresh creation count. Normal Fluffstorm, including Storm copies, still empowers only one new Spirit when First Memory is in play.

The minimal declared position has two old Spirits, an unempowered board, First Memory in play and a tapped Shadow Puppet. Cast Fluffstorm with Storm zero. Both engines leave two Spirits and create one Memory. The old engine leaves one empowered Spirit; the corrected engine leaves **zero**. The two-Spirit control without Puppet still creates and empowers one new Spirit. Separate cases preserve an older valid empowerment, replace all Storm-created Spirits, prevent cross-cast credit and verify that human play offers no false Spirit-to-Memory payment.

Only `execute_effect` changes among engine methods. Its creation handlers record actual returned creation counts, and its empowerment handler caps the grant by that count. Policy methods, movement, payment, turn sequence, human-adapter bytes, card definitions and objective files are unchanged. The model/package identifier changes because saved replay must distinguish the corrected semantics.

## The example matrix

[Card and route examples](CARD_AND_ROUTE_EXAMPLES.md) lists all **31 designs** and **16 victory checks**, with declared positions, actions, expected transitions and scope. Literal base-cost tests actually play every design through the legal action/payment path. They do not just compare two copies of a cost constant. Stuffing's additional sacrifice and Cradle's mana/tap payments also have specific cases.

The route artifacts contain initial positions, action/effect traces and endings. **One** is a normal-opening, fully scripted human-choice session. **Fifteen** begin from controlled tabletop positions. No positive goal-progress counters are injected; counters accumulate through the described plays, movements and abilities. Explicit fixture resources, known decks, scripted dice and pre-positioned cards are not ordinary shuffled deals.

Loop's six-design alternative is particularly limited: its example begins with **30 fixture mana**, prepared discard, two Wisps and Memory Loop. The two-Wisp/Flashback chain plus later Memory Loop offers demonstrates six distinct hand returns, with no win at five. It does **not** establish a viable normal opening. The automatic turn-three primary and the rejected Keeper replacement recipe remain design counterevidence. This round does not hide that gap behind a green fixture.

The matrix also confirms that Nightlight and Last Thread currently share their effects. They are different IDs for diversity goals but do not yet provide different tactical roles. That is a design concern, not a claim that duplicate effects are categorically unfun. Memory Anchor's unsupported Threadbare note and the remaining optional/empty-target/replacement-order boundaries still need work.

## Verification and preservation

**105 unique focused checks passed:**

- The final card/route/core/recovery selection: **74 passed in 1.12 seconds**.
- The added literal paid-cost vector across all 31 designs: **31 passed in 0.16 seconds**.

The initial 43-case card run had five fixture mistakes and the actual Fluffstorm defect. The fixture corrections select the real activated-effect index rather than assuming index zero and use a scenario/round where Creep is active. The corrected old-engine receipt then shows **42 passes and only the intended Fluffstorm failure**. These receipts are retained. The source correction and subsequent focused cases pass. No full suite, browser render or human enjoyment session was run.

The updated engine was also compared against **all 1,300 previously saved Threadbare seeds** from model 1.9. **Every final-state hash matches**, preserving all **451 primary wins**, **757 alternative wins** and **92 losses**. The original inventory still has 28 losses. This uses previously consumed regression seeds, not a new independent rate sample; no higher win-rate claim follows. There are 1,300 valid new attempts in thirteen new experiment IDs, paired with the thirteen copied original controls. No diagnostics occurred in that regression.

Current Play recovery was checked through complete scripted primary/alternative sessions, export/restore, old-build protection and the actual in-memory HTTP handler. Human-adapter code is byte-identical to the 1.9 delivery. This does not replace actual browser, voice, screen-reader, fatigue or human-play acceptance.

## Runtime identity and recovery

- Current engine SHA-256: `c246dfc0c7436c34edb8faa3d3d532b3e44fe2656f6646c6c38fab337ad55218`.
- Frozen 1.9 engine SHA-256: `a08a7e849740dc415642ce98ecc4afc352620fcf028397339b8c605ffac697de`.
- Unchanged content SHA-256: `4a8e4f9bf3f0ef01537ce0ad06ba0845de35263ae43ed151271903e7e1a10f96`.
- Unchanged human-adapter SHA-256: `6fb80dac43696ee4e2dab70d5ff6e75e3c65a9dcdd88f0e34b7a9be1d2b39b54`.

Old experiment notebooks and human nights still require their original runtime. Matching sampled final states is not permission to edit stored engine hashes or versions. `before-runtime.tar.gz` preserves the actual 1.9 source, data and human adapter. `final-runtime.tar.gz` preserves 1.10. New Play nights use 1.10 automatically; old nights remain exportable.

The current regression notebook is:

```sh
python3 main.py serve --database results/studies/2026-10-18-card-conformance/threadbare-regression.sqlite3
```

The study folder contains `matrix.py`, the authored matrix, failing-before receipts, passing receipts, before/after counterexample traces, sixteen scoped route witnesses, copied controls, per-game current exports, the current notebook, source audit and archives. `regression.py` reproduces or verifies the existing cells against their frozen engine hashes. `audit.py` checks the source-method boundary, counterexample, artifact scopes and preservation summary.

The portable bundle is `results/studies/2026-10-18-card-conformance-round.zip`, with a SHA-256 manifest. `results/` is Git-ignored; include the ZIP explicitly in a handoff. Work remains local and uncommitted. No stage, commit, push, deployment, publication or game-completion acceptance is implied.
