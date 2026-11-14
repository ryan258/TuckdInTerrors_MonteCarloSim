# Last Thread: recovery instead of a duplicate sacrifice reward

**Date:** October 18, 2026. **Current prototype:** model 1.12.0, retained locally for playtesting. This changes one card's role, not the eight objective definitions. Actual preference, fun and accessibility acceptance remain open.

## The intended choice

Nightlight and Last Thread previously had identical one-mana effects: draw one, then reward every Toy sacrifice this turn with a Spirit, or Memory for First Memory. Different names counted toward diversity goals without supplying different tactical jobs.

**Nightlight stays unchanged. Last Thread now reads:** “Draw a card. You may return your First Memory from your discard pile to your hand.” Its cost remains one and its deck quantity remains one. It creates no temporary sacrifice reward or generic token bonus. There is no automatic free play. Recovering through hand is not a reanimation; an ordinary later play still pays mana or uses the available free Toy play.

The roles are now different in explicit positions. With First Memory in play and a Toy sacrifice planned, Nightlight can produce the needed Spirit or Memory while Last Thread only draws. With First Memory stranded in discard, Last Thread recovers it cheaply while Nightlight cannot. A player can decline Last Thread's return to preserve a reanimation target. In Loop, recovering a new First Memory design can count toward hand recovery and produces its normal scenario Memory; repeating an already counted design does not add diversity.

No new effect primitive or human interface was needed. The card uses the existing draw, First Memory condition, optional yes/no and zone-return effects. The human prompt explains that First Memory may be left in discard for a reanimation plan. The human adapter source and thirty other card dictionaries remain unchanged. All eight objective bytes are unchanged.

Current tactical has one new scoped choice safeguard: decline this exact Last Thread return while it recognizes a secured Threadbare primary recurrence line, with the actual resolving Last Thread and First Memory still discarded. The effects/payments/movement handlers and other decisions are unchanged. The old `yes` method AST is restored exactly by removing this new guard. The controlled paid-action example exercises the refusal; none of the selected natural study witnesses exercises it, so no observed win-rate improvement is attributed to that cue.

## Frozen screen and confirmation

The plan was written before running. The screen uses seeds **132000–132019**, two purposeful policies and all eight scenarios: 320 paired games, 640 valid attempts. No outcome changes occur. Different final states appear where the changed card matters; unchanged win counts alone are not treated as evidence of no effect.

The candidate was frozen before confirmation **133000–133049**. Each of sixteen cells has 50 paired seeds, making 800 pairs / 1,600 attempts. No source or catalog tuning follows confirmation. P/A/L/D means primary / alternative / Nightfall loss / turn-budget diagnostic. Diagnostics are not losses and are excluded from win-rate denominators.

| Scenario | Player | Control 1.11.1 P/A/L/D | Candidate 1.12.0 P/A/L/D |
|---|---|---:|---:|
| OBJ01 | scoring | 36 / 2 / 12 / 0 | 35 / 2 / 13 / 0 |
| OBJ01 | tactical | 33 / 1 / 16 / 0 | 33 / 1 / 16 / 0 |
| OBJ02 | scoring | 0 / 33 / 17 / 0 | 0 / 33 / 17 / 0 |
| OBJ02 | tactical | 1 / 34 / 15 / 0 | 1 / 34 / 15 / 0 |
| OBJ03 | scoring | 25 / 19 / 6 / 0 | 25 / 19 / 6 / 0 |
| OBJ03 | tactical | 24 / 23 / 3 / 0 | 24 / 23 / 3 / 0 |
| OBJ04 | scoring | 16 / 7 / 27 / 0 | 16 / 7 / 27 / 0 |
| OBJ04 | tactical | 24 / 5 / 21 / 0 | 24 / 5 / 21 / 0 |
| OBJ05 | scoring | 0 / 47 / 3 / 0 | 0 / 47 / 3 / 0 |
| OBJ05 | tactical | 16 / 32 / 2 / 0 | 16 / 32 / 2 / 0 |
| OBJ06 | scoring | 23 / 22 / 5 / 0 | 23 / 22 / 5 / 0 |
| OBJ06 | tactical | 15 / 29 / 6 / 0 | 15 / 30 / 5 / 0 |
| OBJ07 | scoring | 5 / 43 / 0 / 2 | 5 / 43 / 0 / 2 |
| OBJ07 | tactical | 12 / 36 / 0 / 2 | 12 / 36 / 0 / 2 |
| OBJ08 | scoring | 29 / 14 / 7 / 0 | 29 / 14 / 7 / 0 |
| OBJ08 | tactical | 32 / 13 / 5 / 0 | 32 / 13 / 5 / 0 |

There are exactly two changed victory outcomes in confirmation: First Night scoring **133032 primary → loss**, and Choirbox tactical **133008 loss → alternative**. These are different policy/scenario cells. They are not pooled into a claim of net benefit, statistical equivalence, or improved overall difficulty.

