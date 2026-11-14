# Executable rules and decision ledger — model 1.13.0

This ledger records the model used by the new workbench. The original card JSON and scenario designs contained incomplete and contradictory rules. These are explicit implementation decisions made for a runnable model under Ryan's delegated design scope. They remain revisable through human playtests. A handler existing for a rule is not proof that every interaction has been tested.

## Current Infinity ending and recovery — 1.13.0

Infinity now chooses First Memory from the Toys in a revealed group of three, skipping groups without Toys, placing the chosen physical Toy in hand, and shuffling after selection. Its first turn still permits the Dirge search when a deck copy is available. Memory Loop remains a guaranteed hand card. The setup handler now uses the component type to determine hand versus play; a development draft incorrectly used the scenario number and is explicitly rejected.

From effective round six, Creep mills two then asks the player to exile a controlled Toy. Exile itself is not a sacrifice. Normal move prevention/protection applies; a real protective sacrifice retains its normal credit. Skipped or replaced Creep does not also apply this penalty.

The first empty deck after play begins fixes a deadline at the end of that night round plus three. Refilling never resets it. A setup that starts empty arms the clock in round one. Earned extra turns finish before the final night round closes. Both existing victory checks retain priority; an unfinished night then ends as `LOSS_UNRAVELLED`, a valid printed game loss rather than a software diagnostic. `nightfall_turn=0` means no fixed global Nightfall, not no ending after exhaustion.

After unravelling begins, **Last Stitch** can be used once per night: spend two Memory and return one Toy or Ritual from discard to hand. This does not cast, play, reanimate or grant a free play. It cannot recover a Spell or exiled card. Its use is consumed before movement and stored with the exhaustion/deadline state; undo/replay reconstructs it from the saved choices. Normal Flashback/evolution discounts remain unchanged. Last Stitch is a scenario-specific rule, not the unspecified generic Memory Anchor.

[The Infinity review](INFINITY_ENDING_2026-10-18.md) records automatic-recipe counterexamples, rejected drafts, the setup correction, the frozen fresh block, exact saved decisions and scope limits. Cards and seven other objectives are unchanged. The Play view exposes the deadline and recovery state, and aggregate reports count the new loss correctly. No human fairness/enjoyment acceptance is inferred.

## Current spell-role revision 1.12.0 — 2026-10-18

Nightlight retains its one-card draw and temporary Spirit/Memory reward for sacrificing Toys. Last Thread now draws one, then optionally returns the remembered physical First Memory from discard to hand. It costs one and remains a singleton. It has no sacrifice reward, generic token bonus or automatic free play. A later play from hand is not a reanimation. The return is optional so a player can preserve a discard target for a reanimation plan. In Loop it receives only normal scenario hand-return credit and remembrance Memory.

The existing primitives implement the new card; movement/payment/effect handlers and the human adapter are unchanged. Current tactical declines this exact resolving Last Thread choice only when First Memory is discarded and it recognizes a secured Threadbare primary route. Other choices and historical method bodies remain intact, although using the redesigned catalog naturally changes what effects those players encounter. All eight objectives and thirty other card dictionaries are unchanged.

[The role study](LAST_THREAD_ROLE_2026-10-18.md) records the literal comparisons, source boundaries, paired screen/confirmation, one lost introductory scoring win, one recovered Choirbox tactical win, preserved Threadbare victory routes, and four inherited Infinity budget stops. The original failed evaluator and its correction to the predeclared no-new-diagnostic gate are retained. Those stops are not losses or resolved balance evidence. Runtime/content identities remain strict; older nights require their archived build.

## Current Threadbare policy correction 1.11.1 — 2026-10-18

Current tactical can reserve a useful midgame Last Goodbye with Beloved Friend attached to First Memory. The existing final-night finish already declines that optional protection. Unknown protectors, opening rounds, visible Cuddles, missing fresh discard targets and unaffordable future casts still prevent reservation. Only the reservation method changes in this round; rules, payments, effects, recurrence logic and all card/objective bytes stay unchanged from the starting checkout. The pre-existing 1.11 Loop opening draft is preserved in both study arms and is not finalized by this Threadbare pass.

