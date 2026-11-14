# Threadbare: keeping Goodbye despite optional protection

**Date:** October 18, 2026. **Model/package:** 1.11.1. **Status:** the frozen candidate passed all per-seed simulation gates and 134 focused tests; adopted locally. No game rule or card/objective data changed in this round.

## Resume here

One more original loss, **76083**, now wins the alternative on **elapsed turn 8 / night round 8**. Earlier Theater and Beloved Friend work had already reduced the requested 32-loss inventory to 28. This pass reduces the current remainder from **28 to 27**. All 32 original entries, including the five cumulatively recovered entries, remain in the inventory with their successive outcomes and hashes.

Across 1,300 previously saved seeds, all **451 First Memory primary hashes** and all **757 alternative outcomes** are preserved. The only recovered loss is a development seed. Both fresh 100-seed blocks have identical outcomes and final-state hashes between control and candidate. This is a small observed recovery plus sampled preservation, not evidence of a higher population win rate or an optimal policy.

## The small tactical change

The earlier final-night policy already knows that Beloved Friend's protection is optional: it can decline protection while Last Goodbye sacrifices First Memory, returns it to hand and permits a legal Plushcaller replay. But the midgame reservation check still rejects every attached protector. That inconsistency can cause the player to spend Goodbye on Spirits before the finish is available.

The reservation check now tolerates an attached **Beloved Friend only**. Every other requirement stays intact: round four through the round before Nightfall; safe First Memory Plushcaller in play; exactly three counted reanimated designs; a fresh Toy design actually in discard; no Cuddles in hand or play; and a held Goodbye affordable under known future base mana and hand tax. An unknown attached protector still blocks the plan. Ordinary protection remains active outside the existing verified final-night finish. Opening play, discard priority, recurrence recognition and scoring/historical player behavior are unchanged.

Only `Game.threadbare_reserve_goodbye` changes at the engine-method AST level. The package/rules identifier advances for strict replay. The existing Loop opening draft and human adapter are preserved unchanged from the starting checkout; this study does not finalize that separate draft. Both arms use the identical current catalog. All 1,300 baseline Threadbare hashes were checked against the adopted 1.9 results, also preserved by the 1.10 correction, before comparing the new policy.

## Direct recovered witness

In **76083**, Beloved Friend is attached when the old player considers Goodbye in round seven. The new reservation prevents that premature cast. In round eight the player casts Goodbye at event **280**, selects First Memory at the finishing-route event **283**, and explicitly declines Beloved Friend protection at **287**. It then uses its ordinary free Toy play at **299** to replay First Memory Plushcaller, reanimates the fourth design, and records alternative victory at **308**.

First Memory has **one** reanimation at victory. Returning it through hand does not manufacture primary reanimation credit. This is a natural seeded game with normal resources. All 28 current original losses were inspected; 76083 is the only one in which the broadened reservation predicate becomes available under the unchanged safeguards. Three previous alternatives have changed final states but remain alternatives: **79086, 8773 and 97044**.

## Frozen paired study

The development probe used the existing thirteen saved 100-seed blocks. It found the one recovery and no lost win. The production candidate was then frozen before fresh discovery **122000–122099**. Confirmation **123000–123099** ran only after regression and discovery passed. No production source changed after that freeze.

Every block must have zero diagnostics, retain each primary's outcome and exact final-state hash, and retain each alternative as an alternative. Regression must also recover at least one current original loss. Aggregate gains cannot offset a failed seed. Each row below contains 100 paired seeds. P/A/L means primary / alternative / Nightfall loss.

