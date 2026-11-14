# Threadbare: recovering the lost alternative-win seed

**Date:** October 18, 2026. **Current model/package:** 1.4.0. **Status:** narrow candidate B adopted locally. All game rules/content are unchanged.

## Resume here

Seed **72032** now wins the alternative on elapsed turn **6 / night round 5**, instead of losing after elapsed turn 9. All **34 First Memory wins** from the previous confirmation block retain their exact final-state hashes. All other previous wins stay wins. The 72000–72099 block changes from **34 primary / 53 alternative / 13 losses** to **34 / 54 / 12**, or 87 to 88 wins. This is a regression block used to develop the repair, not independent confirmation.

Across four paired 100-seed blocks, every one of the control's **148 primary-winning seeds** retains its exact final-state hash. Two new blocks pass the frozen practical gates: primary and total-win counts do not decline, with no diagnostics. This supports a narrow local repair; it does not establish a higher population win rate or prove that no untested primary line can be lost.

## What went wrong and what changed

The previous player correctly avoids putting First Memory under Flashback's exile restriction. In seed 72032, a free held Plushcaller first recovers the First Memory Plushcaller, whose entrance recovers Whispering Doll. At trace decision **31**, the remaining Flashback targets are Stitched Keeper (physical card 17) and Midnight Animator (20), both scored **13.2**. The AI tie stream chooses Animator. Neither player has a secured Cuddles plan at this point; the losing trace never commits to primary.

In the original losing line, Keeper is later cycled through hand and played from hand. Those entries do not count toward four reanimated designs. The game finishes with only Plushcaller, Whispering Doll and Animator counted. A diagnostic counterfactual changing only the tied turn-one action to Keeper recovered the alternative on turn six. Different choices consume environment randomness differently, so this is evidence of a legal recovering line, not proof that every later event is caused by one strategic advantage.

Current tactical gives fresh Keeper Flashback **+0.01** only when all of these conditions hold:

- The current Threadbare route is alternative.
- Neither Keeper nor Animator has yet been counted as a reanimated design.
- A legal Animator Flashback is also offered at the same original score.

Keeper's activated ability supplies deterministic Memory, while Animator has compulsory random effects. This is a small equal-score preference based on visible legal options. It does not look at the seed, deck order, future draws or RNG state. It does not change initial setup, reanimation targets, primary recognition, costs, Nightfall, victory priority or Flashback legality. It does not claim Keeper is universally superior.

The recovered trace chooses Keeper at decision 31, scoring it 13.21 versus Animator's 13.2. Keeper is correctly marked for exile by Flashback and counts as a new reanimated design. A later Plushcaller entrance recovers Animator at **choice 179**; **outcome 185** records the fourth design and alternative victory. First Memory remains at one reanimation. This is a natural legal-game witness, with no manufactured resources.

## Rejected broader candidate

Candidate A applied the Keeper preference against all tied fallback plays. It also recovered 72032 and retained the original 34 primaries. On new development seeds **8100–8199**, however, seed **8170** changed from a turn-four primary win to a turn-three alternative win. Total success stayed 92/100, but primary wins fell from 28 to 27, failing the declared zero-primary-decline gate. It was not confirmed or adopted.

Both paired traces, the rejected source archive, experiment exports and failed gate remain in `results/studies/2026-10-18-threadbare-seed-recovery/`. Candidate B narrows the preference to the actual Keeper/Animator competition. It preserves seed 8170's exact previous state hash. Seeds 8100–8199 are subsequently labeled prior-development regression, never fresh confirmation. Candidate B uses **8200–8299** for new discovery, then **76000–76099** for untouched confirmation; no tuning followed confirmation.

## Paired results

Each row contains 100 valid games under the same content. Controls run from the exact frozen 1.3 source, with their real version/hash in a separate database; candidates run under 1.4. A new permanent historical player profile was unnecessary.

| Block | Player | Primary / alternative / loss | Total wins | Mean winning turns | Mean actions |
|---|---|---:|---:|---:|---:|
| regression | Frozen 1.3 | 34 / 53 / 13 | 87 | 4.08 | 21.44 |
| regression | Current 1.4 | 34 / 54 / 12 | 88 | 4.10 | 21.23 |
| prior-discovery | Frozen 1.3 | 28 / 64 / 8 | 92 | 4.07 | 20.32 |
| prior-discovery | Current 1.4 | 28 / 64 / 8 | 92 | 4.07 | 20.32 |
| discovery | Frozen 1.3 | 46 / 46 / 8 | 92 | 3.96 | 18.40 |
| discovery | Current 1.4 | 46 / 46 / 8 | 92 | 3.96 | 18.31 |
| confirmation | Frozen 1.3 | 40 / 48 / 12 | 88 | 4.17 | 21.74 |
| confirmation | Current 1.4 | 40 / 48 / 12 | 88 | 4.17 | 21.73 |