The [protected-reservation study](THREADBARE_PROTECTED_RESERVE_2026-10-18.md) records one recovered original loss, 76083, taking the current remainder from 28 to 27. All 451 saved primary hashes and 757 saved alternative outcomes are preserved; both fresh 100-seed blocks have identical control/candidate hashes. The study archives each actual engine rather than migrating old notebooks. The separate Loop review below completes verification of the draft preserved in that study.

## Current Loop opening and deadline — introduced in 1.11.0, reviewed in 1.11.1

Loop starts with Memory Loop in play. Draw five and choose First Memory from the visible hand's Toys. If none is a Toy, keep those five and reveal until the first Toy, adding only that Toy to hand. Place the chosen Toy in discard, shuffle the remaining deck and refill to five. Memory Loop's entrance returns First Memory, creating one Memory: setup ends with six hand cards, and the first normal draw makes seven at the first main action.

The primary remains three returns of the same physical Toy to play after leaving; initial entrance does not count. The alternative is now three different Toy designs returned from discard to hand, with the setup return counting as one. Repeated designs and direct reanimations add no extra hand-return credit. Nightfall is round six. The one-draw limit and Creep schedule remain: effective round four offers Spirit sacrifice or card discard; from five both Spirit sacrifice and random hand discard apply. Successful Memory Loop trades advance effective Creep.

Only the new setup mode enables the new opening and narrow tactical Wisp cue. An immediately available third hand-return design can win; a known third physical return through Wisp's currently enabled free replay takes primary priority. No hidden-order or future-RNG forecast is used. Card definitions, seven other objectives and historical policy method bodies are unchanged. [The Loop review](LOOP_OPENING_REVIEW_2026-10-18.md) retains rejected seven-round and no-cue drafts, the final frozen confirmation, ordinary-opening saved examples and current-build compatibility. Other sections below retain historical rule decisions and evidence scopes.

## Previous semantic correction 1.10.0 — 2026-10-18

Fluffstorm's empowerment belongs only to a Spirit actually created by that spell resolution. A tapped Shadow Puppet replaces creation with Memory, so the replaced creation gives no empowerment to an existing Spirit. An older valid empowerment remains intact. Creation credit is tracked in the current resolution context and does not carry to a later cast. Normal Fluffstorm still empowers just one new Spirit, including when Storm creates several.

No card definitions, objective thresholds, policies or human-adapter code change. The executable model/package identifier changes because replay must distinguish the corrected semantics. All 1,300 saved Threadbare state hashes are retained under the corrected engine. [Representative card/victory examples](CARD_AND_ROUTE_EXAMPLES.md) and [the conformance evidence](CONFORMANCE_ROUND_2026-10-18.md) record the failing-before/passing-after case, literal costs, controlled-position limits and remaining design gaps. Old notebooks and human nights still require their original engine; no stored hashes were migrated.

## Human play interface — 2026-10-18

The [guided Play page](GUIDED_PLAY.md) now supplies explicit human choices over the model 1.9 rules. Its separate adapter hash binds saved human transcripts without changing the simulation engine/content identity. Card targets, main actions and payments use the canonical legality path. The adapter exposes choices that simulated players made internally: Browse and revealed-card order, modal branches, Creep payments, Memory conversion amounts and the visible Animator modifier. Printed optional Echo Bear/Laughter returns can be declined; the existing simulated policies accepted these automatically. The unplayed cards from a six-card reveal can be arranged on the bottom. These player choices do not adopt the rejected [Loop two-origin proposal](LOOP_CHOICE_PROBE_2026-10-18.md).

Automated sessions and recovery checks support functional play, with existing interpretations retained. They do not certify all card semantics, all sixteen routes, actual browser/device interaction, or enjoyment. Human observations and independent examples remain open.

## Previous policy revision 1.9.0 — 2026-10-18