The First Night trace explains the cost: the old duplicated reward supplied the third Spirit during a Cuddles sacrifice chain. The new Last Thread has no discard target in that position; its draw is unchanged but it cannot supply that Spirit, and scoring ends with two. That is the intended resource/recovery distinction, with a real observed downside. Nightlight retains the former resource role.

The Choirbox trace records an actual Last Thread First Memory return in round one. Subsequent actions/draws diverge; the candidate reaches eight lifetime non-Toy designs in round four, while the control ends with seven at Nightfall. This is one legal recovered sequence, not proof that the return universally causes a better outcome. Selected replay files and event IDs are retained.

## The diagnostic review and evaluator correction

The written gate was **no new diagnostic**. The initial evaluator mistakenly required every game to be valid, so its first confirmation decision failed. That result and evaluator are preserved as `confirmation-initial-decision.json` and `initial-evaluator.py`. `evaluation-correction.json` explains the mismatch. Only the evaluation code was corrected to the predeclared gate; source, card, seeds and game results were not changed or rerun to seek a better result.

Infinity produces four diagnostic pairs in both arms: scoring **133004, 133016**, tactical **133004, 133015**. All reach the 100-turn safety budget. Three final hashes are identical; tactical 133015 changes state but has the same diagnostic outcome. There are no new diagnostic seeds or statuses. This passes the stated no-new-diagnostic comparison but does not resolve Infinity's existing failure to end. Its balance interpretation is withheld pending investigation of these traces.

Across the two formal stages there are **64 experiment IDs / 2,240 attempts: 2,232 valid and eight diagnostic attempts**. The eight diagnostics represent four paired cases. Do not describe this as 2,240 independent observations or a clean all-valid campaign.

## Regression, exploit and human-interface examples

A separate consumed-seed Threadbare regression compares 1,500 previously saved games. All **517 primary outcomes** and **883 alternative outcomes** are preserved. **515 of the 517 primary final hashes** match; seeds **8595 and 8741** change final state while remaining primary wins. One prior loss, **122098**, becomes an alternative. The original loss inventory remains at 27: 122098 is outside that inventory. These are regression/development observations, not new confirmation or a universal game-design win-preservation guarantee. The earlier helper initially asserted identical primary hashes as though this were only a policy repair; that assumption was corrected to distinguish outcomes from state equality, with the full paired rows retained.

The previously defined mostly-pass Loop routine is compared on consumed seeds **111000–111099**. Both versions lose all 100 and retain identical hashes. It casts no spells, so this is a narrow check that the redesign did not alter that automatic fallback. It does not rule out other repetitive strategies.

Ordinary Threadbare **seed 2** reaches the new optional Last Thread prompt in turn four. Two automated interface branches cold-reopen that pending choice, restore its export, then accept or decline. Accept puts the remembered physical card in hand; decline leaves it in discard. Both preserve zero First Memory reanimations. Each branch restores its next pending request/public zones exactly, then passes to a natural Nightfall ending whose final hash also restores exactly. These are scripted interface/recovery witnesses, not human feedback or winning strategies. An initial witness helper incorrectly requested a finished-game hash while still paused; only the helper was corrected, with production source unchanged.

## Verification and recovery

The source audit finds only `Game.yes` changed. Thirty other cards and all objectives match the control. Storm bans Last Thread and retains **140 sampled final hashes** across both stages/policies. **311 selected witness replays** verify strict original runtime/version and final hashes, covering all changed final states, outcome changes, diagnostics and representative endings. Fifteen selected current witnesses exercise the new return; this is not a card-exposure rate or causal estimate.

**74 focused checks passed in 1.36 seconds.** They cover the literal one-mana cost, each card's useful role, accept/decline, physical identity, unavailable zones, actual later free play, absence of reanimation credit, Loop diversity, exact tactical scope, hidden-order/RNG boundaries, saved choices, previous optional protection, persistence/version protection and historical catalogs. All sixteen current route examples and two explicit legacy Loop cases were exported under the current runtime. The exact targeted command/result is retained with the bundle; no full suite or browser/device acceptance is claimed.

The study is `results/studies/2026-10-18-last-thread-role/`. Plans and full results are separate from the evaluation correction. The exact 1.11.1 control is in `before-runtime.tar.gz`; `final-runtime.tar.gz` preserves 1.12.0. Both stores retain their own versions and content. Historical catalogs now freeze their entire original card/objective set, so old Loop fixtures cannot silently inherit the new Last Thread.

The portable `2026-10-18-last-thread-role-round.zip` includes the runtimes, plans, databases, initial failed evaluation, reviewed decision, full regression pairs/baselines, diagnostic/outcome witnesses, optional-choice exports, test receipt and SHA-256 manifest. Expanded runtimes/caches are omitted. No stored hashes are migrated. No staging, commit, publication, human approval or game-completion acceptance is implied.

The next concrete game problem exposed here is Infinity's four non-ending cases. Distinct spell roles improve the available choices, but the game still needs clear endings, remaining rule decisions, and actual observations of rewarding challenge and desire to replay.
