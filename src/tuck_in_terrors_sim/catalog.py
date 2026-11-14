"""Versioned, validated game content shared by the engine and workbench."""
from __future__ import annotations
import copy
import hashlib
import json
from pathlib import Path
import sys

RULES_VERSION = '1.13.0'
VALID_OUTCOMES = ('PRIMARY_WIN', 'ALTERNATIVE_WIN', 'LOSS_NIGHTFALL', 'LOSS_UNRAVELLED')
POLICIES = ('random_ai', 'greedy_ai', 'scoring_ai', 'tactical_ai', 'tactical_v1_ai', 'tactical_v2_ai')
ACTIONS = set('''CREATE_SPIRIT_TOKENS DRAW_CARDS BROWSE_DECK RETURN_THIS_CARD_TO_HAND
CHOOSE_AND_REANIMATE_TOY_WITH_FM_BONUS CANCEL_IMPENDING_MOVE CREATE_SPIRITS_FROM_STORM_COUNT
EMPOWER_RECENTLY_CREATED_SPIRITS REANIMATE_TOY_FROM_DISCARD PLACE_COUNTER_ON_CARD
SACRIFICE_CARD_IN_PLAY CREATE_MEMORY_TOKENS ADD_MANA RETURN_CARD_FROM_ZONE_TO_ZONE
PLAYER_CHOICE CANCEL_IMPENDING_LEAVE_PLAY SEARCH_DECK_FOR_TOY_INTERACTION
CHOOSE_OTHER_TOY_TO_PROTECT SACRIFICE_THIS_CARD_TO_SAVE_OTHER ROLL_DICE_SELECT_EFFECT
TAKE_EXTRA_TURN GRANT_TAP_ABILITY_TO_TOYS SACRIFICE_RANDOM_TOY_AND_CREATE_MEMORY_TOKENS
SKIP_NIGHTMARE_CREEP_EFFECT REPLACEMENT_EFFECT_SPIRIT_TO_MEMORY CANCEL_NIGHTMARE_CREEP_EFFECT
SEARCH_DECK_FOR_CARD_TYPE_TO_HAND CONDITIONAL_EFFECT ADD_MANA_WITH_BONUSES_AND_PENALTIES
TRIGGER_NIGHTMARE_CREEP_ADDITIONAL RETURN_DIFFERENT_TOY_FROM_DISCARD_TO_HAND
ADVANCE_NIGHTMARE_CREEP_TRACK EXILE_CARD_FROM_ZONE VIEW_EXILED_CARDS_PLAYER_CHOICE
PLAY_RANDOM_EXILED_CARD_NO_COST PLAYER_CHOICE_SACRIFICE_TOY RETURN_SACRIFICED_CARD_TO_TOP_DECK
DELAY_NIGHTMARE_CREEP_TURNS PLAYER_CHOICE_RETURN_CARD_FROM_DISCARD_TO_HAND
LOOK_AT_TOP_X_PLAY_TOY_NO_COST APPLY_TEMPORARY_EFFECT_PLAYER
CREATE_SPIRIT_UNLESS_FM_THEN_MEMORY_TOKEN PLAYER_CHOICE_MODAL SACRIFICE_TOY_FOR_DRAW_BY_TURNS
EXILE_OLD_TOY_FOR_MEMORY_BY_TURNS CONVERT_MEMORY_TOKENS_TO_SPIRITS_AND_DRAW
PLAYER_CHOICE_TRANSFORM_TOY PROTECT_FROM_SACRIFICE_SPIRITS_NEXT_NC
EXILE_CARD_FROM_HAND_PLAYER_CHOICE MODIFY_NEXT_NIGHTMARE_CREEP_EFFECT
SACRIFICE_SPIRIT DISCARD_CARDS_RANDOM_FROM_HAND INCREASE_HAND_CARD_COSTS MILL_DECK
ROLL_DICE_FOR_PENALTY EXILE_TOY_FROM_PLAY_PLAYER_CHOICE'''.split())
TRIGGERS = set('''ON_LEAVE_PLAY ON_ENTER_PLAY_FROM_DISCARD ON_PLAY
WHEN_NIGHTMARE_CREEP_APPLIES_TO_PLAYER ACTIVATED_ABILITY BEFORE_THIS_CARD_MOVES_ZONES
TAP_ABILITY WHEN_COUNTER_REACHES_THRESHOLD WHEN_OTHER_CARD_LEAVES_PLAY
WHEN_CARD_ENTERS_PLAY_FROM_DISCARD BEFORE_THIS_CARD_LEAVES_PLAY
WHEN_CARD_PLAYED_FROM_DISCARD_PILE WHEN_PROTECTED_TOY_WOULD_LEAVE_PLAY
ON_PLAY_AND_BEGIN_PLAYER_TURN PASSIVE_ABILITY_WHILE_TAPPED BEGIN_PLAYER_TURN_EVERY_OTHER
END_PLAYER_TURN BEGIN_PLAYER_TURN WHEN_YOU_SACRIFICE_TOY'''.split())
CONDITIONS = set('''IS_FIRST_MEMORY_IN_PLAY IS_FIRST_MEMORY IS_MOVING_FROM_ZONE IS_MOVING_TO_ZONE
HAS_COUNTER_TYPE_VALUE_GE EVENT_CARD_IS_TYPE IS_FIRST_MEMORY_IN_DISCARD THIS_CARD_IS_TAPPED
DECK_SIZE_LE EVENT_CARD_IS_FM'''.split())
COSTS = set('''SACRIFICE_FROM_PLAY TAP_THIS_CARD SACRIFICE_THIS_CARD DISCARD_FROM_HAND
PAY_MANA TAP_CARD_IN_PLAY SACRIFICE_FROM_PLAY_CHOICE MANA'''.split())
CHOICES = {'YES_NO', 'CHOOSE_TOY_TO_SACRIFICE', 'CHOOSE_TOY_TO_SACRIFICE_OPTIONAL',
           'YES_NO_PAY_COST', 'DISCARD_CARD_OR_SACRIFICE_SPIRIT'}


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def data_directory():
    checkout = Path(__file__).resolve().parents[2] / 'data'
    if (checkout / 'cards.json').exists():
        return checkout
    return Path(sys.prefix) / 'share' / 'tuck-in-terrors'


