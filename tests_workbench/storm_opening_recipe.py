"""Storm example with public card retention as well as cast sequencing."""
from tuck_in_terrors_sim.catalog import Catalog, RULES_VERSION
from tuck_in_terrors_sim.play import ADAPTER_HASH, ENGINE_HASH, Decisions, HumanGame, NeedDecision
from route_recipes import GoalOpeningDecisions


class StormOpeningDecisions(GoalOpeningDecisions):
    def ask(self, game, *args, **kwargs):
        try:
            return Decisions.ask(self, game, *args, **kwargs)
        except NeedDecision as pending:
            request = pending.view['request']
            if request['kind'] != 'card':
                return super().ask(game, *args, **kwargs)
            candidates = [game.pieces[int(o['id'])] for o in request['options']
                          if o.get('card') and not o['card'].get('hidden')]
            if not candidates:
                return super().ask(game, *args, **kwargs)
            prompt = request['prompt']
            purpose = next((name for text, name in [('to discard', 'discard'),
                            ('to sacrifice', 'sacrifice'), ('to exile', 'exile'),
                            ('return from discard to play', 'reanimate'),
                            ('return to your hand', 'return'), ('this search', 'search')]
                            if text in prompt), 'value')
            chosen = game.tactical_choice_v1(candidates, purpose, False)
            answer = str(chosen.uid)
            self.requests.append(request)
            self.answers.append({'request': request['token'], 'answer': answer,
                                 'label': next(o['label'] for o in request['options'] if o['id'] == answer)})
            return Decisions.ask(self, game, *args, **kwargs)


def storm_opening(seed):
    catalog = Catalog.load()
    decisions = StormOpeningDecisions()
    game = HumanGame(catalog, 'OBJ02', seed, decisions)
    result = game.run()
    manifest = {'schema_version': 1, 'rules_version': RULES_VERSION,
                'engine_hash': ENGINE_HASH, 'adapter_hash': ADAPTER_HASH,
                'objective': catalog.objective_id('OBJ02'), 'seed': seed,
                'content_hash': catalog.hash,
                'catalog': {'cards': catalog.cards, 'objectives': catalog.objectives}}
    return game, result, {'manifest': manifest, 'answers': decisions.answers,
                          'revisions': [], 'feedback': ''}, decisions.requests
