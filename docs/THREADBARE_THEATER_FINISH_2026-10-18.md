# Threadbare: keeping Theater from interrupting a finish

**Date:** October 18, 2026. **Current model/package:** 1.7.0. **Status:** the frozen Theater/Goodbye candidate passed the declared gates and is adopted locally. All game rules/content are unchanged.

## Resume here

Current tactical can plan the existing Goodbye/Plushcaller finish with **Theater in play**, because Theater's return-to-deck payment is optional. It declines only the payment that would interrupt a verified final-night Goodbye return. Ordinary Theater payments remain unchanged.

The change recovers **one of the previous 32 losses**, seed **8294**, leaving **31** in that original set. Nine other development losses also become alternatives. Across eleven paired 100-seed blocks, **all 1,003 previous winning seeds remain wins**, including exact final-state hashes for **all 387 primary wins**.

**Both fresh blocks have unchanged outcomes and no extra recoveries.** The benefit is observed on development seeds; the new blocks supply sampled preservation evidence, not proof of a higher population win rate or risk-free play on every seed.

## The obstacle and the scoped change

The previous player conservatively rejected a Goodbye finish whenever Theater was in play. Paying Theater's optional one mana moves the sacrificed Toy from discard to the top of the deck. Goodbye's later First Memory return-to-hand check then cannot return it from discard, breaking the intended replay. A global refusal to use Theater had already lost alternative wins in an earlier round, so that broad change remains rejected.

The new player handles exactly this interaction:

1. The existing final-night finish checks must pass: safe First Memory Plushcaller, one missing design actually available in discard, no secured primary route, no attached protector, and an affordable replay after the spell.
2. Goodbye selects First Memory and its departure prevention is declined as before.
3. During the resulting Theater choice, the player verifies the choice identity, that the sacrificed card is First Memory, that Goodbye is still resolving, and that the same finish is still affordable with First Memory now in discard.
4. It declines Theater's payment, leaving First Memory in discard for Goodbye's printed return to hand.
5. An ordinary legal replay supplies the fourth design and wins the alternative.

The existing midgame reservation can also keep Goodbye with Theater present. It uses the same prior body, target, visible-Cuddles and known-cost safeguards. Opening play, discard priority and primary-route recognition are unchanged. Attached protectors still block the line.

The generic optional-choice call now passes its public effect context, choice identity and source to `yes`. The underlying cost/affordability, mana spending, movement, trigger and outcome logic is unchanged. The policy does not read hidden deck order, future draws or RNG state. First Memory's return through hand still adds **no** reanimation credit.

## Which recoveries demonstrate which mechanism

The ten recovered development seeds are **8294, 8380, 8395, 8443, 78019, 78044, 8547, 8563, 79001 and 79036**. `rescue-mechanisms.json` labels the observed mechanism for each.

- **Nine directly exercise the payment exception.** They finish in night round eight, and their traces record the explicit Theater refusal before the alternative win. For example, **8395** declines Theater at event **236** and records alternative victory at **255**, elapsed turn 8 / night round 8. **79001** declines at **305** and wins at **324**, elapsed turn 9 / night round 8.
- **8294 is the original-loss recovery and follows an indirect sequence.** At round-four decision **136**, the newly allowed reservation changes Goodbye's score from 0 to −400 while the selected free Toy initially stays the same. At action **171**, the old player casts Goodbye and the new player passes, retaining it. Subsequent choices/random-event consumption diverge. The new player later redraws the other Plushcaller and its normal entrance reanimates Cow as the fourth design, winning at **outcome 368**, elapsed turn **9 / night round 7**. No Theater-refusal event occurs in this game. Its recovery must not be described as direct proof of the final-night payment exception.

These are natural seeded games with ordinary resources. Divergent decisions can consume randomness differently; a recovered seed is a real observed legal win, not a guarantee that every later event follows from a universally superior choice. The original 32-loss inventory retains before/after outcomes, counters and hashes. Thirty-one remain losses.

## Frozen study and per-seed gates

Nine earlier blocks were used for the developer probe and are regression evidence. The candidate was frozen before discovery **8600–8699**. Only after regression and discovery passed was untouched confirmation **80000–80099** run. No tuning followed confirmation.

The fixed gates require every prior primary-winning seed to remain primary, every other winning seed to remain a win, zero diagnostics, and at least one recovered loss from the original set. Every block passed. Aggregate gains cannot offset a failed seed under these gates.

P/A/L means primary wins / alternative wins / Nightfall losses. Each row has 100 paired seeds with identical content.

