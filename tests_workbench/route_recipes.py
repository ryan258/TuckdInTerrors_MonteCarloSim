"""Goal-directed example recipes, separate from permanent simulated players."""
from tuck_in_terrors_sim.catalog import Catalog, RULES_VERSION
from tuck_in_terrors_sim.engine import Action
from tuck_in_terrors_sim.play import ADAPTER_HASH, ENGINE_HASH, Decisions, HumanGame, NeedDecision
from ordinary_openings import OpeningDecisions


class GoalOpeningDecisions(OpeningDecisions):
    def ask(self, game, *args, **kwargs):
        try:
            return Decisions.ask(self, game, *args, **kwargs)
        except NeedDecision as pending:
            request = pending.view['request']
            options = request['options']
            answer = None
            if request['kind'] == 'action':
                def score(option):
                    a = option['action']
                    action = Action(a['kind'], a['card'], a['effect'], a['free'],
                                    tuple(tuple(p) for p in a['payment']))
                    actions = game.legal_actions()
                    value = game.tactical_score_v1(action, actions)
                    card = game.pieces.get(action.card)
                    if not card:
                        return value
                    casting = action.kind in ('play', 'free_toy', 'flashback', 'discard_play')
                    if game.number == 1:
                        if card.card_id == 'TCRIT003':
                            value += 100
                        if card.card_id == 'TCTOY007' and action.kind == 'ability':
                            value += 60
                        if casting and game.definition(card)['card_type'] == 'TOY' and len(game.progress['toys']) >= 2:
                            value -= 100
                    if game.number == 5:
                        if casting and card.card_id == 'TCRIT001':
                            value += 100
                        if action.kind == 'flashback' and card.uid == game.first_memory:
                            value -= 200
                        if action.kind == 'ability' and card.card_id == 'TCRIT001':
                            value += 100
                            if any(k == 'sacrifice' and uid == game.first_memory for k, uid in action.payment):
                                value += 100
                    return value
                answer = max(options, key=score)['id']
            elif request['kind'] == 'card':
                if game.number == 5 and game.phase == 'SETUP':
                    answer = next((o['id'] for o in options if o.get('card', {}).get('card_id') == 'TCTOY001'), None)
                if game.number == 5 and 'discard to play' in request['prompt']:
                    answer = next((o['id'] for o in options if o.get('card', {}).get('first_memory')), None)
                if game.number == 1 and 'to sacrifice' in request['prompt']:
                    answer = next((o['id'] for o in options if o.get('card', {}).get('first_memory')), None)
                if game.number == 2 and 'to discard' in request['prompt']:
                    choices = [o for o in options if o.get('card', {}).get('card_id') != 'TCSPL003']
                    if choices:
                        answer = min(choices, key=lambda o: game.card_value(game.pieces[int(o['id'])]))['id']
            elif request['kind'] == 'yes_no' and game.number == 5:
                if 'First Memory protection' in request['prompt'] or 'return First Memory from discard to hand' in request['prompt']:
                    answer = 'no'
            if answer is None:
                return super().ask(game, *args, **kwargs)
            self.requests.append(request)
            self.answers.append({'request': request['token'], 'answer': answer,
                                 'label': next(o['label'] for o in options if o['id'] == answer)})
            return Decisions.ask(self, game, *args, **kwargs)


def goal_opening(objective, seed):
    catalog = Catalog.load()
    decisions = GoalOpeningDecisions()
    game = HumanGame(catalog, objective, seed, decisions)
    result = game.run()
    manifest = {'schema_version': 1, 'rules_version': RULES_VERSION,
                'engine_hash': ENGINE_HASH, 'adapter_hash': ADAPTER_HASH,
                'objective': catalog.objective_id(objective), 'seed': seed,
                'content_hash': catalog.hash,
                'catalog': {'cards': catalog.cards, 'objectives': catalog.objectives}}
    return game, result, {'manifest': manifest, 'answers': decisions.answers,
                          'revisions': [], 'feedback': ''}, decisions.requests
