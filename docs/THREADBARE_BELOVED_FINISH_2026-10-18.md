# Threadbare: letting Beloved Friend permit a winning goodbye

**Date:** October 18, 2026. **Current model/package:** 1.9.0. **Status:** the frozen tactical candidate passed the declared gates and is adopted locally. Game rules, card definitions, objective data and scoring default remain unchanged from 1.8.0.

## Resume here

Current tactical can decline Beloved Friend's **optional** protection during an already verified final-night Goodbye/Plushcaller finish. Saving First Memory from this intended departure interrupts the printed return to hand; letting it leave makes the legal replay possible.

The earlier Theater round had already reduced the original 32-loss inventory to **31 losses**. This round recovers **72016, 72044 and 8163**, leaving **28** in that original inventory. Four further saved development losses and one fresh confirmation loss also become alternatives. No earlier First Memory or alternative win is lost in any paired block.

Across **1,300 paired seeds**, all **451 primary wins retain their exact final-state hashes** and all **749 alternative wins remain alternative wins**. Eight Nightfall losses become alternatives. These are 2,600 new valid attempts in 26 experiment IDs, not 2,600 independent paired observations. The developer probe, compatibility runs and replay witnesses are separate checks, not additional independent samples.

## The decision and its limits

The existing final-night recognizer still requires a safe First Memory Plushcaller, exactly three counted Toy designs, an uncounted design actually in discard, no secured First Memory recurrence route, and an unused free Toy play or enough known mana after Goodbye to replay Plushcaller. Unknown protection remains a blocker.

The policy now recognizes that Beloved Friend offers an optional intervention. It selects Goodbye before spending the needed free play and chooses First Memory for the intended sacrifice. During Beloved Friend's actual choice, it checks the exact choice identity, a real attached Beloved Friend still in play, First Memory as the moving Toy, play-to-discard movement for sacrifice, Goodbye still resolving, and the same visible finishing conditions. Only then does it decline protection. The existing scoped Theater refusal can still keep the sacrificed First Memory in discard for Goodbye's return to hand. A normal legal replay supplies the fourth design.

Ordinary protection, other departures, earlier rounds, old player profiles and scoring retain their former choices. **Midgame reservation remains conservative when a protector is attached.** This is a final-night improvement, not a broader forecast or new multi-turn plan. No hidden deck order, future draw or environment RNG is inspected. Returning First Memory to hand and replaying it adds **no** First Memory reanimation credit.

Only two engine methods change from 1.8: `yes` and `threadbare_goodbye_finish`. Movement, effect resolution, payment, prevention mechanics and win checks are identical at the method AST level. Model/package 1.9 distinguishes the changed player for strict replay; it is not a new card-rule revision.

## Frozen comparisons

The initial 1,100-seed probe used previously consumed saved blocks and is development evidence. The production candidate added exact source/attachment/context safeguards and was frozen before the new discovery and confirmation blocks. Discovery passed before confirmation ran; no source tuning followed either. Gates reject any lost alternative, any changed primary outcome or primary final hash, any diagnostic, and a candidate that recovers no original loss. Aggregated gains cannot offset a failed seed.

P/A/L means primary / alternative / Nightfall loss. Each row has 100 paired seeds with identical catalog content.

| Block | Seeds | Control 1.8 P/A/L | Current 1.9 P/A/L |
|---|---|---:|---:|
| regression-1 | 72000–72099 | 34 / 56 / 10 | 34 / 58 / 8 |
| regression-2 | 8100–8199 | 28 / 66 / 6 | 28 / 67 / 5 |
| regression-3 | 8200–8299 | 46 / 50 / 4 | 46 / 50 / 4 |
| regression-4 | 76000–76099 | 40 / 49 / 11 | 40 / 49 / 11 |
| regression-5 | 8300–8399 | 45 / 53 / 2 | 45 / 53 / 2 |
| regression-6 | 8400–8499 | 32 / 58 / 10 | 32 / 59 / 9 |
| regression-7 | 78000–78099 | 31 / 57 / 12 | 31 / 58 / 11 |
| regression-8 | 8500–8599 | 34 / 53 / 13 | 34 / 53 / 13 |
| regression-9 | 79000–79099 | 37 / 59 / 4 | 37 / 59 / 4 |
| regression-10 | 8600–8699 | 35 / 59 / 6 | 35 / 60 / 5 |
| regression-11 | 80000–80099 | 25 / 66 / 9 | 25 / 67 / 8 |
| discovery | 8700–8799 | 34 / 62 / 4 | 34 / 62 / 4 |
| confirmation | 97000–97099 | 30 / 61 / 9 | 30 / 62 / 8 |