class Catalog:
    def __init__(self, cards, objectives):
        self.cards = copy.deepcopy(cards)
        self.objectives = copy.deepcopy(objectives)
        self.validate()
        self.card_by_id = {c['card_id']: c for c in self.cards}
        self.objective_by_id = {o['objective_id']: o for o in self.objectives}
        self.hash = fingerprint({'cards': self.cards, 'objectives': self.objectives})

    @classmethod
    def load(cls, directory=None):
        directory = Path(directory) if directory else data_directory()
        return cls(json.loads((directory / 'cards.json').read_text()),
                   json.loads((directory / 'objectives.json').read_text()))

    def objective_id(self, value):
        matches = [x for x in self.objective_by_id if x == value or x.split('_')[0].lower() == value.lower()]
        if len(matches) != 1:
            raise ValueError(f'Unknown objective: {value}')
        return matches[0]

    def validate(self):
        def unique(rows, key):
            values = [r[key] for r in rows]
            if not values or len(values) != len(set(values)):
                raise ValueError(f'Empty catalog or duplicate {key}')
            return set(values)
        ids = unique(self.cards, 'card_id')
        unique(self.objectives, 'objective_id')
        for card in self.cards:
            if card['card_type'] not in ('TOY', 'SPELL', 'RITUAL'):
                raise ValueError('Unsupported card type')
            for key in ('cost', 'quantity_in_deck'):
                if type(card[key]) is not int or card[key] < 0:
                    raise ValueError(f'{card["card_id"]}: invalid {key}')
            for effect in card['effect_logic_list']:
                unknown = set(effect) - {'trigger', 'conditions', 'actions', 'activation_costs',
                                         'description', 'is_echo_effect', 'is_once_per_turn'}
                if unknown:
                    raise ValueError(f'Unknown effect fields: {sorted(unknown)}')
                if effect['trigger'] not in TRIGGERS:
                    raise ValueError(f'Unsupported trigger: {effect["trigger"]}')
        def walk(value):
            if isinstance(value, dict):
                for key, supported in [('action_type', ACTIONS), ('condition_type', CONDITIONS),
                                       ('cost_type', COSTS), ('choice_type', CHOICES)]:
                    if key in value and value[key] not in supported:
                        raise ValueError(f'Unsupported {key}: {value[key]}')
                for v in value.values():
                    walk(v)
            elif isinstance(value, list):
                for v in value:
                    walk(v)
            elif isinstance(value, str) and value.startswith(('TCTOY', 'TCSPL', 'TCRIT')) and value not in ids:
                raise ValueError(f'Unresolved card reference: {value}')
        walk(self.cards)
        walk(self.objectives)
        for obj in self.objectives:
            if type(obj['nightfall_turn']) is not int or obj['nightfall_turn'] < 0:
                raise ValueError('Nightfall must be a nonnegative integer; zero means unlimited')
            memory_params = obj['first_memory_setup']['params']
            if 'cards_to_view' in memory_params and (type(memory_params['cards_to_view']) is not int or not 1 <= memory_params['cards_to_view'] <= 40):
                raise ValueError('cards_to_view must be an integer from 1 to 40')
            setup = obj['setup_instructions']['params']
            if 'empty_deck_final_rounds' in setup or 'last_stitch_memory_cost' in setup:
                if not obj['objective_id'].startswith('OBJ07'):
                    raise ValueError('Unravelling rules are only available in Infinity')
                for key in ('empty_deck_final_rounds', 'last_stitch_memory_cost'):
                    if type(setup.get(key)) is not int or not 1 <= setup[key] <= 10:
                        raise ValueError(key + ' must be an integer from 1 to 10')
            if 'allow_hand_choice' in memory_params and type(memory_params['allow_hand_choice']) is not bool:
                raise ValueError('allow_hand_choice must be a boolean')
            if 'shuffle_after_choice' in memory_params and type(memory_params['shuffle_after_choice']) is not bool:
                raise ValueError('shuffle_after_choice must be a boolean')
            for side in ('primary', 'alternative'):
                params = obj.get(side + '_win_condition', {}).get('params', {})
                if 'requires_first_memory' in params and type(params['requires_first_memory']) is not bool:
                    raise ValueError('requires_first_memory must be a boolean')

    def variant(self, changes):
        """Bounded, explicit numerical tuning; effect editing requires catalog validation."""
        cards, objectives = copy.deepcopy(self.cards), copy.deepcopy(self.objectives)
        cb = {c['card_id']: c for c in cards}; ob = {o['objective_id']: o for o in objectives}
        for change in changes:
            kind, ident, field, value = (change[k] for k in ('kind', 'id', 'field', 'value'))
            if type(value) is not int or not 0 <= value <= 100:
                raise ValueError('Variant values must be integers from 0 to 100')
            if kind == 'card' and ident in cb and field in ('cost', 'quantity_in_deck'):
                cb[ident][field] = value
            elif kind == 'objective' and ident in ob and field == 'nightfall_turn':
                ob[ident][field] = value
            elif kind == 'objective' and ident in ob and field.startswith(('primary.', 'alternative.')):
                side, param = field.split('.', 1)
                params = ob[ident][side + '_win_condition']['params']
                if param not in params or type(params[param]) is not int or value < 1:
                    raise ValueError('Unknown or nonnumeric objective threshold')
                params[param] = value
            else:
                raise ValueError('Unsupported variant field')
        return Catalog(cards, objectives)