Game rules/content remain unchanged from 1.8. Current tactical can recognize the existing final-night Goodbye/Plushcaller finish with Beloved Friend attached. It declines that optional protection only for the real attached Friend's exact choice, when First Memory is being sacrificed to discard during Goodbye and the visible fourth-design finish remains affordable. Other protection still behaves normally. The existing Theater payment exception can support the same finish. Midgame reservation still rejects attached protectors; secured primary routes still take priority.

Only policy choice and recognition methods change. Movement, payment, effect resolution and win checks are unchanged. The [Beloved Friend study](THREADBARE_BELOVED_FINISH_2026-10-18.md) records three further recoveries from the original inventory, one fresh confirmation recovery, and all 1,200 previous wins preserved across 1,300 paired seeds. All 451 primary hashes match; alternative outcomes are retained. Scoring stays the default and old player methods remain preserved.

## Previous game revision 1.8.0 — 2026-10-18

Wild Night now requires First Memory to have been established through Dreamcatcher before either victory. The primary still requires Doll roll total 10 and now requires 5 Memory in total, including spent tokens and the 2 starting tokens. The alternative still requires five plays from exile. The remembered identity persists through later zone changes; it need not remain exiled. Nightfall remains round nine.

Before First Memory is established, whenever Dreamcatcher's normal deck-exile effect resolves, you may instead exile a Toy from your hand as that effect's card. Choose from your visible hand before seeing the deck top. Declining or having no hand Toy uses the original deck exile. A held Toy can still be remembered when the deck is empty. After First Memory exists, Dreamcatcher returns to its normal deck exile. The original source/First Memory assignment and face-down behavior still apply. This is an explicit scenario rule; other cards and scenarios do not gain this choice.

The prototype gives a way to prepare a remembered Toy instead of relying entirely on deck-exile luck. It does not prove fun or rewarding difficulty. See [the experience audit and Wild Night study](WILD_NIGHT_AGENCY_2026-10-18.md), which preserves the rejected randomness-gate candidate, fresh-seed results and qualitative limits. The other seven objectives and all card definitions are unchanged. Old catalogs without the optional flags retain their former semantics in this compatible engine; original historical notebooks still require their archived version/hash for replay.

## Previous policy revision 1.7.0 — 2026-10-18

Game rules/content remain unchanged. Current tactical can recognize and reserve the existing Goodbye/Plushcaller finish with Theater in play, because Theater's return-to-deck payment is optional. It declines that payment only for the sacrificed First Memory while Last Goodbye is resolving and the same final-night, fresh-design, safe-body and replay-affordability checks pass. The printed return to hand can then resolve. Attached protectors still block recognition, and ordinary Theater payments are unchanged.

The existing optional-choice call now supplies its public choice identity, source and effect context to the policy. Payment affordability, mana spending, triggers, movement and win checks are unchanged. The [Theater finish study](THREADBARE_THEATER_FINISH_2026-10-18.md) records the one recovered loss from the previous 32, nine other development recoveries, unchanged fresh-block outcomes and all per-seed preservation gates. Model/package 1.7.0 identifies changed decisions for replay. Scoring stays the default.

## Previous policy revision 1.6.0 — 2026-10-18

Game rules/content remain unchanged. From night round four through the round before Nightfall, current tactical can defer a held Last Goodbye cast when a safe First Memory Plushcaller, three counted designs and a fresh discard target already make it useful for the existing final-night finish. The card's current cost plus normal remaining hand taxes must fit Nightfall's base mana. Any visible Cuddles, Theater or attached protector disables this reservation. The forecast is conditional and revisited as state/costs change; it does not assume future draws or extra turns.

Only the cast's score changes. Opening turns, discard priority, optional Theater payments, primary-route recognition and the actual final-night finish are unchanged. The [Goodbye reservation study](THREADBARE_GOODBYE_RESERVE_2026-10-18.md) records rejected broader probes, two recovered losses from the previous 34, one other development recovery, and unchanged outcomes on both fresh 100-seed blocks. Model/package 1.6.0 distinguishes this player for replay; scoring remains the default.