The original regression block's transitions are **34 primary → primary, 53 alternative → alternative, 12 loss → loss, one loss → alternative**. Compared with the older alternative-focused 1.2 player, all 83 of its winning seeds now remain wins in this block, restoring the one missing seed from the preceding study.

In both new blocks, every paired outcome is unchanged. The repair actually changes final states on discovery seed **8246** and confirmation seeds **76044, 76058**; all three retain alternative victories with the same winning turn. The new blocks therefore include exercised behavior, rather than only seeds where the new condition is absent. All 46 discovery and 40 confirmation primary hashes match the frozen control exactly. The effect is narrow: only four of candidate B's 400 paired final states differ, including 72032.

The fresh-block gate required at least as many primary and total wins as 1.3, and zero diagnostics. Regression additionally required recovering 72032 as an alternative win and losing no existing primary or total-win seeds. All passed. These are pragmatic prototype gates, not statistical noninferiority tests. The confirmation block has no discordant outcomes, so zero empirical paired variance does not imply zero uncertainty. The +1 point gain on the known regression block is development evidence and must not be presented as an independent rate improvement.

## Verification and evidence

- **41 focused tests passed in 0.29 seconds**, covering the fresh equal-score fallback, unavailable/counting/unequal-score exclusions, immediate primary priority, secured recurrence, hidden-state boundaries, natural seeds 72032 and 8170, existing route/timing/tax rules, outside-Threadbare behavior, legal actions, persistence/replay and old-engine rejection. No full suite was run.
- AST comparison finds **only `Game.tactical_score` changed** in the engine; all other methods, including the primary route calculation and preserved tactical controls, match 1.3. Catalog remains 31 designs, 40 copies and eight objectives. The model/package identifier changes only to distinguish the new player's replay identity.
- The frozen 1.3 control reproduced all 100 original 72000–72099 state hashes. All 148 primary final-state hashes across candidate B's four blocks match. Ten exported paired audit replays cover every changed-state seed plus 8170, with checksums verified under their actual runtimes.
- The two candidates contain **12 experiments / 1,200 attempted games**, all valid: A has four 100-game cells; B has eight. Repeated controls and regression blocks are not independent samples, and these attempts are not pooled into one precision estimate. Targeted tests and diagnostic/audit replays are separate from that experiment count.
- Edited source/documentation whitespace checks pass. A whole-tree `git diff --check` still reports inherited CRLF/trailing-whitespace findings in unrelated files, including historical completion notes, the retired PowerShell generator and `data/objectives.json`; those were preserved.
- No browser, human-play, enjoyment, accessibility-device, installed-package or optimal-strategy acceptance is claimed. Scoring remains the default. Work remains local and uncommitted, with no staging, push, deployment or publication.

### Identity and recovery

Current engine SHA-256: `b7900527cb383f0c86e666bbc89dd7e403760f26ea0129eacf7d843a1e9a69cc`.

Frozen 1.3 engine SHA-256: `07c5cccec8931d3a9c45099d43ae0ef2c268ac1df832e2b2b7529c386dfced7c`.

Unchanged content SHA-256: `dd191d0570f5a5b14c042da89c9160ce43041382ff611d11bbab8e56b5b11e86`.

The current notebook is `results/studies/2026-10-18-threadbare-seed-recovery-b/candidate.sqlite3`. Use the current runtime for candidate replay; the control database requires its extracted `control-runtime`, recoverable from `before-runtime.tar.gz`. Candidate A requires its own `evaluated-runtime.tar.gz`. Earlier study manifests were not edited or bypassed.

To open the current candidate notebook from this checkout:

```sh
python3 main.py serve --database results/studies/2026-10-18-threadbare-seed-recovery-b/candidate.sqlite3
```

The adjacent `study.py` enforces frozen source hashes and saves stage decisions. `audit.py` replays changed states under each runtime. `targeted-tests-final.txt` preserves the focused test receipt. `evidence-manifest.json` inventories the evidence and `final-runtime.tar.gz` preserves the adopted source. The ZIP includes both candidates and the report; `results/` is Git-ignored and needs explicit inclusion in any handoff. The next optimization should begin with a new question and untouched seeds, keeping 1.4 as its control.
