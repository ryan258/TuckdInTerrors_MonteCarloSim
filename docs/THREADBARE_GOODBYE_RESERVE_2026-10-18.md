# Threadbare: keeping a useful midgame finishing card

**Date:** October 18, 2026. **Current model/package:** 1.6.0. **Status:** the frozen cast-deferral candidate passed the declared preservation gates and is adopted locally. All game rules/content are unchanged.

## Resume here

The current player can **defer a held Last Goodbye cast during rounds four through seven**, keeping it available for the existing final-night Plushcaller replay finish when the necessary body and fresh discard target are already visible. Opening turns, discard choices, Theater payments, primary recognition and the actual final-night finish remain unchanged.

This recovers **two of the previous 34 losses**, seeds **72080 and 8278**, leaving **32** in that original set. A broader development seed, **8368**, also becomes an alternative win. All **815 prior winning seeds** across nine 100-seed blocks remain wins. All **327 primary-winning seeds retain their exact final-state hashes**.

**Neither new 100-seed block gains a win.** Discovery and untouched confirmation preserve every previous outcome. This is a targeted development-seed repair with fresh non-regression evidence; a broader win-rate gain is not established. Zero observed regressions cannot guarantee zero risk on untested seeds.

## Diagnosis and the small change

The 34 original losses were taken from the first four 1.5 blocks and retain their individual hashes/counters in `original-34-loss-inventory.json`. Each has one First Memory reanimation and three reanimated designs. The existing final-night sequence is legal: Last Goodbye can return First Memory Plushcaller to hand, then a replay can reanimate the missing fourth design. Some losing games spend the spell earlier as a generic sacrifice/resource play, leaving no Last Goodbye for that finish.

The new reservation requires:

- Night round **4 or later, strictly before Nightfall**.
- A safe First Memory Plushcaller in play, not exile-marked.
- Exactly one design left for the alternative, with a fresh Toy design actually in discard.
- No Cuddles visible in hand or play, even if it is currently unaffordable. This avoids prioritizing a fallback over a visible recurrence possibility.
- No Theater or attached protector that could interrupt the intended later return.
- A held Last Goodbye whose current cost plus normal remaining hand taxes fits Nightfall's base mana.

Only that held cast gets a score reduction. Its legality is unchanged. The player re-evaluates the public state and cost each time. The estimate does not read hidden deck order or future RNG, does not invent extra mana, and does not promise a guaranteed future finish: extra turns, later taxes, protection, draws and mandatory discards can change the line. The final-night player still checks actual replay resources before using its existing finish.

Discard priority is deliberately unchanged. The player may still discard the spell under its existing choices. The earlier probe that protected its hand slot lost a previous alternative win; reserving cast timing alone is the adopted change.

## Rejected development probes remain visible

All seven old blocks were used for development. They are not fresh confirmation. The diagnosis folder retains each script/result list and paired witnesses for material failures:

| Probe | Observed result | Disposition |
|---|---|---|
| Allow Goodbye through Theater by declining its optional payment | Recovers 8395 and 8443, neither in the original 34 | Useful adjacent opportunity, not adopted in this round |
| Broadly decline Theater's payment for relevant sacrificed Toys | Recovers losses but loses existing alternative wins, including 72051 | Rejected |
| Restrict that payment change to final night | No outcome changes | Not adopted |
| Defer Goodbye and protect its discard slot | Recovers losses but converts primary 76082 and loses alternative 8414 | Rejected |
| Protect the discard slot alone | Loses 8414, with no loss recovery | Rejected |
| Defer casts from opening turns | Recovers 72080, 8278 and 8368, but converts primary 76082 to alternative | Rejected |
| Wait for an actually applied Creep before deferring | No outcome changes; relevant Creep applications had been skipped | Not adopted |
| Defer casts from round four, preserving discard behavior | Recovers 72080, 8278 and 8368, with every known win/primary preserved | Frozen for formal study |

The opening-turn probe changes a tied legal-action pool before any intended later finish. Changes in tie selection can alter later policy/random-event streams. Its loss of a primary is treated as a real regression, even when a broad strategic story would call the earlier spell unproductive. The round-four boundary gives opening play room to resolve and matches the model's normal start of accumulating hand taxes; it is a heuristic, not an optimal-play theorem.

The frozen candidate was selected before discovery **8500–8599**. After regression and discovery gates passed, untouched confirmation **79000–79099** was run. No tuning followed confirmation.

## Paired results

Each row contains 100 paired seeds under identical game content. P/A/L means primary wins / alternative wins / Nightfall losses. The first seven blocks are development/regression evidence; the last two are new discovery and untouched confirmation.

| Block | Seeds | Frozen 1.5 P/A/L | Current 1.6 P/A/L |
|---|---|---:|---:|
| regression-1 | 72000–72099 | 34 / 55 / 11 | 34 / 56 / 10 |
| regression-2 | 8100–8199 | 28 / 66 / 6 | 28 / 66 / 6 |
| regression-3 | 8200–8299 | 46 / 48 / 6 | 46 / 49 / 5 |
| regression-4 | 76000–76099 | 40 / 49 / 11 | 40 / 49 / 11 |
| regression-5 | 8300–8399 | 45 / 50 / 5 | 45 / 51 / 4 |
| regression-6 | 8400–8499 | 32 / 57 / 11 | 32 / 57 / 11 |
| regression-7 | 78000–78099 | 31 / 55 / 14 | 31 / 55 / 14 |
| discovery | 8500–8599 | 34 / 51 / 15 | 34 / 51 / 15 |
| confirmation | 79000–79099 | 37 / 57 / 6 | 37 / 57 / 6 |