## Previous policy revision 1.5.0 — 2026-10-18

Game rules/content remain unchanged. Current tactical recognizes one additional Threadbare alternative finish **only in the final Nightfall round**: Last Goodbye can sacrifice a safe First Memory Plushcaller, return it to hand, and replay it to reanimate the fourth distinct Toy. The player requires a visible fresh discard target, an unused free Toy play or sufficient known post-spell mana, no secured primary route, and no Theater/protector that could interrupt the return. It ranks the spell before spending the free play, selects First Memory for this specific resolving spell, and declines its optional departure prevention for that line. Returning from discard to hand and playing from hand does not add First Memory reanimation credit.

The [final-night study](THREADBARE_FINAL_NIGHT_2026-10-18.md) records the rejected earlier finish, per-seed win-preservation gates, and untouched confirmation. Earlier turns retain the existing recurrence policy. The frozen 1.4 control uses its original runtime/hash in a separate database. Scoring stays the default; no permanent policy option or game definition was added. The model/package identifier tracks the changed decisions for replay.

## Previous policy revision 1.4.0 — 2026-10-18

The game rules/content and First Memory recurrence logic remain unchanged. In Threadbare's alternative mode, current tactical adds a 0.01 preference to a fresh Stitched Keeper Flashback only when a legal, fresh Midnight Animator Flashback has the same original score. Keeper supplies deterministic Memory; Animator has compulsory random effects. This preference does not apply inside a secured primary route or when either design has already been reanimated. It is a narrow heuristic, not a claim that Keeper is always the better play.

The [seed recovery study](THREADBARE_SEED_RECOVERY_2026-10-18.md) records the rejected broader preference, the recovered seed 72032, preservation of all 34 previously confirmed First Memory wins, and two new 100-seed paired blocks. Model identity advanced to preserve replay truth. The exact 1.3 control lives in a frozen runtime archive, with its original engine hash and separate experiment database; no extra permanent player profile was added. Scoring stays the default.

## Previous policy revision 1.3.0 — 2026-10-18

The game definitions and content hash are unchanged from 1.2.0. Only simulated-player decisions, route explanations and model identity changed. The [Threadbare route study](THREADBARE_ROUTE_SELECTION_2026-10-18.md) records two failed candidates, the confirmed player and paired win-preservation evidence.

- Current tactical avoids Flashback on First Memory when a legal held Plushcaller can recover it without exile marking. It recognizes recurrence only after an initial reanimation, with a visible Cuddles engine, a conservative supported First Memory body, no exile marking, enough remaining night rounds and affordable replay/retention.
- Public next-turn mana, the known hand tax and ability reset may justify reserving a held ritual. Hidden deck order, future draws and future dice are not assumed. A projected hand slot is a discard-priority calculation, not a new protection effect or increase in hand size.
- With that line available, it prioritizes recurring First Memory, keeps the ritual through hand-limit choices and saves unrelated Flashback/reanimation plays as fallback options. A harmless already-counted secondary target can avoid ending the game through the alternative before the known primary line completes. The player may defer an available alternative win; this is a heuristic whose observed cost is checked against the preserved control, not a proof of risk-free play.
- When the engine is absent, unaffordable, too late or marked for exile, the route calculation returns to the established alternative-focused policy. Immediate primary recognition remains available without requiring a Cuddles engine.
- `tactical_v2_ai` preserves the 1.2 alternative-focused player, and `tactical_v1_ai` retains 1.1. Scoring remains the default. A trace filter exposes `route` decisions and reasons. Game win checks still happen after compound effect resolution; an eligibility explanation during resolution is not itself an outcome.

## Previous simulation-led revision 1.2.0 — 2026-10-18

The [Choir and Threadbare round](CHOIR_AND_THREADBARE_2026-10-18.md) records all candidates, diagnostics, adoption gates and fresh confirmation. Current changes:

