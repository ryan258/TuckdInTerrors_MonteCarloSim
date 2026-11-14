"""Human decisions over the canonical engine, with resumable local transcripts.

No pickles or mutable engine snapshots: replay recorded public decisions against
frozen engine/adapter/catalog hashes, then stop at the next unanswered choice.
"""
from __future__ import annotations
import copy
import hashlib
import json
from pathlib import Path
import secrets
import sqlite3
import threading
import time
import uuid
from .catalog import Catalog, RULES_VERSION, fingerprint
from .engine import Game

ENGINE_HASH = hashlib.sha256(Path(__file__).with_name('engine.py').read_bytes()).hexdigest()
ADAPTER_HASH = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


class PlayError(RuntimeError):
    pass


class NeedDecision(Exception):
    def __init__(self, view):
        self.view = view


class Decisions:
    def __init__(self, answers):
        self.answers, self.cursor = answers, 0

    def ask(self, game, kind, prompt, options=None, limits=None, revealed=None):
        spec = {'kind': kind, 'prompt': prompt, 'options': options or [], 'limits': limits,
                'revealed': revealed or [],
                'turn': game.turn, 'round': game.round, 'phase': game.phase,
                'index': self.cursor, 'state': fingerprint(game.public_view())}
        token = fingerprint(spec)
        if self.cursor == len(self.answers):
            raise NeedDecision({**game.public_view(), 'request': {**spec, 'token': token}})
        record = self.answers[self.cursor]
        if record.get('request') != token:
            raise PlayError('Saved choices no longer match this decision. Your save has been preserved.')
        answer = record.get('answer')
        if not self.allowed(spec, answer):
            raise PlayError('Saved answer is not legal for this choice. Your save has been preserved.')
        self.cursor += 1
        return int(answer) if limits is not None else answer

    @staticmethod
    def allowed(spec, answer):
        if not isinstance(answer, str): return False
        if spec.get('limits') is not None:
            try: value = int(answer)
            except ValueError: return False
            return str(value) == answer and spec['limits']['min'] <= value <= spec['limits']['max']
        return any(o['id'] == answer for o in spec['options'])