The original four blocks move from **148 primary / 218 alternative / 34 losses** to **148 / 220 / 32**. Across all nine blocks, three losses become alternatives, with no primary-to-alternative conversion and no winning seed becoming a loss. These totals are descriptive bookkeeping, not one pooled independent rate estimate.

Discovery remains **34 / 51 / 15**. Confirmation remains **37 / 57 / 6**. Six fresh seeds have changed final states—8547, 8551, 8570, 8596, 79001 and 79089—so new blocks exercise the changed behavior. Their outcomes stay unchanged. With no discordant fresh outcomes, zero empirical paired variance does not imply zero uncertainty; the experiment does not establish a higher population success rate or formal noninferiority.

The declared gates require every prior primary-winning seed to remain primary, every other winning seed to remain a win, zero diagnostics, and at least one recovery in the original loss set. All passed. Fresh blocks did not require a positive gain; their observed zero gain is reported explicitly.

## Natural witnesses and verification

- **72080:** the first deferred-cast decision is trace event **147**, night round 4. The existing final-night finish wins the alternative at **outcome 336**, elapsed turn **9 / night round 8**. The extra elapsed turn is earned in the game.
- **8278:** first deferral **93**, round 4; alternative outcome **285**, elapsed turn **8 / round 8**.
- **8368:** first deferral **160**, round 4; alternative outcome **309**, turn **8 / round 8**. This is a broader development recovery, not one of the original 34.
- **76082** remains a primary with its exact prior hash; **8414** remains an alternative. These cover regressions exposed by the broader probes. Previous repaired seeds, including 72032 and the final-night recoveries, remain wins under the paired gates.

All witnesses are natural seeded games with ordinary resources. Returning Plushcaller through hand still adds no First Memory reanimation credit. Trace decision alternatives expose the changed cast score; final outcome events establish the observed victories.

**80 focused tests passed in 0.74 seconds.** New checks cover legal-action preservation, reservation scope, visible Cuddles, affordability/tax boundaries, unchanged discard priority, Nightfall release, hidden-state independence, natural rescues and rejected-probe regressions. Existing recurrence, final-night replay, Choir/Loop, tax, legal-action, persistence and old-engine checks remain in the targeted selection. No full suite was run.

The source audit finds **only `Game.tactical_score` changed**, plus the new `threadbare_reserve_goodbye` helper. Every other existing engine method, including targeting, prevention, Theater choices, recurrence recognition and game mechanics, matches 1.5. Catalog validation remains 31 designs / 40 copies / eight objectives; content hash is unchanged.

The study reuses **700 original 1.5 control results/manifests** and adds **1,100 recorded valid attempts**: 900 candidate games and 200 new control games, in 11 new experiment IDs. There are 18 represented experiment IDs when the seven reused controls are included. Development probes and audit replays are separate and not treated as extra independent samples. **96 witness replays** were checksum-verified under the actual frozen/current runtimes; all 327 primary hashes match.

Scoring remains the default; no permanent player option was added. Work stays local and uncommitted, without staging, push, deployment or publication. No human-play, enjoyment, browser, accessibility-device, installed-package, print or optimal-strategy acceptance is claimed. Unrelated working-tree changes and inherited whitespace findings remain preserved.

## Identity and recovery

Current engine SHA-256: `028dcefddd282f1734c319bab663865150cd3435c5b2ef07031523ac05b79175`.

Frozen 1.5 engine SHA-256: `bf79519129d021be61841add8356a49a8786639b41246d1bc5e0e71281aabd25`.

Unchanged content SHA-256: `dd191d0570f5a5b14c042da89c9160ce43041382ff611d11bbab8e56b5b11e86`.

The current candidate notebook is `results/studies/2026-10-18-threadbare-goodbye-reserve/candidate.sqlite3`:

```sh
python3 main.py serve --database results/studies/2026-10-18-threadbare-goodbye-reserve/candidate.sqlite3
```

`study.py` checks frozen source hashes and per-seed gates. `audit.py` checks witnesses and primary hashes. `before-runtime.tar.gz` recovers the exact control in `control-runtime`; `final-runtime.tar.gz` preserves the adopted source. Old notebooks require their original runtime, and no stored manifest hashes were changed. The probe scripts explicitly load the frozen control runtime and are labeled developer counterfactuals rather than registered-policy experiments.

The ZIP includes the study, diagnosis scripts/results, paired rejected-probe witnesses, original-loss inventory, databases, plans, comparisons, test receipt, source archives and this report. Expanded runtimes/caches are omitted because archives recover them. `evidence-manifest.json` hashes included files. Since `results/` is Git-ignored, include the ZIP explicitly in a handoff. All tested seed blocks are consumed for any later tuning; use 1.6 as the next control.
