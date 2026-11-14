# Game and playtest operating guidance

This is a local personal game and design tool. Preserve Ryan's voice-friendly,
low-input workflow, saves, recovery and authority over external actions. Do not
stage, commit, push, deploy or publish without his explicit delegation.

Read `docs/GAME_COMPLETION.md` for the full game objective and remaining work,
and `docs/PLAYTEST_SYSTEM.md` for the current experimental protocol. The game
contains 31 designs, eight scenarios and sixteen victory routes. A stronger
simulated player or a higher win percentage does not establish fun, rewarding
challenge or replay preference.

## Lessons that govern subsequent rounds

- Verify the current tree and preserve unrelated changes. Current canonical
  code is `catalog.py`, `engine.py`, `play.py`, `experiments.py`, `studies.py`,
  `playtest.py`, `inspection.py`, `web.py` and the assets under
  `src/tuck_in_terrors_sim/`; older modules are historical references.
- Before changing rules, write literal expected setup, payment, movement and
  goal examples from the intended rule. Two implementations can share a bug.
  Keep supplied positions distinct from ordinary-opening route evidence.
- Use the frozen study protocol for planned comparisons. Declare whether a
  change repairs a player or redesigns the game. Do not loosen a failed gate
  after looking at results. Preserve rejected candidates and original builds.
- Record inspected and tuned seeds as consumed. Keep discovery, confirmation,
  strategy probes, regression, compatibility and replay evidence separate.
  The registry knows recorded exposures only; import or declare earlier work.
- Report primary and alternative transitions and per-seed regressions. Gains
  elsewhere cannot offset a required preservation failure. Diagnostics are
  never printed game losses, and excluded pairs remain visible.
- Investigate mechanisms through legal choices and saved branches. Mechanical
  grouping is provisional. Neither a failed heuristic nor bounded search
  proves a loss unavoidable. Never inspect hidden order or future RNG to
  support a purported public-information strategy.
- Screen relevant simple repetitive strategies before expanding a redesign.
  Sampled success is not a universal guarantee; sampled rejection is not
  exhaustive exploit coverage. Do not calculate an artificial fun score.
- Anchor observations to the actual moment and keep the player's words.
  Automated sessions remain fixtures; never invent human feedback.
- Run focused tests appropriate to the change. Give Ryan commands for full
  suites or long campaigns instead of launching them automatically. Resume a
  live or interrupted study through its existing identity; do not create a
  replacement because a tool observation timed out.
- Keep game-engine and adapter bytes stable for workbench-only changes when
  possible. Otherwise archive the exact previous runtime before editing; do
  not migrate or bypass stored checksums to make old saves appear current.

Game exports must include their catalog and matching runtime. Verify an
extracted copy outside the checkout. A source ZIP or static card reference is
not human play acceptance or proof of finished print production.