class HumanGame(Game):
    def __init__(self, catalog, objective, seed, decisions):
        self.decisions = decisions
        # The engine's policy field is retained for its constructor contract;
        # all human decisions below bypass scoring and policy RNG.
        super().__init__(catalog, objective, 'scoring_ai', seed, trace=True,
                         max_actions=200, max_turns=100)

    def visible_card(self, piece, reveal=False):
        if piece.face_down and piece.zone == 'EXILE' and not reveal:
            return {'uid': piece.uid, 'name': 'Face-down exiled card', 'hidden': True,
                    'first_memory': piece.uid == self.first_memory}
        d = self.definition(piece)
        return {'uid': piece.uid, 'card_id': piece.card_id, 'name': d['name'],
                'type': d['card_type'], 'cost': self.mana_cost(piece),
                'printed_cost': d['cost'], 'rules': d['text_rules'],
                'effects': [e['description'] for e in d['effect_logic_list']],
                'first_memory': piece.uid == self.first_memory,
                'tapped': piece.tapped, 'exile_on_leave': piece.exile_on_leave,
                'evolved': piece.evolved, 'protecting': piece.protected,
                'loop_returns': self.progress['game_loops'].get(piece.uid, 0),
                'hand_recovery_counted': piece.card_id in self.progress['returned']}

    def card_label(self, piece, reveal=False):
        d = self.visible_card(piece, reveal)
        return f"{d['name']} #{piece.uid}" + (' · First Memory' if d['first_memory'] else '')

    def public_view(self):
        return {'title': self.objective['title'], 'objective': self.objective['objective_id'],
                'flavor': self.objective['flavor_text'], 'turn': self.turn, 'round': self.round,
                'phase': self.phase, 'nightfall': self.objective['nightfall_turn'],
                'mana': self.mana, 'toy_mana': self.restricted_mana, 'spirits': self.spirits,
                'memory': self.memory, 'free_toy_available': not self.free_toy_used,
                'creep_round': self.round + self.creep_offset, 'creep_skips': self.creep_skips,
                'storm': self.storm, 'extra_turns': self.extra_turns, 'empowered_spirits': self.empowered,
                'flashback_remaining': (2 if self.number == 8 else 1) - self.flashback_used if self.number >= 3 else 0,
                'evolution_remaining': (2 if self.number == 8 else 1) - self.evolve_used if self.number >= 4 else 0,
                'deck_count': len(self.zones['DECK']),
                'endgame': ({'exhausted_round': self.infinity_exhausted_round,
                             'deadline_round': self.infinity_deadline(),
                             'last_stitch_used': self.infinity_stitch_used,
                             'last_stitch_cost': self.infinity_rules()['last_stitch_memory_cost']}
                            if self.infinity_rules() else None),
                'zones': {z: [self.visible_card(p) for p in self.pieces_in(z)]
                          for z in ('HAND', 'IN_PLAY', 'DISCARD', 'EXILE', 'BEING_CAST')},
                'goals': [{'route': side, 'description': self.objective[side+'_win_condition']['description'],
                           'met': self.win_condition(self.objective[side+'_win_condition'])}
                          for side in ('primary', 'alternative')],
                'creep': [e['description'] for e in self.objective['nightmare_creep_effect']],
                'special_rules': self.objective['special_rules_text'],
                'setup': self.objective['setup_instructions']['description'],
                'memory_setup': self.objective['first_memory_setup']['description'],
                'first_memory_rules': [e['description'] for e in self.objective['first_memory_ongoing_effects']],
                'progress': {k: sorted(v) if isinstance(v, set) else copy.deepcopy(v)
                             for k, v in self.progress.items()},
                'outcome': self.outcome, 'error': self.error}

    def ask(self, kind, prompt, options=None, limits=None, revealed=None):
        return self.decisions.ask(self, kind, prompt, options, limits, revealed)

    def choose(self, candidates, purpose='value', optional=False, context=None):
        if not candidates: return None
        if len(candidates) == 1 and not optional: return candidates[0]
        prompts = {'first_memory': 'Choose your First Memory.', 'sacrifice': 'Choose a Toy to sacrifice.',
                   'reanimate': 'Choose a Toy to return from discard to play.',
                   'return': 'Choose a card to return to your hand.', 'discard': 'Choose a card to discard.',
                   'exile': 'Choose a card to exile.', 'protect': 'Choose another Toy to protect.',
                   'search': 'Choose a Toy from the cards this search allows you to see.',
                   'remember': 'Dreamcatcher: exile a hand Toy as First Memory, or use the unseen deck card.',
                   'play': 'Choose a Toy to play from the revealed cards.',
                   'exile_play': 'Choose an exiled card to play for free.'}
        opts = [{'id': str(p.uid), 'label': self.card_label(p), 'card': self.visible_card(p)} for p in candidates]
        if optional: opts.append({'id': 'none', 'label': 'Decline'})
        revealed = None
        if purpose == 'first_memory' and self.objective['first_memory_setup']['component_type'] == 'CHOOSE_TOY_FROM_TOP_X_DECK_TO_HAND':
            count = self.objective['first_memory_setup']['params'].get('cards_to_view', 3 if self.number == 2 else 1)
            revealed = [self.visible_card(self.pieces[uid]) for uid in self.zones['DECK'][:count]]
        answer = self.ask('card', prompts.get(purpose, 'Choose a card: '+purpose.replace('_', ' ')+'.'), opts, revealed=revealed)
        chosen = next((p for p in candidates if str(p.uid) == answer), None)
        self.emit('choice', purpose=purpose, options=[p.uid for p in candidates], chosen=chosen.uid if chosen else None)
        return chosen

    def yes(self, purpose='optional', context=None):
        ctx = context or {}; source = self.pieces.get(ctx.get('source'))
        prompts = {'first_memory_prevention': 'Use First Memory protection to keep it in play and gain 1 Memory?',
                   'recover_first_memory': 'Recover First Memory from discard and offer its free play?',
                   'free_play': 'Play the returned or revealed card now without its mana cost?',
                   'die_modifier': 'Add 1 to this First Memory die roll?',
                   'YES_NO_PAY_COST': 'Pay 1 mana to put this sacrificed Toy on top of your deck?',
                   'YES_NO': 'Use this optional effect?'}
        if ctx.get('choice_id') == 'SACRIFICE_BELOVED_FRIEND_CHOICE':
            prompt = 'Sacrifice Beloved Friend instead, keeping the protected Toy in play?'
        else: prompt = prompts.get(purpose, purpose.replace('_', ' ').capitalize()+'?')
        prompt = ctx.get('human_prompt') or prompt
        if source: prompt = self.card_label(source)+': '+prompt
        if ctx.get('event_card'): prompt += ' Moving Toy: '+self.card_label(ctx['event_card'])+'.'
        # A YES_NO_PAY_COST offer with no payable mana is not a real choice.
        if purpose == 'YES_NO_PAY_COST' and self.mana < 1: return False
        answer = self.ask('yes_no', prompt, [{'id': 'yes', 'label': 'Yes'}, {'id': 'no', 'label': 'No'}])
        self.emit('choice', purpose=purpose, chosen=answer == 'yes')
        return answer == 'yes'

    def action_label(self, action):
        if action.kind == 'pass': return 'End this turn'
        if action.kind == 'search': return 'Use the scenario search'
        if action.kind == 'spirit_memory': return 'Sacrifice 1 empowered Spirit → 1 Memory'
        p = self.pieces[action.card]
        verbs = {'play': f'Play · {self.mana_cost(p)} mana', 'free_toy': 'Play free · once this turn',
                 'flashback': f'Flashback · {0 if self.number == 7 else 1} Memory; exiles after use',
                 'discard_play': f'Play from discard · {self.mana_cost(p)} mana',
                 'ability': 'Use ability', 'animated': 'Tap → 1 Spirit',
                 'shadow_tap': 'Tap · Spirits become Memory',
                 'last_stitch': f"Last Stitch · {self.infinity_rules()['last_stitch_memory_cost']} Memory → hand · once per night" if self.infinity_rules() else 'Last Stitch',
                 'evolve': f'Evolve First Memory · {1 if self.number == 7 else 2} Memory'}
        label = verbs.get(action.kind, action.kind)+' — '+self.card_label(p)
        if action.kind == 'play' and action.free: label = 'Play free — '+self.card_label(p)
        if action.kind == 'ability': label += ': '+self.definition(p)['effect_logic_list'][action.effect]['description']
        if action.payment:
            costs = [f'{n} mana' if k == 'mana' else k+' '+self.card_label(self.pieces[n]) for k, n in action.payment]
            label += ' · Cost: '+', '.join(costs)
        return label

    def decide(self, actions):
        if len(actions) == 1 and actions[0].kind != 'pass': return actions[0]
        opts = [{'id': str(i), 'label': self.action_label(a), 'action': a.to_dict()} for i, a in enumerate(actions)]
        answer = self.ask('action', 'What will you do?', opts)
        return actions[int(answer)]

    def order_cards(self, cards, position):
        remaining, ordered = list(cards), []
        while len(remaining) > 1:
            opts = [{'id': str(c.uid), 'label': self.card_label(c, True), 'card': self.visible_card(c, True)} for c in remaining]
            opts.append({'id': 'keep', 'label': 'Keep the remaining order'})
            answer = self.ask('browse', 'Choose the next card '+position+'. The rest will follow.', opts,
                              revealed=[self.visible_card(c, True) for c in remaining])
            if answer == 'keep': break
            card = next(c for c in remaining if str(c.uid) == answer)
            ordered.append(card);remaining.remove(card)
        return ordered + remaining

    def execute_effect(self, kind, p, source, ctx):
        # These core handlers previously made their own AI-only decisions.
        # Human choices retain the same effect mechanics and feasibility filters.
        if kind == 'BROWSE_DECK':
            viewed = [self.pieces[i] for i in self.zones['DECK'][:p.get('count', 1)]]
            ordered = self.order_cards(viewed, 'on top')
            self.zones['DECK'][:len(ordered)] = [c.uid for c in ordered]
            self.emit('browse', cards=[c.uid for c in ordered])
        elif kind == 'PLAYER_CHOICE_MODAL':
            feasible = []
            for option in p['options']:
                action = option['action']; typ = action['action_type']; params = action['params']
                if typ == 'EXILE_OLD_TOY_FOR_MEMORY_BY_TURNS' and not [c for c in self.pieces_in('IN_PLAY', 'TOY') if self.turn-c.entered+1 >= params['min_turns_controlled']]: continue
                if typ == 'SACRIFICE_TOY_FOR_DRAW_BY_TURNS' and not self.pieces_in('IN_PLAY', 'TOY'): continue
                if typ == 'RETURN_CARD_FROM_ZONE_TO_ZONE' and not self.fm_in('DISCARD'): continue
                if typ == 'EXILE_CARD_FROM_HAND_PLAYER_CHOICE' and not self.zones['HAND']: continue
                feasible.append(option)
            if feasible:
                answer = self.ask('mode', self.card_label(source)+': choose one.', [{'id': o['id'], 'label': o['description']} for o in feasible])
                option = next(o for o in feasible if o['id'] == answer)
                self.emit('mode', source=source.uid, selected=answer);self.resolve([option['action']], source, ctx)
        elif kind == 'CONVERT_MEMORY_TOKENS_TO_SPIRITS_AND_DRAW':
            amount = self.ask('amount', 'How much Memory will you convert to Spirits and card draws?', limits={'min': 0, 'max': self.memory}) if self.memory else 0
            self.spend_memory(amount);self.gain_spirits(amount);self.draw(amount)
        elif kind == 'ROLL_DICE_SELECT_EFFECT':
            rolls = p.get('default_rolls', 1)
            if source.uid == self.first_memory and p.get('num_rolls_fm_bonus'):
                rolls = p['num_rolls_fm_bonus']['rolls']
            values = [self.rng.randint(1, 6) for _ in range(rolls)]
            roll = values[-1]
            if source.uid == self.first_memory and p.get('roll_modifier_fm_bonus'):
                modifier = p['roll_modifier_fm_bonus']['modifier']
                answer = self.ask('yes_no', self.card_label(source)+f': rolled {values}. Add {modifier} to the last roll ({roll})?',
                                  [{'id': 'yes', 'label': f'Use {roll+modifier}'}, {'id': 'no', 'label': f'Keep {roll}'}])
                if answer == 'yes': roll += modifier
            self.emit('dice', card=source.uid, rolls=values, accepted=roll)
            if source.card_id == 'TCTOY011': self.progress['rolls'] += roll
            for label, effect in p['results'].items():
                low, high = (int(label[:-1]), 999) if label.endswith('+') else tuple(map(int, label.split('-'))) if '-' in label else (int(label), int(label))
                if low <= roll <= high:
                    self.resolve([effect], source, ctx);break
        elif kind == 'PLAYER_CHOICE' and p['choice_type'] == 'DISCARD_CARD_OR_SACRIFICE_SPIRIT':
            opts = []
            if self.zones['HAND']: opts.append({'id': 'discard', 'label': 'Discard a card from hand'})
            if self.spirits: opts.append({'id': 'spirit', 'label': 'Sacrifice a Spirit' + (' (protected from this Creep)' if self.protect_spirits else '')})
            if len(opts) == 2: answer = self.ask('creep', p.get('prompt_text', 'Nightmare Creep: choose your loss.'), opts)
            else: answer = opts[0]['id'] if opts else None
            if answer == 'discard': self.move(self.choose(self.pieces_in('HAND'), 'discard'), 'DISCARD')
            elif answer == 'spirit': self.sacrifice_spirit(forced=True)
        elif kind == 'PLAYER_CHOICE':
            super().execute_effect(kind, p, source, {**ctx, 'human_prompt': p.get('prompt_text')})
        elif (kind == 'RETURN_CARD_FROM_ZONE_TO_ZONE' and source
              and source.card_id in ('TCTOY006', 'TCSPL009')
              and p.get('card_to_return_id') == 'FIRST_MEMORY'
              and p.get('from_zone') == 'DISCARD' and p.get('to_zone') == 'HAND'):
            if self.fm_in('DISCARD'):
                answer = self.ask('yes_no', self.card_label(source)+': return First Memory from discard to hand?',
                                  [{'id': 'yes', 'label': 'Return First Memory'}, {'id': 'no', 'label': 'Leave it in discard'}])
                if answer == 'yes': super().execute_effect(kind, p, source, ctx)
        elif kind == 'LOOK_AT_TOP_X_PLAY_TOY_NO_COST':
            viewed = [self.pieces[i] for i in self.zones['DECK'][:p['count']]]
            candidates = [c for c in viewed if self.definition(c)['card_type'] == 'TOY' and self.play_actions(c, free=True)]
            target = None
            if candidates:
                opts = [{'id': str(c.uid), 'label': self.card_label(c, True), 'card': self.visible_card(c, True)} for c in candidates]
                opts.append({'id': 'none', 'label': 'Do not play a Toy'})
                answer = self.ask('look', 'Choose a revealed Toy to offer its free play, or decline.', opts,
                                  revealed=[self.visible_card(c, True) for c in viewed])
                target = next((c for c in candidates if str(c.uid) == answer), None)
                if target and not self.yes('free_play', {'source': target.uid}): target = None
            remaining = self.order_cards([c for c in viewed if c is not target], 'on the bottom (first will be nearest the top)')
            ids = [c.uid for c in remaining]
            self.zones['DECK'] = [i for i in self.zones['DECK'] if i not in ids] + ids
            if target:
                action = self.decide(self.play_actions(target, free=True))
                self.play(target, True, action.payment)
        else: super().execute_effect(kind, p, source, ctx)


