"""Deterministic solo-game engine. All public actions share one legality path.

Rules interpretations are versioned in docs/RULES.md. Invalid/budget-limited
runs are diagnostic outcomes, never silently relabeled as game losses.
"""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
import copy
import itertools
import random
from .catalog import Catalog, POLICIES, RULES_VERSION, VALID_OUTCOMES, fingerprint


class EngineError(RuntimeError):
    pass


@dataclass
class Piece:
    uid: int
    card_id: str
    zone: str = 'DECK'
    tapped: bool = False
    entered: int = 0
    entry_order: int = 0
    counters: dict = field(default_factory=dict)
    exile_on_leave: bool = False
    protected: int | None = None
    exiled_by: int | None = None
    face_down: bool = False
    animated: bool = False
    evolved: int = 0
    hand_tax: int = 0


@dataclass(frozen=True)
class Action:
    kind: str
    card: int = 0
    effect: int = -1
    free: bool = False
    payment: tuple = ()

    def to_dict(self):
        return asdict(self)


class Game:
    def __init__(self, catalog: Catalog, objective='OBJ01', policy='scoring_ai', seed=0,
                 trace=False, max_actions=200, max_turns=100):
        if policy not in POLICIES:
            raise ValueError(f'Unknown AI profile: {policy}')
        if type(seed) is not int:
            raise ValueError('Seed must be an integer')
        self.catalog = catalog
        self.objective = catalog.objective_by_id[catalog.objective_id(objective)]
        self.number = int(self.objective['objective_id'][3:5])
        self.policy, self.seed = policy, seed
        # Separate streams preserve environment randomness when policy choices differ.
        self.rng = random.Random(seed)
        self.ai_rng = random.Random(seed ^ 0x9E3779B97F4A7C15)
        self.trace_enabled = trace
        self.events = []
        self.action_history = []
        self.turn = 0
        self.round = 0  # Night clock; extra turns do not advance it.
        self.phase = 'SETUP'
        self.mana = self.restricted_mana = self.spirits = self.memory = 0
        self.empowered = 0
        self.first_memory = None
        self.pieces = {}
        self.zones = {z: [] for z in ('DECK', 'HAND', 'IN_PLAY', 'DISCARD', 'EXILE', 'BEING_CAST')}
        self.progress = {'spirits': 0, 'effect_mana': 0, 'toys': set(), 'returned': set(),
                         'reanimated': set(), 'fm_reanimated': 0, 'reanimations_total': 0, 'spells': set(),
                         'turn_spells': set(), 'loops': {}, 'game_loops': {}, 'sacrifices': 0, 'rolls': 0,
                         'memory_spent': 0, 'exile_plays': 0, 'storm_event': False}
        self.outcome = None
        self.error = None
        self.free_toy_used = False
        self.used_abilities = set()
        self.flashback_used = self.evolve_used = self.discard_play_used = 0
        self.fm_prevention_used = False
        self.echo_prevented = set()
        self.left_this_turn = set()
        self.awaiting_reentry = set()
        self.storm = 0
        self.creep_offset = self.creep_skips = 0
        self.creep_happened = False
        self.creep_replacement = None
        self.protect_spirits = False
        self.cost_increase = 0
        self.drawn_this_turn = 0
        self.extra_turns = 0
        self.infinity_exhausted_round = None
        self.infinity_stitch_used = False
        self.temp_effects = []
        self.delayed_memory = []
        self.max_actions, self.max_turns = max_actions, max_turns
        self.action_count = self.dead_turns = self.free_resource_actions = 0
        self._event_depth = 0
        self._entry_sequence = 0
        self._moving = set()
        self._cost_mode = False
        self._setup()

    def definition(self, piece):
        return self.catalog.card_by_id[piece.card_id]

    def pieces_in(self, zone, card_type=None):
        return [self.pieces[i] for i in self.zones[zone]
                if card_type is None or self.definition(self.pieces[i])['card_type'] == card_type]

    def fm_in(self, zone):
        return self.first_memory is not None and self.pieces[self.first_memory].zone == zone

    def emit(self, kind, **data):
        if self.trace_enabled:
            self.events.append({'seq': len(self.events), 'turn': self.turn, 'round': self.round,
                                'phase': self.phase, 'kind': kind, **data})

    def choose(self, candidates, purpose='value', optional=False, context=None):
        if not candidates:
            return None
        if self.policy == 'random_ai':
            options = list(candidates) + ([None] if optional else [])
            choice = self.ai_rng.choice(options)
        elif self.policy in ('tactical_ai', 'tactical_v1_ai', 'tactical_v2_ai'):
            if self.policy == 'tactical_ai': choice = self.tactical_choice(candidates, purpose, optional, context)
            elif self.policy == 'tactical_v2_ai': choice = self.tactical_choice_v2(candidates, purpose, optional)
            else: choice = self.tactical_choice_v1(candidates, purpose, optional)
        else:
            # Only candidates authorized by the rule are examined. No deck peeking.
            score = self.card_value
            if purpose in ('sacrifice', 'discard', 'exile'):
                choice = min(candidates, key=lambda c: (score(c), c.uid))
            else:
                choice = max(candidates, key=lambda c: (score(c), -c.uid))
        self.emit('choice', purpose=purpose, options=[c.uid for c in candidates],
                  chosen=choice.uid if choice else None)
        return choice

    def yes(self, purpose='optional', context=None):
        value = self.ai_rng.choice([True, False]) if self.policy == 'random_ai' else True
        if (self.policy == 'tactical_ai' and purpose == 'YES_NO' and context
                and context.get('choice_id') == 'LAST_THREAD_RETURN_FIRST_MEMORY'
                and self.pieces.get(context.get('source')) is not None
                and self.pieces[context['source']].card_id == 'TCSPL007'
                and self.pieces[context['source']].zone == 'BEING_CAST'
                and self.fm_in('DISCARD') and self.number == 5
                and self.threadbare_route()['route'] == 'primary'):
            value = False
            self.emit('route', route='primary', reason='Leave First Memory in discard for the secured recurrence instead of returning it through hand.')
        if (self.policy == 'tactical_ai' and purpose == 'YES_NO' and context
                and context.get('choice_id') == 'SACRIFICE_BELOVED_FRIEND_CHOICE'
                and context.get('event_card') and context['event_card'].uid == self.first_memory
                and context.get('origin') == 'IN_PLAY' and context.get('destination') == 'DISCARD'
                and context.get('reason') == 'sacrifice'
                and self.pieces.get(context.get('source')) is not None
                and self.pieces[context['source']].card_id == 'TCTOY010'
                and self.pieces[context['source']].zone == 'IN_PLAY'
                and self.pieces[context['source']].protected == self.first_memory
                and self.threadbare_goodbye_resolving()):
            value = False
            self.emit('route', route='alternative', reason='Decline Beloved Friend protection for the verified final-night Goodbye finish.')
        if (self.policy == 'tactical_ai' and purpose == 'YES_NO_PAY_COST' and context
                and context.get('choice_id') == 'THEATER_RETURN_TO_DECK_CHOICE'
                and context.get('sacrificed') and context['sacrificed'].uid == self.first_memory
                and any(p.card_id == 'TCSPL010' for p in self.pieces_in('BEING_CAST'))
                and self.threadbare_goodbye_finish(fm_zone='DISCARD')):
            value = False
            self.emit('route', route='alternative', reason='Decline Theater payment so Goodbye can return First Memory to hand.')
        if self.policy in ('tactical_ai', 'tactical_v1_ai', 'tactical_v2_ai') and purpose == 'first_memory_prevention' and self.number == 5:
            value = False if self.policy == 'tactical_v1_ai' else self.threadbare_prevention(context)
        self.emit('choice', purpose=purpose, chosen=value)
        return value

    def card_value(self, piece):
        d = self.definition(piece)
        value = 3 + d['cost'] / 2
        if d['card_type'] == 'TOY':
            value += 2
        if piece.uid == self.first_memory:
            value += 4
        favored = {1: {'TCTOY001', 'TCRIT005', 'TCTOY007'}, 2: {'TCSPL003', 'TCSPL001', 'TCRIT005'},
                   3: {'TCRIT005', 'TCTOY001', 'TCTOY011'}, 4: {'TCRIT001', 'TCRIT004', 'TCTOY005'},
                   5: {'TCTOY003', 'TCRIT001'}, 6: {'TCSPL001', 'TCSPL006', 'TCSPL007'},
                   7: {'TCRIT004', 'TCRIT006', 'TCSPL001'}, 8: {'TCTOY011', 'TCRIT006'}}
        if piece.card_id in favored[self.number]:
            value += 6
        return value

    def _setup(self):
        banned = self.objective['card_rotation']['banned_card_ids']
        for d in self.catalog.cards:
            if d['card_id'] not in banned:
                for _ in range(d['quantity_in_deck']):
                    uid = len(self.pieces) + 1
                    self.pieces[uid] = Piece(uid, d['card_id'])
                    self.zones['DECK'].append(uid)
        self.total_cards = len(self.pieces)
        self.rng.shuffle(self.zones['DECK'])
        params = self.objective['setup_instructions']['params']
        def reserve(card_id, zone):
            card = next((p for p in self.pieces_in('DECK') if p.card_id == card_id), None)
            if card is None:
                raise EngineError(f'Setup requires available copy of {card_id}')
            self._raw_move(card, zone)
            return card
        # Guaranteed cards are reserved first, so random First Memory choices cannot consume them.
        for cid in params.get('start_cards_in_hand', []):
            reserve(cid, 'HAND')
        for cid in params.get('start_cards_in_play', []):
            reserve(cid, 'IN_PLAY')
        for cid in params.get('search_deck_to_hand_on_setup', []):
            reserve(cid, 'HAND')
        mode = self.objective['first_memory_setup']['component_type']
        if self.number == 1:
            fm = reserve(self.objective['first_memory_setup']['params']['designated_first_memory_id'], 'IN_PLAY')
        elif mode in ('CHOOSE_TOY_FROM_TOP_X_DECK_TO_HAND', 'REVEAL_UNTIL_TOY_PLACE_IN_PLAY'):
            fm = None
            count = self.objective['first_memory_setup']['params'].get('cards_to_view', 3 if self.number == 2 else 1)
            examined = 0
            while examined < len(self.zones['DECK']):
                top = self.zones['DECK'][:count]
                candidates = [self.pieces[i] for i in top if self.definition(self.pieces[i])['card_type'] == 'TOY']
                if candidates:
                    fm = self.choose(candidates, 'first_memory')
                self.zones['DECK'] = self.zones['DECK'][len(top):] + top
                examined += len(top)
                if fm:
                    self._raw_move(fm, 'HAND' if mode == 'CHOOSE_TOY_FROM_TOP_X_DECK_TO_HAND' else 'IN_PLAY')
                    if self.objective['first_memory_setup']['params'].get('shuffle_after_choice'):
                        self.rng.shuffle(self.zones['DECK'])
                    break
            if fm is None:
                raise EngineError('First Memory selection requires a Toy')
        elif mode == 'CHOOSE_TOY_FROM_OPENING_HAND_PLACE_IN_DISCARD':
            # Choose with the opening hand visible. An all-Spell hand keeps its
            # cards and finds the first Toy; it does not gain a deck-wide tutor.
            self.draw(5, setup=True)
            examined = 0
            revealed = []
            while not self.pieces_in('HAND', 'TOY') and examined < len(self.zones['DECK']):
                top = self.pieces[self.zones['DECK'][0]]
                revealed.append(top.uid)
                if self.definition(top)['card_type'] == 'TOY':
                    self._raw_move(top, 'HAND')
                    break
                self.zones['DECK'] = self.zones['DECK'][1:] + self.zones['DECK'][:1]
                examined += 1
            if revealed: self.emit('opening_reveal', cards=revealed)
            candidates = self.pieces_in('HAND', 'TOY')
            if not candidates: raise EngineError('Opening hand requires an available Toy')
            fm = self.choose(candidates, 'first_memory')
            self._raw_move(fm, 'DISCARD')
            self.rng.shuffle(self.zones['DECK'])
        elif self.number == 8:
            fm = None
        else:
            fm = self.choose(self.pieces_in('DECK', 'TOY'), 'first_memory')
            if fm is None:
                raise EngineError('First Memory selection requires a Toy')
            self._raw_move(fm, 'DISCARD' if self.number in (4, 5) else 'HAND')
            self.rng.shuffle(self.zones['DECK'])
        self.first_memory = fm.uid if fm else None
        for _ in range(params.get('initial_discard_pile_toys_random', 0)):
            toys = self.pieces_in('DECK', 'TOY')
            if not toys:
                raise EngineError('Insufficient Toys for starting discard')
            self._raw_move(self.rng.choice(toys), 'DISCARD')
        for _ in range(params.get('exile_random_cards_from_deck_facedown_on_setup', 0)):
            if self.zones['DECK']:
                p = self.pieces[self.zones['DECK'][0]]
                self._raw_move(p, 'EXILE'); p.face_down = True
        tokens = params.get('start_tokens', {})
        self.memory = tokens.get('MEMORY', 0); self.spirits = tokens.get('SPIRIT', 0)
        target_size = len(self.zones['HAND']) + params['additional_cards_to_draw_on_setup'] if 'additional_cards_to_draw_on_setup' in params else 5
        self.draw(max(0, target_size - len(self.zones['HAND'])), setup=True)
        self.emit('setup', first_memory=self.first_memory, cards=self.total_cards)
        # Starting permanents receive their printed entrance effects once.
        for piece in list(self.pieces_in('IN_PLAY')):
            self.entrance(piece, 'SETUP')
        self.check_win()
        self.assert_invariants()

    def _raw_move(self, piece, destination):
        old = piece.zone
        if old == destination and destination != 'DECK_TOP':
            return
        self.zones[old].remove(piece.uid)
        zone = 'DECK' if destination == 'DECK_TOP' else destination
        self.zones[zone].insert(0, piece.uid) if destination == 'DECK_TOP' else self.zones[zone].append(piece.uid)
        piece.zone = zone
        if old == 'HAND': piece.hand_tax = 0
        if zone == 'IN_PLAY':
            self._entry_sequence += 1
            piece.entered, piece.entry_order = self.turn, self._entry_sequence
            piece.tapped = False
        elif old == 'IN_PLAY':
            piece.counters = {}; piece.animated = False; piece.exile_on_leave = False
            piece.protected = None; piece.tapped = False
        self.emit('move', card=piece.uid, card_id=piece.card_id, origin=old, destination=zone)
        self.arm_infinity_endgame()

    def infinity_rules(self):
        params = self.objective['setup_instructions']['params']
        return params if self.number == 7 and 'empty_deck_final_rounds' in params else None

    def arm_infinity_endgame(self):
        rules = self.infinity_rules()
        if rules and self.round and not self.zones['DECK'] and self.infinity_exhausted_round is None:
            self.infinity_exhausted_round = self.round
            self.emit('unravelling', deadline=self.infinity_deadline())

    def infinity_deadline(self):
        rules = self.infinity_rules()
        if rules and self.infinity_exhausted_round is not None:
            return self.infinity_exhausted_round + rules['empty_deck_final_rounds']
        return None

    def condition(self, spec, source, context):
        kind, p = spec['condition_type'], spec.get('params', {})
        event = context.get('event_card') or context.get('sacrificed') or context.get('tapped')
        if kind == 'IS_FIRST_MEMORY_IN_PLAY': return self.fm_in('IN_PLAY')
        if kind == 'IS_FIRST_MEMORY_IN_DISCARD': return self.fm_in('DISCARD')
        if kind == 'IS_FIRST_MEMORY': return source is not None and source.uid == self.first_memory
        if kind == 'IS_MOVING_FROM_ZONE': return context.get('origin') == p['zone']
        if kind == 'IS_MOVING_TO_ZONE': return context.get('destination') == p['zone']
        if kind == 'EVENT_CARD_IS_TYPE': return event is not None and self.definition(event)['card_type'] == p['card_type']
        if kind == 'EVENT_CARD_IS_FM': return event is not None and event.uid == self.first_memory
        if kind == 'THIS_CARD_IS_TAPPED': return source is not None and source.tapped
        if kind == 'DECK_SIZE_LE': return len(self.zones['DECK']) <= p['count']
        if kind == 'HAS_COUNTER_TYPE_VALUE_GE': return source is not None and source.counters.get(p['counter_type'], 0) >= p['amount']
        raise EngineError(f'Unhandled condition {kind}')

    def effects(self, source, trigger, context=None):
        context = {} if context is None else context
        for effect in self.definition(source)['effect_logic_list']:
            if effect['trigger'] == trigger and all(self.condition(c, source, context) for c in effect.get('conditions', [])):
                self.resolve(effect['actions'], source, context)

    def broadcast(self, trigger, context):
        listeners = sorted(self.pieces_in('IN_PLAY'), key=lambda p: p.entry_order)
        for p in listeners:
            if p.zone != 'IN_PLAY': continue
            if trigger == 'WHEN_OTHER_CARD_LEAVES_PLAY' and p is context.get('event_card'): continue
            self.effects(p, trigger, context)
        if trigger == 'WHEN_YOU_SACRIFICE_TOY':
            for source_id, effect in list(self.temp_effects):
                self.resolve(effect['actions'], self.pieces[source_id], context)

    def move(self, piece, destination, reason='effect', source=None, prevent=True):
        if piece is None: return False
        origin = piece.zone
        if origin == destination: return False
        context = {'event_card': piece, 'origin': origin, 'destination': destination,
                   'cancelled': False, 'reason': reason}
        guard = (piece.uid, origin, destination)
        if guard in self._moving:
            raise EngineError('Recursive zone replacement cycle')
        self._moving.add(guard)
        try:
            if prevent and not self._cost_mode:
                self.effects(piece, 'BEFORE_THIS_CARD_MOVES_ZONES', context)
                if context['cancelled']: return False
                if origin == 'IN_PLAY':
                    if piece.uid not in self.echo_prevented:
                        self.effects(piece, 'BEFORE_THIS_CARD_LEAVES_PLAY', context)
                        if context['cancelled']:
                            self.echo_prevented.add(piece.uid); return False
                    if self.number == 5 and piece.uid == self.first_memory and not self.fm_prevention_used and self.yes('first_memory_prevention', context):
                        self.fm_prevention_used = True; self.gain_memory(1); return False
                    for protector in list(self.pieces_in('IN_PLAY')):
                        if protector.uid != piece.uid and protector.protected == piece.uid:
                            self.effects(protector, 'WHEN_PROTECTED_TOY_WOULD_LEAVE_PLAY', context)
                            if context['cancelled']: return False
            if origin == 'IN_PLAY' and piece.exile_on_leave:
                destination = 'EXILE'
            age = max(1, self.turn - piece.entered + 1)
            self._raw_move(piece, destination)
            if destination == 'EXILE':
                piece.exiled_by = source.uid if source else None
                if self.number == 8 and self.first_memory is None and source and source.card_id == 'TCRIT006' and self.definition(piece)['card_type'] == 'TOY':
                    self.first_memory = piece.uid
                    self.emit('first_memory', card=piece.uid)
            if origin == 'IN_PLAY':
                self.left_this_turn.add(piece.uid)
                if self.definition(piece)['card_type'] == 'TOY' and self.turn:
                    self.awaiting_reentry.add(piece.uid)
                self.effects(piece, 'ON_LEAVE_PLAY', context)
                self.broadcast('WHEN_OTHER_CARD_LEAVES_PLAY', context)
                if reason == 'sacrifice' and self.definition(piece)['card_type'] == 'TOY':
                    self.progress['sacrifices'] += 2 if self.number == 7 and piece.uid == self.first_memory else 1
                    self.broadcast('WHEN_YOU_SACRIFICE_TOY', {**context, 'sacrificed': piece, 'age': age})
            if origin == 'DISCARD' and piece.zone == 'HAND' and self.definition(piece)['card_type'] == 'TOY':
                self.progress['returned'].add(piece.card_id)
                if self.number == 4 and piece.uid == self.first_memory: self.gain_memory(1)
            if destination == 'IN_PLAY':
                if origin == 'DISCARD' and self.definition(piece)['card_type'] == 'TOY':
                    self.progress['reanimations_total'] += 1
                    self.progress['reanimated'].add(piece.card_id)
                    if piece.uid == self.first_memory: self.progress['fm_reanimated'] += 1
                self.entrance(piece, origin)
            return True
        finally:
            self._moving.remove(guard)

    def entrance(self, piece, origin):
        # "Play" effects on permanents are their printed entrance effects.
        game_count = None
        if self.turn and piece.uid in self.awaiting_reentry:
            self.awaiting_reentry.remove(piece.uid)
            game_count = self.progress['game_loops'].get(piece.uid, 0) + 1
            self.progress['game_loops'][piece.uid] = game_count
        if self.turn and piece.uid in self.left_this_turn and self.definition(piece)['card_type'] == 'TOY':
            self.left_this_turn.discard(piece.uid)
            count = self.progress['loops'].get(piece.uid, 0) + 1
            self.progress['loops'][piece.uid] = count
            if self.number == 4 and self.objective['primary_win_condition']['component_type'] == 'LOOP_TOY_X_TIMES_IN_TURN' and count > 2:
                self.gain_memory(1)
        if self.number == 4 and self.objective['primary_win_condition']['component_type'] == 'LOOP_TOY_X_TIMES_GAME' and game_count is not None and game_count > 2:
            self.gain_memory(1)
        context = {'event_card': piece, 'origin': origin}
        self.effects(piece, 'ON_PLAY', context)
        self.effects(piece, 'ON_PLAY_AND_BEGIN_PLAYER_TURN', context)
        if piece.evolved: self.gain_spirits(piece.evolved)
        if origin == 'DISCARD':
            self.effects(piece, 'ON_ENTER_PLAY_FROM_DISCARD', context)
            self.broadcast('WHEN_CARD_ENTERS_PLAY_FROM_DISCARD', context)

    def draw(self, amount, setup=False):
        if self.number == 4 and not setup:
            amount = min(amount, max(0, 1 - self.drawn_this_turn))
        for _ in range(amount):
            if not self.zones['DECK']: break
            self.move(self.pieces[self.zones['DECK'][0]], 'HAND')
            if not setup: self.drawn_this_turn += 1

    def gain_memory(self, amount):
        self.memory += amount; self.emit('resource', resource='memory', delta=amount)

    def spend_memory(self, amount):
        if amount > self.memory: raise EngineError('Unpaid Memory cost')
        self.memory -= amount; self.progress['memory_spent'] += amount
        self.emit('resource', resource='memory', delta=-amount)

    def gain_spirits(self, amount):
        if any(p.card_id == 'TCTOY013' and p.tapped for p in self.pieces_in('IN_PLAY')):
            self.gain_memory(amount); return 0
        self.spirits += amount; self.progress['spirits'] += amount
        self.emit('resource', resource='spirits', delta=amount)
        return amount

    def sacrifice_spirit(self, amount=1, forced=False):
        if self.number == 3 and not forced: return False
        if forced and self.protect_spirits: return False
        n = min(amount, self.spirits); self.spirits -= n
        self.empowered = min(self.empowered, self.spirits)
        self.emit('resource', resource='spirits', delta=-n)
        return n > 0

    def mana_cost(self, piece):
        value = self.definition(piece)['cost']
        if piece.zone == 'HAND': value += piece.hand_tax
        if self.number == 6 and self.fm_in('IN_PLAY') and self.definition(piece)['card_type'] != 'TOY': value -= 1
        return max(0, value)

    def cost_options(self, source, costs):
        """Enumerate complete payments before mutation; encode target IDs and mana."""
        options = [()]
        for cost in costs:
            kind, p = cost['cost_type'], cost.get('params', {})
            if kind in ('PAY_MANA', 'MANA'):
                candidates = [('mana', p.get('amount', 1))]
            elif kind == 'TAP_THIS_CARD':
                candidates = [('tap', source.uid)] if not source.tapped and source.zone == 'IN_PLAY' else []
            elif kind == 'SACRIFICE_THIS_CARD':
                candidates = [('sacrifice', source.uid)] if source.zone == 'IN_PLAY' else []
            else:
                zone = 'HAND' if kind == 'DISCARD_FROM_HAND' else 'IN_PLAY'
                pieces = [c for c in self.pieces_in(zone, p.get('filter_card_type'))
                          if not (p.get('exclude_self') and c.uid == source.uid)
                          and not (p.get('must_be_untapped') and c.tapped)]
                verb = 'discard' if zone == 'HAND' else 'tap' if kind == 'TAP_CARD_IN_PLAY' else 'sacrifice'
                candidates = [(verb, c.uid) for c in pieces]
            options = [old + (new,) for old in options for new in candidates]
        valid = []
        for payment in options:
            mana = sum(v for k, v in payment if k == 'mana')
            available = self.mana + (self.restricted_mana if source.uid == self.first_memory else 0)
            keys = [(k, v) for k, v in payment if k != 'mana']
            if mana <= available and len(keys) == len(set(keys)):
                valid.append(payment)
        return valid

    def play_actions(self, piece, kind='play', free=False):
        d = self.definition(piece)
        cost = 0 if free else self.mana_cost(piece)
        available = self.mana + (self.restricted_mana if d['card_type'] == 'TOY' else 0)
        if cost > available: return []
        additional = [c for e in d['effect_logic_list'] if e['trigger'] == 'ON_PLAY' for c in e.get('activation_costs', [])]
        options = self.cost_options(piece, additional)
        return [Action(kind, piece.uid, free=free, payment=p) for p in options]

    def legal_actions(self):
        if self.outcome: return []
        actions = [Action('pass')]
        for piece in self.pieces_in('HAND'):
            actions += self.play_actions(piece)
            if self.definition(piece)['card_type'] == 'TOY' and not self.free_toy_used:
                actions += self.play_actions(piece, 'free_toy', True)
        for piece in self.pieces_in('IN_PLAY'):
            for index, e in enumerate(self.definition(piece)['effect_logic_list']):
                if e['trigger'] not in ('ACTIVATED_ABILITY', 'TAP_ABILITY'): continue
                if e.get('is_once_per_turn') and (piece.uid, index) in self.used_abilities: continue
                if not all(self.condition(c, piece, {}) for c in e.get('conditions', [])): continue
                for payment in self.cost_options(piece, e.get('activation_costs', [])):
                    actions.append(Action('ability', piece.uid, index, payment=payment))
            if piece.animated and not piece.tapped: actions.append(Action('animated', piece.uid))
            if piece.card_id == 'TCTOY013' and not piece.tapped: actions.append(Action('shadow_tap', piece.uid))
        if self.empowered and self.spirits and self.number != 3: actions.append(Action('spirit_memory'))
        limit = 2 if self.number == 8 else 1
        flash_cost = 0 if self.number == 7 else 1
        if self.number >= 3 and self.flashback_used < limit and self.memory >= flash_cost:
            for p in self.pieces_in('DISCARD'): actions += self.play_actions(p, 'flashback', True)
        if self.number >= 4 and self.evolve_used < limit and self.fm_in('IN_PLAY') and self.pieces[self.first_memory].evolved < limit and self.memory >= (1 if self.number == 7 else 2):
            actions.append(Action('evolve', self.first_memory))
        if self.number == 6 and not self.discard_play_used:
            for p in self.pieces_in('DISCARD'): actions += self.play_actions(p, 'discard_play')
        rules = self.infinity_rules()
        if (rules and self.infinity_exhausted_round is not None and not self.infinity_stitch_used
                and self.memory >= rules['last_stitch_memory_cost']):
            actions += [Action('last_stitch', p.uid) for p in self.pieces_in('DISCARD')
                        if self.definition(p)['card_type'] in ('TOY', 'RITUAL')]
        search = self.objective['setup_instructions']['params'].get('conditional_deck_search')
        if search and not getattr(self, 'searched', False):
            allowed = self.turn < search.get('condition_before_turn', 999) and self.turn == search.get('condition_on_turn', self.turn)
            if allowed and any(p.card_id == search['card_id_or_name_to_search'] for p in self.pieces_in('DECK')):
                actions.append(Action('search'))
        return actions

    def pay(self, source, payment):
        context = {}
        self._cost_mode = True  # Costs cannot be waived by optional leave prevention.
        try:
            for kind, value in payment:
                if kind == 'mana':
                    self.spend_mana(value, source.uid == self.first_memory)
                else:
                    piece = self.pieces[value]
                    if kind == 'tap':
                        piece.tapped = True; context['tapped'] = piece
                    elif kind == 'sacrifice':
                        context['sacrificed'] = piece; context['age'] = max(1, self.turn - piece.entered + 1)
                        self.move(piece, 'DISCARD', 'sacrifice')
                    elif kind == 'discard': self.move(piece, 'DISCARD', 'cost')
        finally:
            self._cost_mode = False
        return context

    def spend_mana(self, value, restricted_allowed=False):
        restricted = min(value, self.restricted_mana) if restricted_allowed else 0
        if value - restricted > self.mana: raise EngineError('Unpaid mana cost')
        self.restricted_mana -= restricted; self.mana -= value - restricted

    def play(self, piece, free=False, payment=(), origin_action='play'):
        origin = piece.zone
        d = self.definition(piece)
        if not free: self.spend_mana(self.mana_cost(piece), d['card_type'] == 'TOY')
        context = self.pay(piece, payment)
        if d['card_type'] == 'TOY': self.progress['toys'].add(piece.card_id)
        else:
            self.progress['turn_spells'].add(piece.card_id); self.progress['spells'].add(piece.card_id)
        if origin == 'EXILE': self.progress['exile_plays'] += 1
        if origin == 'DISCARD': self.broadcast('WHEN_CARD_PLAYED_FROM_DISCARD_PILE', {'event_card': piece})
        if d['card_type'] in ('TOY', 'RITUAL'):
            if origin_action == 'flashback': piece.exile_on_leave = True
            self.move(piece, 'IN_PLAY')
        else:
            self.move(piece, 'BEING_CAST')
            before = self.progress['spirits']
            self.effects(piece, 'ON_PLAY', context)
            if piece.card_id == 'TCSPL003':
                goal = self.objective['primary_win_condition']['params']
                self.progress['storm_event'] |= self.storm >= goal.get('min_storm_count', 5) and self.progress['spirits'] - before >= goal.get('min_spirits_to_create_by_spell', 6)
            self.move(piece, 'EXILE' if origin_action == 'flashback' else 'DISCARD')
        if d['card_type'] != 'TOY': self.storm += 1
        self.emit('played', card=piece.uid, card_id=piece.card_id, origin=origin, free=free)

    def apply(self, action):
        if action not in self.legal_actions(): raise ValueError('Action is not legal in the current state')
        if self.trace_enabled: self.action_history.append(action.to_dict())
        self.action_count += 1
        self.emit('action', action=action.to_dict())
        p = self.pieces.get(action.card)
        if action.kind == 'pass': return
        if action.kind in ('play', 'free_toy', 'flashback', 'discard_play'):
            if action.kind == 'free_toy': self.free_toy_used = True
            if action.kind == 'flashback':
                self.flashback_used += 1; self.spend_memory(0 if self.number == 7 else 1)
            if action.kind == 'discard_play': self.discard_play_used += 1
            self.play(p, action.free, action.payment, action.kind)
        elif action.kind == 'ability':
            effect = self.definition(p)['effect_logic_list'][action.effect]
            self.used_abilities.add((p.uid, action.effect))
            context = self.pay(p, action.payment)
            for cost in effect.get('activation_costs', []):
                bonus = cost.get('params', {}).get('is_fm_sacrificed_bonus_action')
                if bonus and context.get('sacrificed') and context['sacrificed'].uid == self.first_memory:
                    self.resolve([bonus], p, context)
            self.resolve(effect['actions'], p, context)
        elif action.kind == 'animated': p.tapped = True; self.gain_spirits(1)
        elif action.kind == 'shadow_tap': p.tapped = True
        elif action.kind == 'spirit_memory':
            self.empowered -= 1; self.sacrifice_spirit(); self.gain_memory(1)
        elif action.kind == 'evolve':
            self.spend_memory(1 if self.number == 7 else 2); self.evolve_used += 1; p.evolved += 1
        elif action.kind == 'last_stitch':
            self.spend_memory(self.infinity_rules()['last_stitch_memory_cost'])
            self.infinity_stitch_used = True
            self.move(p, 'HAND')
        elif action.kind == 'search':
            self.searched = True
            cid = self.objective['setup_instructions']['params']['conditional_deck_search']['card_id_or_name_to_search']
            p = next(c for c in self.pieces_in('DECK') if c.card_id == cid)
            self.move(p, 'HAND'); self.rng.shuffle(self.zones['DECK'])
        self.check_win()
        self.assert_invariants()

    def action_score(self, action):
        if action.kind == 'pass': return -1
        if action.kind == 'last_stitch':
            piece = self.pieces[action.card];definition = self.definition(piece)
            score = self.card_value(piece)
            toys = len(self.pieces_in('IN_PLAY', 'TOY'))
            rituals = len(self.pieces_in('IN_PLAY', 'RITUAL'))
            if definition['card_type'] == 'RITUAL' and toys >= 3 and rituals < 2: score += 100
            if definition['card_type'] == 'TOY' and toys < 3:
                score += 30
                if piece.card_id == 'TCTOY003' and len(self.pieces_in('DISCARD', 'TOY')) > 1: score += 50
            if not self.play_actions(piece): score -= 40
            return score
        if action.kind == 'search': return 25
        if action.kind == 'shadow_tap': return 4 if self.number in (5, 8) and self.memory < 2 else -2
        if action.kind == 'spirit_memory': return 3 if self.memory < 2 and self.number in (4, 5, 7, 8) else -2
        if action.kind == 'evolve': return 2 if self.number in (1, 2, 3) else -2
        p = self.pieces.get(action.card)
        score = self.card_value(p) if p else 0
        if action.kind in ('play', 'free_toy', 'flashback', 'discard_play'):
            score -= (0 if action.free else self.mana_cost(p)) * 1.5
            if action.kind == 'free_toy': score += 8
            if self.number == 1 and p.card_id not in self.progress['toys'] and self.definition(p)['card_type'] == 'TOY': score += 10
            if self.number == 6 and p.card_id not in self.progress['turn_spells'] and self.definition(p)['card_type'] != 'TOY': score += 10
            if p.card_id == 'TCSPL003': score += self.storm * 4 - (12 if self.storm < 2 else 0)
            if p.card_id == 'TCTOY003' and not self.pieces_in('DISCARD', 'TOY'): score -= 12
            if p.card_id == 'TCSPL009' and not self.memory: score -= 12
        for kind, uid in action.payment:
            if kind == 'sacrifice':
                score -= self.card_value(self.pieces[uid]) * .6
                if self.number in (4, 5, 7): score += 7
            elif kind == 'discard': score -= self.card_value(self.pieces[uid]) * .4
        if action.kind == 'ability' and p.card_id == 'TCRIT006' and not self.zones['EXILE']: score = -3
        if action.kind == 'ability' and p.card_id == 'TCTOY013' and self.creep_skips: score = -3
        return score

    def decide(self, actions):
        if self.policy == 'random_ai': return self.ai_rng.choice(actions)
        if self.policy == 'greedy_ai':
            candidates = [a for a in actions if a.kind == 'free_toy'] or [a for a in actions if a.kind != 'pass']
            return self.ai_rng.choice(candidates) if candidates else actions[0]
        score_action = self.tactical_score if self.policy == 'tactical_ai' else self.tactical_score_v2 if self.policy == 'tactical_v2_ai' else self.tactical_score_v1 if self.policy == 'tactical_v1_ai' else lambda a, _: self.action_score(a)
        scores = [(score_action(a, actions), a) for a in actions]
        if self.policy in ('scoring_ai', 'tactical_ai', 'tactical_v2_ai') and self.number == 3:
            # The FM Keeper + Dirge loop can generate unbounded Memory. Once
            # enough is banked for the remaining Spirit goal and Flashback,
            # prefer another action or pass instead of farming until a budget.
            needed = max(1, self.objective['primary_win_condition']['params']['spirits_needed'] - self.spirits) + 1
            if self.memory >= needed:
                scores = [(-3 if a.kind == 'ability' and a.card == self.first_memory and self.pieces[a.card].card_id == 'TCTOY009' else s, a) for s, a in scores]
        best = max(s for s, _ in scores)
        chosen = self.ai_rng.choice([a for s, a in scores if s == best])
        if self.policy == 'tactical_ai' and self.number == 5:
            self.emit('route', **self.threadbare_route())
        if self.policy in ('tactical_ai', 'tactical_v1_ai', 'tactical_v2_ai'):
            self.emit('decision', policy=self.policy, selected=chosen.to_dict(),
                      alternatives=[{'action': a.to_dict(), 'score': s} for s, a in scores])
        return chosen

    def tactical_choice_v1(self, candidates, purpose, optional):
        """Use offered, visible candidates only; no deck order or future RNG access.

        This is an objective-aware heuristic, not a search or expert policy.
        Search/setup effects may explicitly offer deck candidates to the player.
        """
        if purpose == 'first_memory' and self.number in (4, 5, 7):
            return min(candidates, key=lambda p: (p.card_id != 'TCTOY001', self.definition(p)['cost'], p.uid))
        if purpose == 'sacrifice' and optional:
            # Memory Loop must return a *different* Toy to justify the sacrifice.
            candidates = [p for p in candidates if any(q.uid != p.uid for q in self.pieces_in('DISCARD', 'TOY'))]
            if self.number == 7 and len(self.pieces_in('IN_PLAY', 'TOY')) <= 3:
                goal = self.objective['alternative_win_condition']['params']['toys_needed']
                candidates = [p for p in candidates if self.progress['sacrifices'] + (2 if p.uid == self.first_memory else 1) >= goal]
            if not candidates: return None

        def value(p):
            score = self.card_value(p)
            if self.number == 2:
                if p.card_id == 'TCSPL003': score += 35
                elif self.definition(p)['card_type'] != 'TOY': score += 8 - self.definition(p)['cost'] * 2
            if self.number == 4:
                score += self.progress['game_loops'].get(p.uid, 0) * 20
                if p.uid in self.awaiting_reentry: score += 15
            if self.number == 5 and p.uid == self.first_memory:
                score += 50
            if self.number == 7 and self.definition(p)['card_type'] == 'TOY': score += 12
            return score

        if purpose == 'sacrifice' and self.number in (4, 5):
            # Sacrifice the Toy we intend to recover again, including cost-paid targets.
            return max(candidates, key=lambda p: (value(p), -p.uid))
        if purpose in ('discard', 'exile', 'sacrifice'):
            return min(candidates, key=lambda p: (value(p), p.uid))
        return max(candidates, key=lambda p: (value(p), -p.uid))

    def tactical_score_v1(self, action, actions):
        """Rank known legal actions by goal progress, resource use and sequencing.

        Only hand/public board, current counters and authorized legal actions are
        inspected. No hidden deck identities/order or random generator state is read.
        """
        score = self.action_score(action)
        if action.kind == 'pass': return score
        p = self.pieces.get(action.card)
        if not p: return score
        d = self.definition(p)
        casting = action.kind in ('play', 'free_toy', 'flashback', 'discard_play')
        if casting:
            # A costly card is not automatically a better play; spend cheap enablers first.
            score -= (0 if action.free else self.mana_cost(p))
            if d['card_type'] == 'TOY':
                score += 5
            elif self.number in (2, 6):
                score += 12
            if p.card_id == 'TCSPL003':
                others = [a for a in actions if a.card and a.card != p.uid and
                          a.kind in ('play', 'flashback', 'discard_play') and
                          self.definition(self.pieces[a.card])['card_type'] != 'TOY']
                primary = self.objective['primary_win_condition']['params']
                if self.number == 2 and self.storm >= primary['min_storm_count']:
                    return score + 150
                if self.number == 2 and self.progress['spirits'] + 1 + self.storm >= self.objective['alternative_win_condition']['params']['spirits_needed']:
                    return score + 100
                if others: return -40
                # Outside the Storm scenario there is no reason to hoard the last cast forever.
                if self.number != 2 or self.round >= self.objective['nightfall_turn']:
                    score += 20
            if self.number in (4, 5) and p.card_id == 'TCRIT001':
                if self.pieces_in('IN_PLAY', 'TOY'): score += 22
            if self.number in (4, 5) and p.card_id == 'TCTOY003' and self.pieces_in('DISCARD', 'TOY'):
                score += 25
            if self.number == 4 and p.uid in self.awaiting_reentry:
                score += 20 + self.progress['game_loops'].get(p.uid, 0) * 10
            if self.number == 5 and p.uid == self.first_memory and p.zone == 'DISCARD': score += 70
            if p.card_id == 'TCSPL004' and not self.zones['DISCARD']: score -= 25
            if p.card_id == 'TCSPL009' and not self.memory and self.number != 2: score -= 20
        if action.kind == 'ability' and p.card_id == 'TCRIT001' and self.number in (4, 5):
            score += 35
            targets = [self.pieces[uid] for kind, uid in action.payment if kind == 'sacrifice']
            for target in targets:
                if self.number == 4: score += self.progress['game_loops'].get(target.uid, 0) * 20
                if self.number == 5 and target.uid == self.first_memory: score += 60
        if self.number == 7:
            # Prefer preserving a possible empty-deck board over unproductive sacrifice.
            toys = len(self.pieces_in('IN_PLAY', 'TOY'))
            goal = self.objective['alternative_win_condition']['params']['toys_needed']
            gained = sum(2 if uid == self.first_memory else 1 for kind, uid in action.payment if kind == 'sacrifice' and self.definition(self.pieces[uid])['card_type']=='TOY')
            if gained and self.progress['sacrifices'] + gained < goal and toys <= 3:
                score -= 45
        return score

    def threadbare_recovery_value_v2(self, piece):
        """Value an offered reanimation target against both public win counters."""
        q = self.progress
        primary = self.objective['primary_win_condition']['params']['reanimations_needed']
        alternative = self.objective['alternative_win_condition']['params']['toys_needed']
        fresh = piece.card_id not in q['reanimated']
        if piece.uid == self.first_memory and q['fm_reanimated'] + 1 >= primary: return 1000
        if fresh and len(q['reanimated']) + 1 >= alternative: return 950
        score = self.card_value(piece) + (18 if fresh else 0)
        if piece.card_id == 'TCTOY003' and any(p.uid != piece.uid for p in self.pieces_in('DISCARD', 'TOY')):
            score += 20  # A visible Plushcaller target can recover another Toy on entry.
        if piece.uid == self.first_memory: score += 12 if q['fm_reanimated'] == 0 else 6
        return score

    def threadbare_prevention_v2(self, context):
        """Keep the one-use protection unless a visible discard-recovery line exists."""
        if not context or context.get('destination') != 'DISCARD': return True
        fm = self.pieces.get(self.first_memory)
        if not fm or fm.exile_on_leave: return True
        # A legal held Plushcaller, or a ready Cuddles with another Toy to pay,
        # supplies a current recovery route. Unknown future draws are not assumed.
        for action in self.legal_actions():
            p = self.pieces.get(action.card)
            if not p: continue
            if p.card_id == 'TCTOY003' and p.zone == 'HAND' and action.kind in ('play', 'free_toy'): return False
            if p.card_id == 'TCRIT001' and action.kind == 'ability' and any(kind == 'sacrifice' and uid != self.first_memory for kind, uid in action.payment): return False
        return True

    def tactical_choice_v2(self, candidates, purpose, optional):
        if self.number != 5: return self.tactical_choice_v1(candidates, purpose, optional)
        if purpose == 'first_memory':
            # Preserve a useful entrance/recovery engine, rather than always choosing Cow.
            return max(candidates, key=lambda p: (self.card_value(p), -p.uid))
        if purpose == 'reanimate':
            return max(candidates, key=lambda p: (self.threadbare_recovery_value(p), -p.uid))
        if purpose == 'sacrifice' and optional:
            candidates = [p for p in candidates if any(q.uid != p.uid for q in self.pieces_in('DISCARD', 'TOY'))]
            if not candidates: return None
        if purpose in ('sacrifice', 'discard', 'exile'):
            # Avoid cashing in the recovery engine just because it is First Memory.
            return min(candidates, key=lambda p: (self.card_value(p), p.uid))
        return max(candidates, key=lambda p: (self.card_value(p), -p.uid))

    def tactical_score_v2(self, action, actions):
        if self.number != 5: return self.tactical_score_v1(action, actions)
        score = self.action_score(action)
        if action.kind == 'pass': return score
        p = self.pieces.get(action.card)
        if not p: return score
        if action.kind in ('play', 'free_toy', 'flashback', 'discard_play'):
            if p.zone == 'DISCARD' and self.definition(p)['card_type'] == 'TOY':
                score += self.threadbare_recovery_value(p) * .3
            if p.card_id == 'TCTOY003' and self.pieces_in('DISCARD', 'TOY'):
                score += 16 + max(self.threadbare_recovery_value(t) for t in self.pieces_in('DISCARD', 'TOY')) * .2
        if action.kind == 'ability' and p.card_id == 'TCRIT001':
            targets = [self.pieces[uid] for kind, uid in action.payment if kind == 'sacrifice']
            eligible = self.pieces_in('DISCARD', 'TOY') + [t for t in targets if not t.exile_on_leave]
            if eligible: score += 15 + max(self.threadbare_recovery_value(t) for t in eligible) * .3
            for t in targets:
                if t.exile_on_leave: score -= 20
        return score

    def threadbare_route(self, context=None):
        """Recognize a visible Cuddles recurrence line; never assume future draws.

        Future base mana and once-per-turn reset are public rules, not forecasts
        from the environment RNG. A ritual must be parkable in play or retainable
        in a protected hand slot with an affordable next-turn recast.
        """
        fallback = {'route': 'alternative', 'reason': 'No secured visible recurrence engine.'}
        if self.number != 5: return fallback
        fm = self.pieces.get(self.first_memory)
        if not fm or fm.zone not in ('IN_PLAY', 'DISCARD') or fm.exile_on_leave:
            return {**fallback, 'reason': 'First Memory unavailable or marked for exile.'}
        if fm.card_id not in {'TCTOY001','TCTOY002','TCTOY003','TCTOY005','TCTOY007','TCTOY009'}:
            return {**fallback, 'reason': 'First Memory entrance is outside the conservative recurrence model.'}
        count = self.progress['fm_reanimated']
        goal = self.objective['primary_win_condition']['params']['reanimations_needed']
        if not 0 < count < goal:
            return {**fallback, 'reason': 'Establish a first reanimation before committing.'}
        needed = goal - count
        source = self.pieces.get((context or {}).get('source'))
        in_reanimation = source is not None and source.card_id == 'TCRIT001'
        for ritual in self.pieces_in('IN_PLAY') + self.pieces_in('HAND'):
            if ritual.card_id != 'TCRIT001' or ritual.exile_on_leave: continue
            used = (ritual.uid, 0) in self.used_abilities
            inflight = in_reanimation and source.uid == ritual.uid
            ready = not used or inflight
            held_cost = self.mana_cost(ritual)
            if ritual.zone == 'HAND' and not inflight and held_cost > self.mana:
                # The next base mana and hand tax are known. Reserve an otherwise
                # usable engine for that turn rather than inventing a future draw.
                first_cost = held_cost + (1 if self.round + 1 >= 4 else 0)
                if self.round + 1 < first_cost: continue
                ready = False
            if fm.zone == 'DISCARD' and not inflight and not self.pieces_in('IN_PLAY', 'TOY'): continue
            first_round = self.round if ready else self.round + 1
            if first_round + needed - 1 > self.objective['nightfall_turn']: continue
            # Replay tax clears when the ritual leaves hand; its bounce cost is known.
            bounce_cost = self.definition(ritual)['cost'] + self.cost_increase
            mana_after_cast = self.mana - (held_cost if ritual.zone == 'HAND' and not used else 0)
            parkable = (ritual.zone == 'IN_PLAY' and used) or mana_after_cast >= bounce_cost
            # Plushcaller FM can add one secondary reanimation per entrance. Use
            # that conservative hand-limit estimate instead of assuming free space.
            entries = 2 if fm.card_id == 'TCTOY003' else 1
            pending_secondary = 1 if source is not None and source.card_id == 'TCTOY003' else 0
            projected_entries = pending_secondary + (entries if needed > 1 or ready else 0)
            hand_room = 7 - self.progress['reanimations_total'] - projected_entries
            next_round = self.round + 1
            next_cost = bounce_cost + (1 if next_round >= 4 else 0)
            retainable = hand_room >= 1 and next_round >= next_cost
            if needed > (1 if ready else 0) and not (parkable or retainable): continue
            return {'route': 'primary', 'reason': 'Visible Cuddles, safe First Memory and affordable recurrence before Nightfall.',
                    'engine': ritual.uid, 'returns_needed': needed, 'ready_this_turn': ready,
                    'parkable': parkable, 'protected_hand_slot': retainable}
        return fallback

    def threadbare_recovery_value(self, piece, context=None):
        base = self.threadbare_recovery_value_v2(piece)
        if self.policy != 'tactical_ai' or self.number != 5: return base
        # Finish the primary immediately. A secured engine can justify deferring
        # an alternative target, with paired win preservation checked in the study.
        if base >= 950: return base
        if piece.uid == self.first_memory and self.threadbare_route(context)['route'] == 'primary': return 1100
        return base

    def threadbare_goodbye_finish(self, mana=None, fm_zone='IN_PLAY'):
        """Recognize a final-night fourth-design finish through Plushcaller.

        Goodbye returns First Memory to hand, so this is an alternative finish,
        not another First Memory reanimation. Reserve earlier turns for recurrence.
        """
        if self.number != 5 or self.round < self.objective['nightfall_turn']:
            return False
        if self.threadbare_route()['route'] == 'primary': return False
        fm = self.pieces.get(self.first_memory)
        if not fm or fm.zone != fm_zone or fm.card_id != 'TCTOY003' or fm.exile_on_leave:
            return False
        goal = self.objective['alternative_win_condition']['params']['toys_needed']
        if len(self.progress['reanimated']) != goal - 1: return False
        if not any(p.card_id not in self.progress['reanimated'] for p in self.pieces_in('DISCARD', 'TOY')):
            return False
        # Beloved Friend and Theater offer optional interventions. Decline them
        # only during this verified finish; unknown protection remains a blocker.
        if any(p.protected == fm.uid and p.card_id != 'TCTOY010' for p in self.pieces_in('IN_PLAY')):
            return False
        available = (self.mana if mana is None else mana) + self.restricted_mana
        return not self.free_toy_used or available >= self.definition(fm)['cost'] + self.cost_increase

    def threadbare_reserve_goodbye(self):
        """Keep a useful midgame Goodbye for the existing final-night finish.

        Only known body, discard targets and base mana/hand tax are considered.
        Opening turns, discard priorities and visible Cuddles lines stay intact.
        """
        nightfall = self.objective['nightfall_turn']
        if self.number != 5 or not 4 <= self.round < nightfall: return None
        fm = self.pieces.get(self.first_memory)
        if not fm or fm.zone != 'IN_PLAY' or fm.card_id != 'TCTOY003' or fm.exile_on_leave:
            return None
        if len(self.progress['reanimated']) != self.objective['alternative_win_condition']['params']['toys_needed'] - 1:
            return None
        if not any(p.card_id not in self.progress['reanimated'] for p in self.pieces_in('DISCARD', 'TOY')):
            return None
        if any(p.card_id == 'TCRIT001' for p in self.pieces_in('HAND') + self.pieces_in('IN_PLAY')):
            return None
        # Beloved Friend's optional protection can be declined at the verified
        # final-night finish, so it need not invalidate keeping Goodbye now.
        if any(p.protected == fm.uid and p.card_id != 'TCTOY010' for p in self.pieces_in('IN_PLAY')):
            return None
        future_tax = max(0, nightfall - max(3, self.round))
        for p in self.pieces_in('HAND'):
            if p.card_id == 'TCSPL010' and self.mana_cost(p) + future_tax <= nightfall:
                return p.uid
        return None

    def threadbare_goodbye_resolving(self):
        return (any(p.card_id == 'TCSPL010' for p in self.pieces_in('BEING_CAST'))
                and self.threadbare_goodbye_finish())

    def threadbare_prevention(self, context):
        if (self.policy == 'tactical_ai' and context and context.get('destination') == 'DISCARD'
                and self.threadbare_goodbye_resolving()):
            return False
        return self.threadbare_prevention_v2(context)

    def tactical_choice(self, candidates, purpose, optional, context=None):
        if (self.number == 4 and purpose == 'return'
                and self.objective['first_memory_setup']['component_type'] == 'CHOOSE_TOY_FROM_OPENING_HAND_PLACE_IN_DISCARD'):
            # Wisp's accepted free replay can finish recurrence; otherwise a
            # fresh third hand-return design wins immediately, without a draw.
            free_replay = self.creep_happened and any(p.card_id == 'TCSPL004' for p in self.pieces_in('BEING_CAST'))
            primary = [p for p in candidates if self.definition(p)['card_type'] == 'TOY'
                       and free_replay and p.uid in self.awaiting_reentry
                       and self.progress['game_loops'].get(p.uid, 0) + 1 >= self.objective['primary_win_condition']['params']['toy_loops_needed']]
            if primary: return max(primary, key=lambda p: (self.card_value(p), -p.uid))
            fresh = [p for p in candidates if self.definition(p)['card_type'] == 'TOY' and p.card_id not in self.progress['returned']]
            if fresh and len(self.progress['returned']) + 1 >= self.objective['alternative_win_condition']['params']['toys_needed']:
                return max(fresh, key=lambda p: (self.card_value(p), -p.uid))
        if self.number != 5: return self.tactical_choice_v2(candidates, purpose, optional)
        if (purpose == 'sacrifice' and self.threadbare_goodbye_resolving()
                and self.pieces[self.first_memory] in candidates):
            self.emit('route', route='alternative', reason='Final-night Goodbye can replay Plushcaller for the fourth reanimated design.')
            return self.pieces[self.first_memory]
        route = self.threadbare_route(context)
        if purpose == 'reanimate':
            self.emit('route', choice=purpose, **route)
            if route['route'] == 'primary' and self.fm_in('IN_PLAY'):
                # A harmless already-counted secondary target keeps the alternative
                # as a backup while the known engine completes the primary line.
                safe_ids = {'TCTOY001','TCTOY002','TCTOY005','TCTOY007','TCTOY009'}
                repeats = [p for p in candidates if p.card_id in self.progress['reanimated'] and p.card_id in safe_ids]
                if repeats: return max(repeats,key=lambda p:(self.card_value(p),-p.uid))
            return max(candidates,key=lambda p:(self.threadbare_recovery_value(p,context),-p.uid))
        if purpose in ('discard','exile') and route['route'] == 'primary':
            expendable = [p for p in candidates if p.uid != route['engine']]
            if expendable: candidates = expendable
        return self.tactical_choice_v2(candidates,purpose,optional)

    def tactical_score(self, action, actions):
        score = self.tactical_score_v2(action,actions)
        if (self.number == 4 and self.objective['first_memory_setup']['component_type'] == 'CHOOSE_TOY_FROM_OPENING_HAND_PLACE_IN_DISCARD'):
            piece = self.pieces.get(action.card)
            if piece and piece.card_id == 'TCSPL004' and action.kind in ('play', 'flashback'):
                targets = self.pieces_in('DISCARD', 'TOY')
                primary = self.creep_happened and any(p.uid in self.awaiting_reentry and self.progress['game_loops'].get(p.uid, 0) + 1 >= self.objective['primary_win_condition']['params']['toy_loops_needed'] for p in targets)
                alternative = (len(self.progress['returned']) + 1 >= self.objective['alternative_win_condition']['params']['toys_needed']
                               and any(p.card_id not in self.progress['returned'] for p in targets))
                if primary or alternative: score += 600
            return score
        if self.number != 5 or action.kind == 'pass': return score
        if action.kind == 'play' and action.card == self.threadbare_reserve_goodbye():
            score -= 400  # Keep the visible final-night finish instead of cashing it in for Spirits.
        p = self.pieces.get(action.card)
        if (p and p.card_id == 'TCSPL010' and action.kind in ('play', 'flashback')
                and self.threadbare_goodbye_finish(self.mana - (0 if action.free else self.mana_cost(p)))):
            score += 600  # Take a visible late finish before spending the free Toy play.
        # Do not lock the recurring body into Flashback exile when a current
        # legal held Plushcaller can recover it without that restriction.
        if action.kind == 'flashback' and action.card == self.first_memory and self.progress['fm_reanimated'] < 2:
            callers = [a for a in actions if a.card != self.first_memory and a.kind in ('play','free_toy') and self.pieces[a.card].card_id == 'TCTOY003' and self.pieces[a.card].zone == 'HAND']
            if callers: score -= 200
        route = self.threadbare_route()
        if route['route'] != 'primary':
            # Break the fresh Keeper/Animator Flashback tie in favor of a
            # deterministic Memory source over compulsory random effects.
            # Keep other fallback rankings and secured recurrence unchanged.
            if (action.kind == 'flashback' and self.pieces[action.card].card_id == 'TCTOY009'
                    and 'TCTOY009' not in self.progress['reanimated']
                    and 'TCTOY012' not in self.progress['reanimated']
                    and any(a.kind == 'flashback' and self.pieces[a.card].card_id == 'TCTOY012'
                            and self.tactical_score_v2(a, actions) == score for a in actions)):
                score += .01
            return score
        p = self.pieces.get(action.card)
        if not p: return score
        if action.kind == 'flashback' and p.uid != self.first_memory and self.definition(p)['card_type'] == 'TOY':
            score -= 400  # Keep this one-use fallback while the known recurrence develops.
        if action.kind in ('play','free_toy') and p.card_id == 'TCTOY003' and self.fm_in('IN_PLAY'):
            score -= 250  # Avoid an unrelated reanimation chain cutting off the chosen route.
        if p.uid == route['engine']:
            if action.kind in ('play','flashback'): score += 180
            if action.kind == 'ability':
                score += 220
                if ('sacrifice',self.first_memory) in action.payment: score += 220
        if action.kind == 'flashback' and p.uid == self.first_memory and self.progress['fm_reanimated'] < 2:
            score -= 700  # Flashback would exile the needed recurring body later.
        if p.uid != route['engine'] and any(kind=='sacrifice' and uid in (self.first_memory,route['engine']) for kind,uid in action.payment):
            score -= 500
        return score

    def resolve(self, actions, source=None, context=None):
        context = {} if context is None else context
        self._event_depth += 1
        if self._event_depth > 60: raise EngineError('Effect recursion budget exceeded')
        try:
            for action in actions:
                params = action.get('params', {})
                # Wild Night repeats the smallest action explicitly targeting exiled FM.
                # A second zone move can fizzle after the first changed its zone.
                repeats = 2 if self.number == 8 and self.fm_in('EXILE') and params.get('card_to_return_id') == 'FIRST_MEMORY' else 1
                if repeats == 2: self.emit('wild_memory_double', effect=action['action_type'])
                for _ in range(repeats):
                    self.execute_effect(action['action_type'], params, source, context)
        finally:
            self._event_depth -= 1

    def execute_effect(self, kind, p, source, ctx):
        amount = p.get('amount', p.get('count', 1))
        event = ctx.get('event_card') or ctx.get('sacrificed') or ctx.get('tapped')
        if p.get('fm_doubles_effect_on_event_card') and event and event.uid == self.first_memory: amount *= 2
        fm = self.pieces.get(self.first_memory)
        self.emit('effect', effect=kind, source=source.uid if source else None)
        if kind == 'CREATE_SPIRIT_TOKENS':
            created = self.gain_spirits(amount)
            ctx['_created_spirits'] = ctx.get('_created_spirits', 0) + created
        elif kind == 'CREATE_MEMORY_TOKENS':
            if p.get('fm_bonus_if_protected_was_fm') and event and event.uid == self.first_memory:
                amount += p['fm_bonus_if_protected_was_fm']
            self.gain_memory(amount)
        elif kind == 'DRAW_CARDS': self.draw(amount)
        elif kind == 'ADD_MANA':
            if p.get('mana_restriction_tags'): self.restricted_mana += amount
            else: self.mana += amount
            self.progress['effect_mana'] += amount
        elif kind == 'BROWSE_DECK':
            viewed = [self.pieces[i] for i in self.zones['DECK'][:p.get('count', 1)]]
            if self.policy == 'random_ai': self.ai_rng.shuffle(viewed)
            else: viewed.sort(key=self.card_value, reverse=True)
            self.zones['DECK'][:len(viewed)] = [x.uid for x in viewed]
            self.emit('browse', cards=[x.uid for x in viewed])
        elif kind == 'CREATE_SPIRITS_FROM_STORM_COUNT':
            created = self.gain_spirits(self.storm * p.get('amount_per_storm', 1))
            ctx['_created_spirits'] = ctx.get('_created_spirits', 0) + created
        elif kind == 'EMPOWER_RECENTLY_CREATED_SPIRITS':
            # Replacement may have made Memory instead. Existing Spirits did
            # not come from this resolution and cannot receive its ability.
            created = min(p['count_to_empower'], ctx.get('_created_spirits', 0))
            self.empowered = min(self.spirits, self.empowered + created)
        elif kind == 'RETURN_THIS_CARD_TO_HAND': self.move(source, 'HAND')
        elif kind in ('CANCEL_IMPENDING_MOVE', 'CANCEL_IMPENDING_LEAVE_PLAY'): ctx['cancelled'] = True
        elif kind == 'RETURN_CARD_FROM_ZONE_TO_ZONE':
            target = fm if p.get('card_to_return_id') == 'FIRST_MEMORY' else source
            zones = p.get('from_zone_options', [p.get('from_zone')])
            if target and target.zone in zones:
                self.move(target, p['to_zone'])
        elif kind in ('CHOOSE_AND_REANIMATE_TOY_WITH_FM_BONUS', 'REANIMATE_TOY_FROM_DISCARD'):
            target = self.choose(self.pieces_in('DISCARD', 'TOY'), 'reanimate', context={'source': source.uid if source else None})
            if target:
                # Mark before entrance effects; a recursive bounce must respect the replacement.
                target.exile_on_leave = bool(p.get('apply_exile_if_leaves_play_unless_fm') and target.uid != self.first_memory)
                self.move(target, 'IN_PLAY')
                if target.uid == self.first_memory and p.get('fm_bonus_action'):
                    self.resolve([p['fm_bonus_action']], source, ctx)
            if p.get('fm_bonus_action_if_in_play_eot') and self.fm_in('IN_PLAY'):
                self.delayed_memory.append((self.first_memory, fm.entry_order))
        elif kind == 'PLACE_COUNTER_ON_CARD':
            if source and source.zone == 'IN_PLAY':
                source.counters[p['counter_type']] = source.counters.get(p['counter_type'], 0) + amount
                self.effects(source, 'WHEN_COUNTER_REACHES_THRESHOLD', ctx)
        elif kind == 'SACRIFICE_CARD_IN_PLAY':
            if source and source.zone == 'IN_PLAY': self.move(source, 'DISCARD', 'sacrifice')
        elif kind == 'PLAYER_CHOICE':
            choice = p['choice_type']
            if choice == 'DISCARD_CARD_OR_SACRIFICE_SPIRIT':
                discard = bool(self.zones['HAND']) and (not self.spirits or self.protect_spirits or self.number in (2, 3))
                if self.policy == 'random_ai' and self.zones['HAND'] and self.spirits:
                    discard = self.ai_rng.choice([True, False])
                if discard:
                    self.move(self.choose(self.pieces_in('HAND'), 'discard'), 'DISCARD')
                else: self.sacrifice_spirit(forced=True)
            elif choice in ('CHOOSE_TOY_TO_SACRIFICE', 'CHOOSE_TOY_TO_SACRIFICE_OPTIONAL'):
                target = self.choose(self.pieces_in('IN_PLAY', 'TOY'), 'sacrifice', choice.endswith('OPTIONAL'))
                if target and self.move(target, 'DISCARD', 'sacrifice'):
                    self.resolve(p.get('on_yes_actions', []), source, {**ctx, 'sacrificed': target})
            else:
                yes = self.yes(choice, context={**ctx, 'choice_id': p.get('choice_id'),
                                              'source': source.uid if source else None})
                if yes and choice == 'YES_NO_PAY_COST':
                    cost = p['cost_params'].get('amount', 1)
                    yes = self.mana >= cost
                    if yes: self.spend_mana(cost)
                self.resolve(p.get('on_yes_actions' if yes else 'on_no_actions', []), source, ctx)
        elif kind == 'SEARCH_DECK_FOR_TOY_INTERACTION':
            if self.fm_in('DISCARD') and self.yes('recover_first_memory'):
                self.move(fm, 'HAND'); self.free_play(fm)
            else:
                target = self.choose(self.pieces_in('DECK', 'TOY'), 'search')
                if target:
                    self.move(target, 'DECK_TOP')
                    if target.uid == self.first_memory: self.free_play(target)
        elif kind == 'CHOOSE_OTHER_TOY_TO_PROTECT':
            target = self.choose([x for x in self.pieces_in('IN_PLAY', 'TOY') if x.uid != source.uid], 'protect')
            source.protected = target.uid if target else None
        elif kind == 'SACRIFICE_THIS_CARD_TO_SAVE_OTHER':
            if source.zone == 'IN_PLAY' and self.move(source, 'DISCARD', 'sacrifice', prevent=False): ctx['cancelled'] = True
        elif kind == 'ROLL_DICE_SELECT_EFFECT':
            rolls = p.get('default_rolls', 1)
            if source.uid == self.first_memory and p.get('num_rolls_fm_bonus'): rolls = p['num_rolls_fm_bonus']['rolls']
            values = [self.rng.randint(1, 6) for _ in range(rolls)]
            roll = values[-1]
            if source.uid == self.first_memory and p.get('roll_modifier_fm_bonus') and self.yes('die_modifier'):
                roll += p['roll_modifier_fm_bonus']['modifier']
            self.emit('dice', card=source.uid, rolls=values, accepted=roll)
            if source.card_id == 'TCTOY011': self.progress['rolls'] += roll
            for label, effect in p['results'].items():
                low, high = (int(label[:-1]), 999) if label.endswith('+') else tuple(map(int, label.split('-'))) if '-' in label else (int(label), int(label))
                if low <= roll <= high:
                    self.resolve([effect], source, ctx); break
        elif kind == 'TAKE_EXTRA_TURN': self.extra_turns += 1
        elif kind == 'GRANT_TAP_ABILITY_TO_TOYS':
            for piece in self.pieces_in('IN_PLAY', 'TOY'): piece.animated = True
        elif kind == 'SACRIFICE_RANDOM_TOY_AND_CREATE_MEMORY_TOKENS':
            candidates = self.pieces_in('IN_PLAY', 'TOY')
            if candidates:
                self.move(self.rng.choice(candidates), 'DISCARD', 'sacrifice')
            self.gain_memory(p['memory_tokens_to_create'])
        elif kind in ('SKIP_NIGHTMARE_CREEP_EFFECT', 'CANCEL_NIGHTMARE_CREEP_EFFECT'):
            self.creep_skips += p.get('count', 1)
        elif kind == 'REPLACEMENT_EFFECT_SPIRIT_TO_MEMORY':
            # Continuous effect is evaluated at the resource creation boundary.
            if source is None: raise EngineError('Replacement requires a source')
        elif kind == 'SEARCH_DECK_FOR_CARD_TYPE_TO_HAND':
            target = self.choose(self.pieces_in('DECK', p['card_type']), 'search')
            if target: self.move(target, 'HAND')
            self.rng.shuffle(self.zones['DECK'])
        elif kind == 'CONDITIONAL_EFFECT':
            if self.condition(p['condition'], source, ctx):
                effects = p.get('action_if_true_sequential', [p['action_if_true']] if 'action_if_true' in p else [])
                self.resolve(effects, source, ctx)
        elif kind == 'ADD_MANA_WITH_BONUSES_AND_PENALTIES':
            sacrificed = ctx.get('sacrificed')
            if sacrificed is None: raise EngineError('Mana offering requires sacrifice context')
            amount = p['base_amount'] * (p.get('fm_sacrificed_bonus_multiplier', 1) if sacrificed.uid == self.first_memory else 1)
            self.mana += amount; self.progress['effect_mana'] += amount
            if ctx.get('age', 0) >= 3:
                self.resolve([p['controlled_3_plus_turns_bonus_action']], source, ctx)
            if sacrificed.uid == self.first_memory:
                self.resolve([p['fm_sacrificed_penalty_action']], source, ctx)
        elif kind == 'TRIGGER_NIGHTMARE_CREEP_ADDITIONAL': self.creep()
        elif kind == 'RETURN_DIFFERENT_TOY_FROM_DISCARD_TO_HAND':
            sacrificed = ctx.get('sacrificed')
            candidates = [c for c in self.pieces_in('DISCARD', 'TOY') if c is not sacrificed]
            target = self.choose(candidates, 'return')
            ctx['returned'] = bool(target)
            if target: self.move(target, 'HAND')
        elif kind == 'ADVANCE_NIGHTMARE_CREEP_TRACK':
            if ctx.get('returned', True): self.creep_offset += p.get('turns', 1)
        elif kind == 'DELAY_NIGHTMARE_CREEP_TURNS': self.creep_offset -= p.get('turns', 1)
        elif kind == 'EXILE_CARD_FROM_ZONE':
            zone = p.get('zone', 'DECK')
            for _ in range(p.get('count', 1)):
                piece = None
                memory_setup = self.objective['first_memory_setup']['params']
                if (self.number == 8 and self.first_memory is None and zone == 'DECK'
                        and memory_setup.get('allow_hand_choice') and source
                        and source.card_id == memory_setup.get('exiling_card_id')):
                    # Offer only the visible hand before inspecting the deck top.
                    piece = self.choose(self.pieces_in('HAND', 'TOY'), 'remember', optional=True)
                if piece is None:
                    if not self.zones[zone]: break
                    piece = self.pieces[self.zones[zone][0]]
                self.move(piece, 'EXILE', source=source); piece.face_down = p.get('face_down', False)
        elif kind == 'VIEW_EXILED_CARDS_PLAYER_CHOICE':
            for piece in self.pieces_in('EXILE'):
                if piece.exiled_by == source.uid: piece.face_down = False
        elif kind == 'PLAY_RANDOM_EXILED_CARD_NO_COST':
            candidates = [c for c in self.pieces_in('EXILE') if c.exiled_by == source.uid and self.play_actions(c, free=True)]
            if candidates: self.free_play(self.rng.choice(candidates))
        elif kind == 'PLAYER_CHOICE_SACRIFICE_TOY':
            self.move(self.choose(self.pieces_in('IN_PLAY', 'TOY'), 'sacrifice'), 'DISCARD', 'sacrifice')
        elif kind == 'EXILE_TOY_FROM_PLAY_PLAYER_CHOICE':
            self.move(self.choose(self.pieces_in('IN_PLAY', 'TOY'), 'exile'), 'EXILE')
        elif kind == 'RETURN_SACRIFICED_CARD_TO_TOP_DECK':
            sacrificed = ctx.get('sacrificed')
            if sacrificed and sacrificed.zone == 'DISCARD': self.move(sacrificed, 'DECK_TOP')
        elif kind == 'PLAYER_CHOICE_RETURN_CARD_FROM_DISCARD_TO_HAND':
            target = self.choose(self.pieces_in('DISCARD'), 'return')
            if target:
                self.move(target, 'HAND')
                if target.uid == self.first_memory: self.resolve([p['fm_returned_bonus_action']], source, ctx)
                if self.creep_happened and p.get('nc_active_play_no_cost_option'): self.free_play(target)
        elif kind == 'LOOK_AT_TOP_X_PLAY_TOY_NO_COST':
            viewed = self.zones['DECK'][:p['count']]
            candidates = [self.pieces[i] for i in viewed if self.definition(self.pieces[i])['card_type'] == 'TOY' and self.play_actions(self.pieces[i], free=True)]
            target = self.choose(candidates, 'play', optional=True)
            # Move unselected viewed cards to bottom, preserving their order.
            remaining = [i for i in viewed if i != (target.uid if target else None)]
            self.zones['DECK'] = [i for i in self.zones['DECK'] if i not in remaining] + remaining
            if target: self.free_play(target)
        elif kind == 'APPLY_TEMPORARY_EFFECT_PLAYER': self.temp_effects.append((source.uid, p['effect_logic']))
        elif kind == 'CREATE_SPIRIT_UNLESS_FM_THEN_MEMORY_TOKEN':
            if event and event.uid == self.first_memory: self.gain_memory(1)
            else: self.gain_spirits(1)
        elif kind == 'PLAYER_CHOICE_MODAL':
            options = p['options']
            feasible = []
            for option in options:
                action = option['action']; typ = action['action_type']
                if typ == 'EXILE_OLD_TOY_FOR_MEMORY_BY_TURNS' and not [c for c in self.pieces_in('IN_PLAY', 'TOY') if self.turn - c.entered + 1 >= action['params']['min_turns_controlled']]: continue
                if typ == 'SACRIFICE_TOY_FOR_DRAW_BY_TURNS' and not self.pieces_in('IN_PLAY', 'TOY'): continue
                if typ == 'RETURN_CARD_FROM_ZONE_TO_ZONE' and not self.fm_in('DISCARD'): continue
                if typ == 'EXILE_CARD_FROM_HAND_PLAYER_CHOICE' and not self.zones['HAND']: continue
                feasible.append(option)
            if feasible:
                option = self.ai_rng.choice(feasible) if self.policy == 'random_ai' else feasible[0]
                self.emit('mode', source=source.uid, selected=option['id'])
                self.resolve([option['action']], source, ctx)
        elif kind in ('SACRIFICE_TOY_FOR_DRAW_BY_TURNS', 'EXILE_OLD_TOY_FOR_MEMORY_BY_TURNS'):
            candidates = [c for c in self.pieces_in('IN_PLAY', 'TOY') if self.turn - c.entered + 1 >= p.get('min_turns_controlled', 0)]
            target = self.choose(candidates, 'sacrifice')
            if target:
                age = max(1, self.turn - target.entered + 1)
                bonus = p.get('fm_bonus_draw', p.get('fm_bonus_memory', 0)) if target.uid == self.first_memory else 0
                if kind.startswith('SACRIFICE'):
                    if self.move(target, 'DISCARD', 'sacrifice'): self.draw(age + bonus)
                elif self.move(target, 'EXILE'): self.gain_memory(age + bonus)
        elif kind == 'CONVERT_MEMORY_TOKENS_TO_SPIRITS_AND_DRAW':
            amount = self.ai_rng.randint(0, self.memory) if self.policy == 'random_ai' else self.memory
            self.spend_memory(amount); self.gain_spirits(amount); self.draw(amount)
        elif kind == 'PLAYER_CHOICE_TRANSFORM_TOY':
            target = self.choose(self.pieces_in('IN_PLAY', 'TOY'), 'sacrifice')
            if target and self.move(target, 'DISCARD', 'sacrifice'):
                self.gain_spirits(p['spirits_created'])
                self.gain_memory(p['memory_tokens_created_base'] + (p['fm_transformed_bonus_memory'] if target.uid == self.first_memory else 0))
                if target.uid == self.first_memory and target.zone == 'DISCARD': self.move(target, 'HAND')
                self.resolve([p['additional_effect']], source, ctx)
        elif kind == 'PROTECT_FROM_SACRIFICE_SPIRITS_NEXT_NC': self.protect_spirits = True
        elif kind == 'EXILE_CARD_FROM_HAND_PLAYER_CHOICE':
            target = self.choose(self.pieces_in('HAND'), 'exile')
            if target and self.move(target, 'EXILE', source=source):
                target.face_down = p.get('face_down', False)
                self.resolve([p['on_exile_action']], source, ctx)
        elif kind == 'MODIFY_NEXT_NIGHTMARE_CREEP_EFFECT': self.creep_replacement = p['new_effect_action']
        elif kind == 'SACRIFICE_SPIRIT': self.sacrifice_spirit(amount, forced=True)
        elif kind == 'DISCARD_CARDS_RANDOM_FROM_HAND':
            for _ in range(amount):
                if self.zones['HAND']: self.move(self.rng.choice(self.pieces_in('HAND')), 'DISCARD')
        elif kind == 'INCREASE_HAND_CARD_COSTS':
            for piece in self.pieces_in('HAND'): piece.hand_tax += amount
        elif kind == 'MILL_DECK':
            for _ in range(amount):
                if self.zones['DECK']: self.move(self.pieces[self.zones['DECK'][0]], 'DISCARD')
        elif kind == 'ROLL_DICE_FOR_PENALTY':
            for _ in range(p['rolls']):
                roll = self.rng.randint(1, 6); self.emit('creep_dice', result=roll)
                if roll <= 4 and self.zones['HAND']:
                    self.move(self.rng.choice(self.pieces_in('HAND')), 'DISCARD' if roll <= 2 else 'EXILE')
                elif roll > 4: self.mana = max(0, self.mana - 1)
        else: raise EngineError(f'Unhandled effect {kind}')

    def free_play(self, piece):
        options = self.play_actions(piece, free=True)
        if options and self.yes('free_play'):
            action = self.decide(options)
            self.play(piece, True, action.payment)
            return True
        return False

    def creep(self):
        phases = self.objective['nightmare_creep_effect']
        active = [c for c in phases if c['params']['effective_on_turn'] <= self.round + self.creep_offset]
        if not active: return
        if self.creep_skips:
            self.creep_skips -= 1; self.emit('creep_skipped'); return
        self.creep_happened = True
        if self.creep_replacement:
            replacement = self.creep_replacement; self.creep_replacement = None
            self.resolve([replacement])
        else:
            phase = max(active, key=lambda c: c['params']['effective_on_turn'])
            self.resolve(phase['params']['effect_to_apply']['actions'])
        self.broadcast('WHEN_NIGHTMARE_CREEP_APPLIES_TO_PLAYER', {})
        self.protect_spirits = False

    def win_condition(self, component):
        if not component: return False
        typ, p = component['component_type'], component['params']; q = self.progress
        if p.get('requires_first_memory') and self.first_memory is None: return False
        if typ == 'PLAY_X_DIFFERENT_TOYS_AND_CREATE_Y_SPIRITS': return len(q['toys']) >= p['toys_needed'] and q['spirits'] >= p['spirits_needed']
        if typ == 'GENERATE_X_MANA_FROM_CARD_EFFECTS': return q['effect_mana'] >= p['mana_needed']
        if typ == 'CAST_SPELL_WITH_STORM_COUNT': return q['storm_event']
        if typ == 'CREATE_TOTAL_X_SPIRITS_GAME': return q['spirits'] >= p['spirits_needed']
        if typ == 'CONTROL_X_SPIRITS_AT_ONCE': return self.spirits >= p['spirits_needed']
        if typ == 'CONTROL_X_DIFFERENT_SPIRIT_GENERATING_CARDS_IN_PLAY':
            if self.round < p.get('not_before_round', 0) or (p.get('end_step_only', False) and self.phase != 'END'): return False
            ids = set()
            for c in self.pieces_in('IN_PLAY'):
                if 'CREATE_SPIRIT' in str(self.definition(c)['effect_logic_list']) or c.card_id in ('TCTOY011', 'TCTOY012'):
                    ids.add(c.card_id)
            if self.fm_in('IN_PLAY'): ids.add(self.pieces[self.first_memory].card_id)
            return len(ids) + (1 if self.fm_in('IN_PLAY') else 0) >= p['cards_needed']
        if typ == 'LOOP_TOY_X_TIMES_IN_TURN': return max(q['loops'].values(), default=0) >= p['toy_loops_needed']
        if typ == 'LOOP_TOY_X_TIMES_GAME': return max(q['game_loops'].values(), default=0) >= p['toy_loops_needed']
        if typ == 'RETURN_X_DIFFERENT_TOYS_FROM_DISCARD_TO_HAND_GAME': return len(q['returned']) >= p['toys_needed']
        if typ == 'REANIMATE_FIRST_MEMORY_X_TIMES': return q['fm_reanimated'] >= p['reanimations_needed']
        if typ == 'REANIMATE_X_DIFFERENT_TOYS_GAME': return len(q['reanimated']) >= p['toys_needed']
        if typ == 'CAST_X_DIFFERENT_NON_TOY_SPELLS_IN_TURN': return len(q['turn_spells']) >= p['spells_needed']
        if typ == 'PLAY_X_DIFFERENT_NON_TOY_SPELLS_GAME': return len(q['spells']) >= p['spells_needed']
        if typ == 'EMPTY_DECK_WITH_CARDS_IN_PLAY': return not self.zones['DECK'] and len(self.pieces_in('IN_PLAY', 'TOY')) >= p['min_toys_in_play'] and len(self.pieces_in('IN_PLAY', 'RITUAL')) >= p['min_rituals_in_play']
        if typ == 'SACRIFICE_X_TOYS_GAME': return q['sacrifices'] >= p['toys_needed']
        if typ == 'ROLL_TOTAL_X_ON_CARD_AND_HAVE_Y_MEMORY_TOKENS': return q['rolls'] >= p['total_roll_needed'] and self.memory + (q['memory_spent'] if p.get('memory_tokens_spent_count') else 0) >= p['memory_tokens_needed']
        if typ == 'PLAY_X_CARDS_FROM_EXILE_GAME': return q['exile_plays'] >= p['cards_needed']
        raise EngineError(f'Unhandled objective {typ}')

    def check_win(self):
        if self.outcome: return
        for side, outcome in [('primary', 'PRIMARY_WIN'), ('alternative', 'ALTERNATIVE_WIN')]:
            if self.win_condition(self.objective.get(side + '_win_condition')):
                self.outcome = outcome; self.emit('outcome', outcome=outcome); return

    def begin_turn(self, extra=False):
        self.turn += 1
        if not extra: self.round += 1
        self.arm_infinity_endgame()
        self.phase = 'BEGIN'
        self.free_toy_used = False; self.used_abilities.clear(); self.echo_prevented.clear(); self.left_this_turn.clear()
        self.progress['turn_spells'] = set(); self.progress['loops'] = {}
        self.storm = 0; self.drawn_this_turn = 0; self.temp_effects = []
        self.mana = self.round if self.number != 6 else 2 * self.round + 1
        self.restricted_mana = 0
        for p in self.pieces_in('IN_PLAY'): p.tapped = False; p.animated = False
        self.emit('turn_start', mana=self.mana, extra=extra)
        if self.number != 7 or self.round % 3 == 0: self.draw(1)
        if self.number == 7 and len(self.zones['DECK']) <= 5: self.gain_memory(2)
        self.creep()
        for p in list(sorted(self.pieces_in('IN_PLAY'), key=lambda p: p.entry_order)):
            if p.zone != 'IN_PLAY': continue
            self.effects(p, 'BEGIN_PLAYER_TURN', {})
            self.effects(p, 'ON_PLAY_AND_BEGIN_PLAYER_TURN', {})
            if (self.turn - max(1, p.entered)) % 2 == 0:
                self.effects(p, 'BEGIN_PLAYER_TURN_EVERY_OTHER', {})
        self.check_win(); self.phase = 'MAIN'

    def end_turn(self):
        self.phase = 'END'
        self.broadcast('END_PLAYER_TURN', {})
        for uid, entry in self.delayed_memory:
            if self.pieces[uid].zone == 'IN_PLAY' and self.pieces[uid].entry_order == entry: self.gain_memory(1)
        self.delayed_memory = []
        if self.number == 8 and self.zones['HAND']:
            self.move(self.rng.choice(self.pieces_in('HAND')), 'EXILE')
            candidates = [p for p in self.pieces_in('EXILE') if self.play_actions(p, free=True)]
            if candidates: self.free_play(self.choose(candidates, 'exile_play'))
        limit = 4 if self.number == 2 else max(0, 7 - self.progress['reanimations_total']) if self.number == 5 else 7
        while len(self.zones['HAND']) > limit:
            self.move(self.choose(self.pieces_in('HAND'), 'discard'), 'DISCARD')
        self.mana = self.restricted_mana = 0
        self.temp_effects = []
        self.check_win()
        # Finish earned extra turns before advancing the Nightfall clock.
        if not self.outcome and not self.extra_turns:
            deadline = self.infinity_deadline()
            if deadline is not None and self.round >= deadline:
                self.outcome = 'LOSS_UNRAVELLED'
                self.emit('outcome', outcome=self.outcome)
            elif self.objective['nightfall_turn'] and self.round >= self.objective['nightfall_turn']:
                self.outcome = 'LOSS_NIGHTFALL'
        self.assert_invariants()
        self.emit('turn_end', state=self.snapshot() if self.trace_enabled else None)

    def run(self):
        try:
            while not self.outcome:
                if self.turn >= self.max_turns:
                    self.outcome = 'BUDGET_TURNS'; break
                extra = self.extra_turns > 0
                if extra: self.extra_turns -= 1
                self.begin_turn(extra)
                taken = 0
                for _ in range(self.max_actions):
                    if self.outcome: break
                    action = self.decide(self.legal_actions())
                    self.apply(action)
                    if action.kind == 'pass': break
                    taken += 1
                else:
                    self.outcome = 'BUDGET_ACTIONS'
                if not taken: self.dead_turns += 1
                if not self.outcome: self.end_turn()
        except (EngineError, ValueError, KeyError, TypeError) as exc:
            self.outcome = 'ENGINE_ERROR'; self.error = f'{type(exc).__name__}: {exc}'
            self.emit('error', message=self.error)
        return self.result()

    def assert_invariants(self):
        ids = [uid for zone in self.zones.values() for uid in zone]
        if len(ids) != self.total_cards or len(set(ids)) != self.total_cards or set(ids) != set(self.pieces):
            raise EngineError('Card conservation or unique-zone invariant failed')
        if any(self.pieces[uid].zone != zone for zone, ids in self.zones.items() for uid in ids):
            raise EngineError('Zone index and piece disagree')
        if min(self.mana, self.restricted_mana, self.memory, self.spirits, self.empowered) < 0 or self.empowered > self.spirits:
            raise EngineError('Resource invariant failed')
        if self.first_memory is not None and self.first_memory not in self.pieces:
            raise EngineError('First Memory identity lost')

    def snapshot(self):
        state = {'turn': self.turn, 'round': self.round, 'phase': self.phase,
                'mana': self.mana, 'restricted_mana': self.restricted_mana,
                'spirits': self.spirits, 'memory': self.memory, 'first_memory': self.first_memory,
                'pieces': [asdict(p) for p in self.pieces.values()], 'zones': copy.deepcopy(self.zones),
                'progress': {k: sorted(v) if isinstance(v, set) else copy.deepcopy(v) for k, v in self.progress.items()},
                'awaiting_reentry': sorted(self.awaiting_reentry),
                'outcome': self.outcome}
        if self.infinity_rules():
            state['infinity_endgame'] = {'exhausted_round': self.infinity_exhausted_round,
                                        'deadline_round': self.infinity_deadline(),
                                        'last_stitch_used': self.infinity_stitch_used}
        return state

    def result(self):
        state = self.snapshot()
        return {'schema_version': 1, 'rules_version': RULES_VERSION, 'content_hash': self.catalog.hash,
                'objective_id': self.objective['objective_id'], 'ai_profile': self.policy, 'seed': self.seed,
                'win_status': self.outcome, 'valid': self.outcome in VALID_OUTCOMES,
                'turns_taken': self.turn, 'night_round': self.round, 'final_mana': self.mana,
                'final_spirits': self.spirits, 'final_memory': self.memory,
                'toys_played': len(self.progress['toys']), 'actions': self.action_count,
                'dead_turns': self.dead_turns, 'progress': state['progress'], 'error': self.error,
                'state_hash': fingerprint(state), 'trace': self.events if self.trace_enabled else [],
                'decisions': self.action_history if self.trace_enabled else []}