| Block | Seeds | Frozen control P/A/L | Candidate P/A/L |
|---|---|---:|---:|
| regression-1 | 72000–72099 | 34 / 58 / 8 | 34 / 58 / 8 |
| regression-2 | 8100–8199 | 28 / 67 / 5 | 28 / 67 / 5 |
| regression-3 | 8200–8299 | 46 / 50 / 4 | 46 / 50 / 4 |
| regression-4 | 76000–76099 | 40 / 49 / 11 | 40 / 50 / 10 |
| regression-5 | 8300–8399 | 45 / 53 / 2 | 45 / 53 / 2 |
| regression-6 | 8400–8499 | 32 / 59 / 9 | 32 / 59 / 9 |
| regression-7 | 78000–78099 | 31 / 58 / 11 | 31 / 58 / 11 |
| regression-8 | 8500–8599 | 34 / 53 / 13 | 34 / 53 / 13 |
| regression-9 | 79000–79099 | 37 / 59 / 4 | 37 / 59 / 4 |
| regression-10 | 8600–8699 | 35 / 60 / 5 | 35 / 60 / 5 |
| regression-11 | 80000–80099 | 25 / 67 / 8 | 25 / 67 / 8 |
| regression-12 | 8700–8799 | 34 / 62 / 4 | 34 / 62 / 4 |
| regression-13 | 97000–97099 | 30 / 62 / 8 | 30 / 62 / 8 |
| discovery | 122000–122099 | 34 / 63 / 3 | 34 / 63 / 3 |
| confirmation | 123000–123099 | 32 / 62 / 6 | 32 / 62 / 6 |

The original four blocks change from **148 / 224 / 28** to **148 / 225 / 27**. The thirteen saved blocks change from **451 / 757 / 92** to **451 / 758 / 91**. Fresh discovery stays **34 / 63 / 3** and confirmation stays **32 / 62 / 6**; all 200 fresh state hashes match. The fresh sample demonstrates preservation only on those seeds, including no effective state change there. Zero observed regressions does not establish zero risk on future seeds or statistical noninferiority.

## Verification and limits

The stored study records **3,000 valid attempts in 30 experiment IDs**: 1,500 per arm. Across those pairs, all **517 primary hashes** and **882 previous alternative outcomes** are preserved. Development probes, compatibility runs and witnesses are separate, not extra independent samples. **98 witness replays** passed strict original-version/engine-hash and state-checksum validation under each actual runtime. Another **200 compatibility hashes** match across the other seven scenarios and Threadbare scoring/historical policies.

**134 focused tests passed in 0.68 seconds.** They cover retaining the card across a real turn boundary, legal completion with and without Theater, known future affordability, primary-engine exclusions, unknown/mixed protectors, ordinary protection, hidden-order/RNG independence, the natural recovery, prior route/final-night/reservation/payment/protection fixes, engine timing, and experiment persistence/replay/version rejection. Two earlier current-contract fixtures were updated: Beloved Friend now permits reservation, while unknown protection still blocks it. The exact command and result are retained with the bundle. No full suite was requested or run. No browser, device, human-enjoyment or game-completion acceptance is implied.

## Evidence and recovery

The local study is `results/studies/2026-10-18-threadbare-protected-reserve/`. `study-plan.json` freezes source/data hashes, seeds and gates; `study.py` stores experiments and per-seed decisions; `audit.py` checks strict replay, source boundaries, compatibility and the original inventory. `before-runtime.tar.gz` recovers the exact starting checkout runtime, including its pre-existing Loop draft. `final-runtime.tar.gz` preserves this candidate. Existing notebooks are not migrated; use their archived engine to replay them.

Open the candidate notebook locally with:

```sh
python3 main.py serve --database results/studies/2026-10-18-threadbare-protected-reserve/candidate.sqlite3
```

The ZIP includes the runtime archives, plans, complete results/databases, development traces/probe, inventories, witnesses, test receipts, report and SHA-256 manifest. Expanded runtimes and caches are omitted. `results/` is Git-ignored, so the ZIP must accompany a handoff explicitly. Work remains local and uncommitted; no staging, publication or external action is authorized by this evidence.

Candidate engine SHA-256: `b729a1032b38eb81d8e803fb7dfc0bdb907c2bc8b0470dd89f20234a3e071e69`.

Control engine SHA-256: `da6d3ac11b24dc0018e700b50bcb6572b4f5939178924f59bdc3dff9ba93b0b7`.