def advance(manifest, answers):
    if (manifest.get('schema_version') != 1 or manifest.get('rules_version') != RULES_VERSION
            or manifest.get('engine_hash') != ENGINE_HASH or manifest.get('adapter_hash') != ADAPTER_HASH):
        raise PlayError('This night needs its original game version. Its save is intact; start a new night to use this build.')
    if type(manifest.get('seed')) is not int or not 0 <= manifest['seed'] < 2**53:
        raise PlayError('The saved seed is invalid. The save is intact.')
    cat = Catalog(**manifest['catalog'])
    if cat.hash != manifest.get('content_hash'): raise PlayError('Saved catalog checksum differs. The save is intact.')
    decisions = Decisions(answers)
    try:
        game = HumanGame(cat, manifest['objective'], manifest['seed'], decisions)
        result = game.run()
    except NeedDecision as pending:
        if decisions.cursor != len(answers): raise PlayError('Unexpected unused decisions in the save.')
        return pending.view
    if decisions.cursor != len(answers): raise PlayError('Unexpected unused decisions after the ending.')
    return {**game.public_view(), 'request': None, 'state_hash': result['state_hash'],
            'valid': result['valid'], 'ending': {'PRIMARY_WIN': 'You reached the primary goal.',
                'ALTERNATIVE_WIN': 'You found another way through the night.',
                'LOSS_NIGHTFALL': 'Nightfall arrived before either goal was complete.',
                'LOSS_UNRAVELLED': 'The night unravelled before either goal was complete.'}.get(game.outcome, 'The night stopped at an engine or computation limit; this is not a game loss.')}