- **Choir:** seven Spirits still wins at any normal victory-check boundary. The four-generator alternative is checked only at an end step in **night round four or later**. Extra turns use their current night round. First Memory still counts twice; generator eligibility, setup, quantities and Nightfall are unchanged. Primary victory is checked first if both conditions are met. This turns the alternative into a later fallback instead of an early interruption.
- Raising the generator requirement to five or six was investigated and rejected: five did not give primary wins enough room; six cost tactical too many total wins under the declared guardrail. Those are not current source rules.
- **Threadbare rules are unchanged.** Tactical now weighs an immediate primary or alternative reanimation win, prioritizes useful new designs/Plushcaller chains, avoids treating an exile-marked sacrifice as a discard-recovery target, and uses the one-time First Memory protection when no current legal recovery is visible. This restores alternative wins but produced no natural primary wins in the two new 100-game blocks. The primary remains legally reachable and has a controlled action witness; it is not claimed to be equally represented by this player.
- `tactical_v1_ai` preserves the 1.1 tactical method bodies and behavior as an explicit baseline, including its Cow-first setup and stronger First Memory preference. It is not the current tactical policy. Scoring remains the default.
- **Choir resource-loop choice:** scoring and current tactical stop preferring the First Memory Stitched Keeper sacrifice once Memory covers the remaining Spirit goal plus one Flashback. This avoids farming Memory until the action budget in a legal Keeper + Dirge loop. The underlying actions, mana, costs and loop remain legal; this is a bounded policy heuristic, not a ban or a new loss condition. The preserved 1.1 tactical player keeps its original behavior.

## Previous simulation-led revision 1.1.0 — 2026-10-18

Ryan authorized continuing with simulation while human playtesting is unavailable. Revision 1.1.0 was the preceding local prototype model, not a claim of tabletop balance or fun. Its [revision study](SIMULATION_REVISION_2026-10-18.md) separates previous-rule controls, policy differences, discovery and fresh-seed confirmation. The changes below remain historical context; the current differences are stated above.

- **Choir (OBJ03):** the alternative requires four generator slots, raised from three to prevent Ghost Doll + doubled First Memory from satisfying it during setup. First Memory's doubled counting interpretation is unchanged. The seven-Spirit primary goal is unchanged.
- **Loop (OBJ04):** the standard primary goal is three returns of the **same physical Toy** to play after it has left play, accumulated across the game. Initial entrance, including initial reanimation from setup discard, does not count. Leaving on one turn and returning on a later turn counts. Counts follow that physical card through hand, discard and exile; copies with the same design ID do not combine. The third and each later return creates one Memory. A prevented departure creates no return credit. Once-per-turn abilities retain their normal restrictions. Nightfall stays at five; the six-different-Toys alternative and one-draw-per-turn limit are unchanged.
- Per-turn `loops` remain in snapshots for the earlier five-in-one-turn contract; persistent `game_loops` and pending departures implement the new contract. The previous component remains supported for study controls, not as a new browser mode. Previous experiments still require their original archived runtime for checksum replay.
- **Tactical player:** `tactical_ai` is an additional heuristic; the three original policies remain available and scoring remains the default. It ranks affordable non-Toy enablers before Fluffstorm, prioritizes recurring Toys/First Memory, declines empty optional recovery, and attempts to preserve Infinity's board. It reads the current hand, public state and candidates explicitly offered by a rule, never hidden deck order or future environment randomness. Trace `decision` events expose its action scores. It does not search future turns and is not an expert-play model. It can win less often than scoring, notably when pursuing Threadbare's primary route.

### Historical 1.1–1.10 Loop recipe — legacy catalog only

The old scenario guaranteed Dirge Bear in hand and Recurring Cuddles in play. On turn one, play Dirge Bear as the free Toy; activate Cuddles, paying the sacrifice with that Bear, and choose that Bear to reanimate. This is its first return. On turns two and three, pay two mana to replay Cuddles and repeat its once-per-turn sacrifice/reanimation of that same Bear. The third return wins. This remains a legal example under the explicit legacy catalog. The current opening no longer guarantees these cards; it can still produce strong assembled combinations. See the current Loop section above.