The original four blocks move from **148 / 221 / 31** to **148 / 224 / 28**. Overall bookkeeping moves from **451 / 749 / 100** to **451 / 757 / 92**. Those totals combine development and fresh samples; they are not a pooled independent estimate of improvement. The fresh discovery outcomes are unchanged; fresh confirmation recovers one loss, seed **97072**. Six previous alternative wins have changed final states while retaining their victory route. One discordant confirmation outcome is limited evidence and does not establish a universal win-rate increase or zero risk on future seeds.

## Direct witnesses and verification

All eight recovered seeds directly exercise the intended protection refusal. Each records First Memory reanimations = 1 and four distinct reanimated designs at victory; no primary credit is manufactured.

| Recovered seed | Block | Protection-refusal event | Elapsed turn / night round |
|---|---|---:|---:|
| 72016 | regression-1 | 309 | 8 / 8 |
| 72044 | regression-1 | 239 | 8 / 8 |
| 8163 | regression-2 | 279 | 8 / 8 |
| 8466 | regression-6 | 289 | 8 / 8 |
| 78026 | regression-7 | 190 | 8 / 8 |
| 8688 | regression-10 | 455 | 10 / 8 |
| 80053 | regression-11 | 415 | 9 / 8 |
| 97072 | confirmation | 295 | 9 / 8 |

**151 focused tests passed in 0.70 seconds.** Coverage includes free, paid and restricted-mana replays, with and without Theater; normal protection still saving First Memory; wrong source/attachment/choice/movement; early rounds; unavailable replay mana; secured primary lines; historical players; and the previous route/reservation/payment recoveries. The previous current-contract fixture that blocked every protector now tests unknown protection, while the historical engine remains archived.

The initial expanded core-test selection produced 224 passes, three test-fixture failures and one local HTTP socket-bind failure. The fixtures were corrected: an already-used singleton Toy was unavailable for the artificial unknown-protector case, and normal AI tie breaking legitimately consumes its own RNG stream. No production source changed after the freeze. The final focused run passes. The unrelated HTTP test cannot bind its localhost socket in this sandbox and was not rerun or presented as passing. No full-suite or browser acceptance is claimed.

**106 individual witness replays** were verified through strict stored-version/hash replay under each actual runtime. All 1,100 current-control hashes also match the corresponding saved 1.7 Threadbare results, confirming that 1.8's Wild Night changes did not change this baseline. Another **200 compatibility hashes** match across the other seven scenarios and Threadbare scoring/historical players. These checks prove sampled preservation, not complete semantic correctness or human enjoyment.

## Evidence and recovery

The study is in `results/studies/2026-10-18-threadbare-public-finish/`. `study-plan.json` freezes the builds, seeds and gates; `study.py` creates the stored experiments and per-seed decisions; `audit.py` verifies witnesses, compatibility, source-method boundaries and the original loss inventory. `before-runtime.tar.gz` recovers the exact 1.8 control and `final-runtime.tar.gz` preserves the adopted 1.9 source. Stored hashes were not migrated or bypassed. Old notebooks require their archived runtime.

Open the current notebook locally with:

```sh
python3 main.py serve --database results/studies/2026-10-18-threadbare-public-finish/candidate.sqlite3
```

The portable ZIP includes source archives, plans, original and current per-seed results, databases, developer probe, witnesses, test receipts, this report and a SHA-256 manifest. Expanded runtime directories and caches are omitted. `results/` is Git-ignored, so include the ZIP explicitly in a handoff.

Current engine SHA-256: `a08a7e849740dc415642ce98ecc4afc352620fcf028397339b8c605ffac697de`.

Control engine SHA-256: `197d45f2eacedde73f3511ca71d2656899dc9c872f9cc64b44a7ae0d3ad08eea`.

Content SHA-256 remains `4a8e4f9bf3f0ef01537ce0ad06ba0845de35263ae43ed151271903e7e1a10f96`.

The next Threadbare control is 1.9. All sampled seeds are now consumed for later tuning. Work remains local and uncommitted. No staging, commit, push, publication, human-play, accessibility-device or game-completion acceptance is implied.