class PlayStore:
    def __init__(self, path, catalog=None):
        self.path = Path(path);self.catalog = catalog or Catalog.load();self.lock = threading.RLock()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute('CREATE TABLE IF NOT EXISTS play_sessions (id TEXT PRIMARY KEY, created REAL NOT NULL, updated REAL NOT NULL, manifest TEXT NOT NULL, answers TEXT NOT NULL, revisions TEXT NOT NULL, feedback TEXT NOT NULL)')

    def connect(self):
        return sqlite3.connect(self.path, timeout=20)

    def _load(self, ident):
        with self.connect() as db:
            row = db.execute('SELECT manifest, answers, revisions, feedback FROM play_sessions WHERE id=?', (ident,)).fetchone()
        if row is None: raise PlayError('That saved night was not found.')
        return dict(zip(('manifest', 'answers', 'revisions', 'feedback'), (json.loads(v) for v in row)))

    def list(self):
        with self.connect() as db:
            rows = db.execute('SELECT id, created, updated, manifest, answers FROM play_sessions ORDER BY updated DESC LIMIT 50').fetchall()
        return [{'id': r[0], 'created': r[1], 'updated': r[2], 'objective': json.loads(r[3])['objective'],
                 'seed': json.loads(r[3])['seed'], 'decisions': len(json.loads(r[4]))} for r in rows]

    def create(self, objective='OBJ01', seed=None):
        if not isinstance(objective, str): raise PlayError('Choose a listed night.')
        oid = self.catalog.objective_id(objective)
        if seed is None: seed = secrets.randbelow(2**53)
        if type(seed) is not int or not 0 <= seed < 2**53: raise PlayError('Seed must be an integer between 0 and 2^53−1.')
        manifest = {'schema_version': 1, 'rules_version': RULES_VERSION, 'engine_hash': ENGINE_HASH,
                    'adapter_hash': ADAPTER_HASH, 'objective': oid, 'seed': seed,
                    'content_hash': self.catalog.hash, 'catalog': {'cards': self.catalog.cards, 'objectives': self.catalog.objectives}}
        advance(manifest, [])  # Reject unsupported setup before persisting.
        ident = uuid.uuid4().hex;now = time.time()
        with self.lock, self.connect() as db:
            db.execute('INSERT INTO play_sessions VALUES (?, ?, ?, ?, ?, ?, ?)', (ident, now, now, json.dumps(manifest), '[]', '[]', '""'))
        return self.get(ident)

    def get(self, ident):
        with self.lock:
            saved = self._load(ident);view = advance(saved['manifest'], saved['answers'])
            history = [{'number': i+1, 'choice': a['label']} for i, a in enumerate(saved['answers'])]
            return {**view, 'id': ident, 'decisions': len(saved['answers']), 'can_undo': bool(saved['answers']),
                    'history': history[-12:], 'feedback': saved['feedback'], 'seed': saved['manifest']['seed'],
                    'rules_version': saved['manifest']['rules_version']}

    def answer(self, ident, token, answer):
        with self.lock:
            saved = self._load(ident);view = advance(saved['manifest'], saved['answers']);request = view['request']
            if request is None: raise PlayError('This night has already ended.')
            if request['token'] != token: raise PlayError('This choice has changed. Refresh to return to the saved choice.')
            if not Decisions.allowed(request, answer): raise PlayError('Choose one of the offered legal options.')
            if len(saved['answers']) >= 2000: raise PlayError('This night reached the saved-decision limit. Export it before starting another.')
            label = next((o['label'] for o in request['options'] if o['id'] == answer), answer)
            saved['answers'].append({'request': token, 'answer': answer, 'label': label})
            advance(saved['manifest'], saved['answers'])  # Validate before replacing the last good transcript.
            with self.connect() as db:
                db.execute('UPDATE play_sessions SET answers=?, updated=? WHERE id=?', (json.dumps(saved['answers']), time.time(), ident))
            return self.get(ident)

    def undo(self, ident, token):
        with self.lock:
            saved = self._load(ident);view = advance(saved['manifest'], saved['answers'])
            current = view['request']['token'] if view['request'] else view['state_hash']
            if token != current: raise PlayError('This night has changed. Refresh before undoing.')
            if not saved['answers']: raise PlayError('There is no decision to undo.')
            if len(saved['revisions']) >= 2000: raise PlayError('This night reached its undo-history limit. Export it before starting another.')
            saved['revisions'].append({'at': time.time(), 'index': len(saved['answers'])-1,
                                      'removed': copy.deepcopy(saved['answers'][-1])})
            saved['answers'].pop();advance(saved['manifest'], saved['answers'])
            with self.connect() as db:
                db.execute('UPDATE play_sessions SET answers=?, revisions=?, updated=? WHERE id=?', (json.dumps(saved['answers']), json.dumps(saved['revisions']), time.time(), ident))
            return self.get(ident)

    def feedback(self, ident, text):
        if not isinstance(text, str) or len(text) > 4000: raise PlayError('Keep the observation under 4,000 characters.')
        with self.lock:
            saved = self._load(ident);advance(saved['manifest'], saved['answers'])
            with self.connect() as db: db.execute('UPDATE play_sessions SET feedback=?, updated=? WHERE id=?', (json.dumps(text), time.time(), ident))
        return self.get(ident)

    def export(self, ident):
        with self.lock:
            saved = self._load(ident)
            # A build mismatch must not prevent recovery of the original data.
            try: view = advance(saved['manifest'], saved['answers'])
            except PlayError as exc: view = {'unavailable': str(exc)}
            return {'id': ident, **saved, 'view': view}

    def restore(self, payload):
        if not isinstance(payload, dict): raise PlayError('Choose a night exported by this game.')
        manifest, answers = payload.get('manifest'), payload.get('answers')
        revisions, feedback = payload.get('revisions', []), payload.get('feedback', '')
        if not isinstance(manifest, dict) or not isinstance(answers, list) or len(answers) > 2000:
            raise PlayError('The exported night has an invalid transcript.')
        if manifest.get('content_hash') != self.catalog.hash:
            raise PlayError('This export needs its original game content. The file has not been changed.')
        if not isinstance(revisions, list) or not isinstance(feedback, str) or len(feedback) > 4000:
            raise PlayError('The exported observations are invalid.')
        for row in answers:
            if not isinstance(row, dict) or not isinstance(row.get('label'), str) or len(row['label']) > 8000:
                raise PlayError('The exported choice record is invalid.')
        advance(manifest, answers)
        ident = uuid.uuid4().hex;now = time.time()
        with self.lock, self.connect() as db:
            db.execute('INSERT INTO play_sessions VALUES (?, ?, ?, ?, ?, ?, ?)',
                       (ident, now, now, json.dumps(manifest), json.dumps(answers), json.dumps(revisions), json.dumps(feedback)))
        return self.get(ident)
