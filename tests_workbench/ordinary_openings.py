"""Developer recipes for ordinary-opening examples, never human feedback.

Only offered legal menu options and the existing public-state heuristic are
used. No fixture zones, resources, goal counters or future random values are
supplied. These recipes demonstrate particular games, not optimal strategy.
"""
import copy

from tuck_in_terrors_sim.catalog import Catalog, RULES_VERSION
from tuck_in_terrors_sim.play import (
    ADAPTER_HASH, ENGINE_HASH, Decisions, HumanGame, NeedDecision,
)
from test_loop_opening import PublicMenuDecisions


class OpeningDecisions(PublicMenuDecisions):
    def __init__(self, answers=None):
        super().__init__()
        self.answers = copy.deepcopy(answers or [])
        self.requests = []

    def ask(self, game, *args, **kwargs):
        try:
            return Decisions.ask(self, game, *args, **kwargs)
        except NeedDecision as pending:
            request = pending.view['request']
            self.requests.append(copy.deepcopy(request))
            return super().ask(game, *args, **kwargs)


def scripted_opening(objective, seed, answers=None):
    catalog = Catalog.load()
    decisions = OpeningDecisions(answers)
    game = HumanGame(catalog, objective, seed, decisions)
    result = game.run()
    manifest = {
        'schema_version': 1, 'rules_version': RULES_VERSION,
        'engine_hash': ENGINE_HASH, 'adapter_hash': ADAPTER_HASH,
        'objective': catalog.objective_id(objective), 'seed': seed,
        'content_hash': catalog.hash,
        'catalog': {'cards': catalog.cards, 'objectives': catalog.objectives},
    }
    export = {'manifest': manifest, 'answers': decisions.answers,
              'revisions': [], 'feedback': ''}
    return game, result, export, decisions.requests