## Content identity

The source contains 31 unique cards: 13 Toys, 11 Spells, 7 Rituals; quantities total 40 copies before scenario bans. Each physical copy has its own stable game-local ID. A card's design ID identifies its name/type/effects; “different” means different design IDs. First Memory identifies a physical copy through all zones, not every copy of that design.

Placeholder objective references now resolve to actual card IDs. OBJ01 uses its existing numeric goal: three different Toys played and three Spirits created. Its former prose saying four/four was corrected. Source card prose is preserved, so a numerical experiment override may differ from the printed description; the experiment manifest is authoritative for its numerical changes.

## Turn, timing, and costs

1. Reserve guaranteed scenario cards, choose First Memory, apply setup, draw the starting hand, and resolve starting permanents' entrance effects once.
2. Begin at turn 1 / night round 1. Untap; set base mana to the night round (OBJ06 uses 2 × round + 1); draw; apply Nightmare Creep; resolve beginning triggers in entrance order.
3. Choose among complete legal actions. One Toy can be played without its mana cost each turn. Extra costs still apply. Tap, discard, sacrifice, and mana payments are checked before presenting an action.
4. Resolve the selected action and triggered effects, then evaluate primary and alternative wins in that order. The model checks at action/begin/end boundaries, not after each primitive inside a compound effect.
5. Resolve end triggers, delayed effects, scenario end rules, and hand size. Clear mana and temporary effects. Check Nightfall after the final allowed round and any earned extra turns.

Extra turns increase elapsed turns but not the night round. They receive that round's base mana and beginning sequence. Nightfall 0 is unlimited. Empty-deck draws do nothing; deck exhaustion is not a universal loss condition. A spell cannot target unavailable objects; an effect with no eligible target does as much as possible. Illegal submitted actions are rejected before execution.

“On play” for permanents is treated as entrance, including reanimation. Ritual and Spell casts both count toward Storm and non-Toy objectives; Toy plays do not. Storm uses the count before the current spell. A reanimation that is not a cast does not increment cast counts. Zone replacement and prevention resolve before departure; leave/sacrifice/entrance notifications use actual zone changes. Optional prevention cannot waive a sacrifice paid as a cost. Once-per-turn use is attached to a physical card/effect and survives bouncing within that turn. Echo leave prevention is limited to once per physical card per turn to avoid unbounded replacement recursion.

Tap abilities are available immediately after entry; no summoning-sickness rule is assumed. Age-based effects count the entry turn as one. Browse means inspect and reorder the permitted top cards, keeping all in the deck. Other searches shuffle afterward. Random and choice effects use distinct RNG streams; policy choice does not directly consume dice/shuffle randomness.

## Memory and interpretation choices

- Flashback becomes available in OBJ03. Spend one Memory to play a discard card without its mana cost, once per game. Spells are exiled after resolution; permanents are exiled on their next departure. Additional costs still apply. OBJ07 makes the Memory cost zero; OBJ08 permits two uses.
- Evolution becomes available in OBJ04. Spend two Memory while First Memory is in play; it permanently gains one additional Spirit on each later entrance. OBJ07 costs one; OBJ08 permits two additive upgrades. This is an explicit definition filling a gap in the source designs.
- Empowered Spirits may be sacrificed for Memory except in OBJ03. Replacement effects apply at the Spirit-creation boundary. A created Spirit converted into Memory does not count as a Spirit created.
- First Memory designation persists through discard and exile. Source effects that require it in play still require that zone.
- OBJ08's vague “double references to exiled First Memory” is interpreted narrowly: repeat the smallest action explicitly targeting `FIRST_MEMORY` while it starts in exile. Check eligibility again for the second resolution; a return-to-hand normally succeeds once and then has no eligible target. It does not duplicate a physical card or automatically double the surrounding spell/die roll. This is a candidate for tabletop redesign, not an established external rule.
- The earlier prose's optional generic Memory Anchor ability has no complete cost/timing specification. It is not offered as an extra player action. Existing printed protection effects and OBJ05's once-per-game protection are implemented. Define a separate versioned rule before adding a generic Anchor.
- Plusher-style delayed Memory requires the same First Memory entrance to remain through the end step; leaving and re-entering does not satisfy “remains.”
- Scoring/greedy choices take available beneficial optional actions by default; random policy includes declining. These policies are experimental baselines, not optimal strategy.