| Block | Seeds | Frozen 1.6 P/A/L | Current 1.7 P/A/L |
|---|---|---:|---:|
| regression-1 | 72000–72099 | 34 / 56 / 10 | 34 / 56 / 10 |
| regression-2 | 8100–8199 | 28 / 66 / 6 | 28 / 66 / 6 |
| regression-3 | 8200–8299 | 46 / 49 / 5 | 46 / 50 / 4 |
| regression-4 | 76000–76099 | 40 / 49 / 11 | 40 / 49 / 11 |
| regression-5 | 8300–8399 | 45 / 51 / 4 | 45 / 53 / 2 |
| regression-6 | 8400–8499 | 32 / 57 / 11 | 32 / 58 / 10 |
| regression-7 | 78000–78099 | 31 / 55 / 14 | 31 / 57 / 12 |
| regression-8 | 8500–8599 | 34 / 51 / 15 | 34 / 53 / 13 |
| regression-9 | 79000–79099 | 37 / 57 / 6 | 37 / 59 / 4 |
| discovery | 8600–8699 | 35 / 59 / 6 | 35 / 59 / 6 |
| confirmation | 80000–80099 | 25 / 66 / 9 | 25 / 66 / 9 |

The original four blocks change from **148 primary / 220 alternative / 32 losses** to **148 / 221 / 31**. Across all eleven blocks, ten losses become alternatives; no previous win is lost and no primary changes route. Totals are descriptive bookkeeping, not a pooled independent rate estimate.

New discovery remains **35 / 59 / 6** and confirmation remains **25 / 66 / 9**. Discovery seed **8656** has a changed final state with its outcome retained. All 100 confirmation final-state hashes match the control; there is no effective state change or recovery demonstrated there. Zero observed discordant fresh outcomes does not establish zero uncertainty or formal noninferiority.

## Verification and provenance

**94 focused tests passed in 0.46 seconds.** New tests complete the finish through Theater using real free/paid replay actions, verify the mana is not spent, and check that ordinary Theater sacrifices still pay. Wrong choice identities, other sacrificed Toys, earlier rounds, insufficient replay mana, secured primary routes and preserved-player contexts keep their original payment behavior. Hidden-state boundaries, midgame reservation with Theater and natural recoveries are covered. Two old blanket-Theater-block fixture cases were replaced with the new positive and scoped-negative coverage. Existing route, final-night, reservation, Choir/Loop, tax, legal-action, persistence and old-engine checks remain targeted. No full suite was run.

Source audit finds four changed existing methods: `yes`, `threadbare_goodbye_finish`, `threadbare_reserve_goodbye`, and `execute_effect`. There are no new engine methods. After normalizing only the added public context argument on the optional-choice call, the entire `execute_effect` AST matches 1.6: effect mechanics, payment enforcement and movement are unchanged. All other engine methods match. Catalog remains **31 designs / 40 copies / eight objectives**, with unchanged content hash.

The study reuses **900 original 1.6 control results/manifests** and records **1,300 valid new attempts**: 1,100 candidate games and 200 new controls, in 13 new experiment IDs. There are 22 represented IDs including nine reused controls. The developer probe and audit replays are separate from those attempts and are not extra independent samples. **100 individual witness replays** were checksum-verified under their actual frozen/current runtimes. All 387 primary hashes match.

Scoring stays the default, and no new permanent player profile was added. Model/package 1.7.0 distinguishes changed decisions for replay. Work remains local and uncommitted, with no staging, push, deployment or publication. No human-play, enjoyment, browser, accessibility-device, print, installed-package or optimal-strategy acceptance is claimed. Untested future seeds may still expose a tradeoff, including a currently unrecognized later primary opportunity. Unrelated working-tree changes and inherited whitespace findings remain preserved.

## Identity and recovery

Current engine SHA-256: `739a3aa3265572d7653170e6231157ea4d168ee7099cd63de3a9b06405c8bb38`.

Frozen 1.6 engine SHA-256: `028dcefddd282f1734c319bab663865150cd3435c5b2ef07031523ac05b79175`.

Unchanged content SHA-256: `dd191d0570f5a5b14c042da89c9160ce43041382ff611d11bbab8e56b5b11e86`.

The current notebook is `results/studies/2026-10-18-threadbare-theater-finish/candidate.sqlite3`:

```sh
python3 main.py serve --database results/studies/2026-10-18-threadbare-theater-finish/candidate.sqlite3
```

`study.py` checks frozen hashes and per-seed gates. `audit.py` verifies witnesses, primary hashes and effect-mechanics equivalence. `before-runtime.tar.gz` recovers the exact control in `control-runtime`; `final-runtime.tar.gz` preserves the adopted source. `probe.py` explicitly loads the frozen control when extracted and labels the developer counterfactual. Old notebooks require their original runtime. Stored hashes/manifests were not migrated or bypassed.

The ZIP contains plans, comparisons, per-game exports, databases, probe results, original-loss inventory, mechanism labels, witnesses, tests, source archives and this report. Expanded runtimes/caches are omitted because archives recover them. `evidence-manifest.json` hashes included files. `results/` is Git-ignored, so include the ZIP explicitly in a handoff. All tested seeds are now consumed for later tuning; keep 1.7 as the next control.