## Scenario contract

| Scenario | Implemented distinctions | Design attention |
|---|---|---|
| OBJ01 First Night | Separate guaranteed Cow copies; First Memory starts in play; 3 distinct Toys + 3 created Spirits; alternative effect-generated mana | Introductory clarity and tutorial pacing |
| OBJ02 Whisper Before Wake | First Memory chosen through top-three groups; Fluffstorm access/search; Storm event tracking; four-card hand limit | A short deadline plus weak sequencing policy can make the main goal look impossible |
| OBJ03 Choir | Seven-Spirit primary; four-generator alternative only at end step in night round 4+; First Memory counts twice | Primary now observed frequently; later fallback retained |
| OBJ04 Loop | Memory Loop starts in play; choose FM from opening-hand Toys, recover it through hand; three physical Toy reentries or three distinct hand-return designs; Nightfall six; one draw per turn | Both ordinary-opening routes verified; strong assembled loops remain; actual strategic variety and rewarding pressure need human play |
| OBJ05 Threadbare | First Memory + three random Toys in discard; reanimation goals; one-time FM prevention; hand limit shrinks by total reanimations | Hand-limit pressure and whether the source intended distinct or total reanimations |
| OBJ06 Choirbox | 3/5/7… base mana; non-Toy discount while FM is in play; one paid discard play; distinct casts per turn/game | Rich sequencing needs a stronger planning policy |
| OBJ07 Infinity | Three-card First Memory offer to hand; three initial face-down exiles; late Toy exile pressure; draw every third night round; late-deck Memory; FM sacrifices count twice; exhaustion deadline and one Last Stitch | Both ordinary-opening routes and a defined loss verified; actual fairness and replay preference remain open |
| OBJ08 Wild Night | Seven-card opening and two Memory; Dreamcatcher's first exiled Toy becomes FM; die-roll tracking; escalating random penalties; end-step exile/free play | Clarify doubling rule, randomness agency, and Memory spending wording with tabletop examples |

Scenario setup, penalties, bans and exact thresholds remain inspectable in `data/objectives.json` and each experiment export. All 56 currently registered action names have executable branches. The compiler rejects unknown action/trigger/condition/cost names and unresolved card references; it is not yet a complete schema/type checker for every nested parameter. Arbitrary new cards or scenarios require code and test review.

## Outcomes and experimental interpretation

Valid results: `PRIMARY_WIN`, `ALTERNATIVE_WIN`, `LOSS_NIGHTFALL`, `LOSS_UNRAVELLED`. Diagnostics: `BUDGET_ACTIONS`, `BUDGET_TURNS`, `ENGINE_ERROR`. Defaults are 200 actions per turn and 100 elapsed turns; recursion is also bounded. Budgets protect the workbench and are not game rules. Card conservation, unique zone membership, and nonnegative resources are asserted during play.

Win rate combines primary and alternative wins among valid results. The 95% interval is Wilson's binomial interval. Paired comparisons match seed schedules and report the mean per-seed win difference; the displayed normal-approximation interval requires at least 30 valid pairs and nonzero empirical variance. Identical paired differences do not establish zero uncertainty; the interval is withheld rather than printed as [0, 0], [1, 1] or [-1, -1]. Sparse discordance also limits the approximation. Excluded pairs are reported. Divergent policies/effects consume random streams differently, so matching seeds is useful but does not guarantee identical random events throughout both games. Repeatedly choosing the best of many variants needs holdout validation; a nominal interval does not account for that selection.

Avoid balancing around a single policy's win rate. Review witnesses, compare multiple policies and independent seeds, then compare human play. No win-rate target is presented as an objective measure of fun or quality.
