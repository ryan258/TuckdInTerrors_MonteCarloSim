"""Gameplay witnesses and information-boundary checks for rules 1.1.0."""
import copy
import pytest

from tuck_in_terrors_sim.catalog import Catalog, RULES_VERSION
from fixture_catalogs import legacy_loop_catalog
from tuck_in_terrors_sim.engine import Game
from tuck_in_terrors_sim.experiments import ExperimentStore, paired_comparison


def act(game, kind, cid, sacrifice=None):
    options = [a for a in game.legal_actions() if a.kind == kind and game.pieces[a.card].card_id == cid]
    if sacrifice is not None:
        options = [a for a in options if ('sacrifice', sacrifice) in a.payment]
    assert options, (kind, cid)
    game.apply(options[0])


def fixture(objective, catalog=None):
    game = Game(catalog or Catalog.load(), objective, 'tactical_ai', seed=12)
    game.outcome = None
    for p in list(game.pieces.values()): game._raw_move(p, 'DECK')
    game.turn = game.round = 1
    game.phase = 'MAIN'
    game.mana = 20
    game.spirits = game.memory = game.restricted_mana = 0
    return game


def put(game, cid, zone):
    p = next(p for p in game.pieces.values() if p.card_id == cid and p.zone == 'DECK')
    game._raw_move(p, zone)
    return p


def test_choir_starts_below_alternative_goal():
    # Guaranteed Ghost + a distinct FM's doubled slot must not satisfy four slots.
    for seed in (0, 1, 9, 1000, 1002):
        g = Game(Catalog.load(), 'OBJ03', seed=seed)
        assert g.outcome is None
        assert not g.win_condition(g.objective['alternative_win_condition'])


def test_choir_fourth_slot_is_reached_by_playing_a_real_generator():
    source = Catalog.load(); objectives = copy.deepcopy(source.objectives)
    objective = next(o for o in objectives if o['objective_id'].startswith('OBJ03'))
    objective['alternative_win_condition']['params'] = {'cards_needed': 4}
    catalog = Catalog(source.cards, objectives)  # Explicit historical 1.1 timing contract.
    g = Game(catalog, 'OBJ03', 'tactical_ai', seed=0)
    assert g.outcome is None
    g.begin_turn()
    act(g, 'free_toy', 'TCTOY012')
    assert g.outcome == 'ALTERNATIVE_WIN'


def test_loop_starting_cards_reach_goal_through_legal_paid_actions():
    # Independent recipe: starting Dirge + starting Cuddles; three actual returns.
    # No fixture zones, counters or resources are manufactured for this witness.
    g = Game(legacy_loop_catalog(), 'OBJ04', 'tactical_ai', seed=0, trace=True)  # Frozen 1.10 opening.
    bear = next(p for p in g.pieces_in('HAND') if p.card_id == 'TCTOY005')
    g.begin_turn()
    act(g, 'free_toy', 'TCTOY005')
    for cycle in range(1, 4):
        if cycle > 1:
            g.end_turn(); g.begin_turn()
            act(g, 'play', 'TCRIT001')
        act(g, 'ability', 'TCRIT001', bear.uid)
        assert g.progress['game_loops'][bear.uid] == cycle
        assert g.progress['loops'][bear.uid] == 1
        assert (g.outcome == 'PRIMARY_WIN') == (cycle == 3)
    assert g.turn == 3
    assert any(e['kind'] == 'resource' and e.get('resource') == 'memory' for e in g.events)
    g.assert_invariants()


def test_loop_counts_physical_cards_and_later_turn_returns():
    g = fixture('OBJ04')
    a = put(g, 'TCTOY001', 'HAND'); b = put(g, 'TCTOY001', 'HAND')
    for p in (a, b):
        g.move(p, 'IN_PLAY')
        assert p.uid not in g.progress['game_loops']
        g.move(p, 'HAND'); g.move(p, 'IN_PLAY')
    assert g.progress['game_loops'] == {a.uid: 1, b.uid: 1}
    g.move(a, 'HAND')
    g.end_turn(); g.begin_turn()
    g.move(a, 'IN_PLAY')
    assert g.progress['game_loops'][a.uid] == 2 and not g.outcome
    assert a.uid not in g.progress['loops']  # Its departure happened last turn.
    g.move(a, 'HAND'); g.move(a, 'IN_PLAY'); g.check_win()
    assert g.outcome == 'PRIMARY_WIN'


def test_prevented_departure_does_not_create_loop_credit():
    g = fixture('OBJ04'); bear = put(g, 'TCTOY006', 'IN_PLAY')
    assert not g.move(bear, 'DISCARD')  # Echo Bear's printed once-per-turn prevention.
    assert bear.zone == 'IN_PLAY' and bear.uid not in g.awaiting_reentry
    assert g.progress['game_loops'] == {}


def test_previous_per_turn_loop_contract_still_requires_five_in_one_turn():
    source = Catalog.load(); objectives = copy.deepcopy(source.objectives)
    goal = next(o for o in objectives if o['objective_id'].startswith('OBJ04'))['primary_win_condition']
    goal['component_type'] = 'LOOP_TOY_X_TIMES_IN_TURN'
    goal['params']['toy_loops_needed'] = 5
    g = fixture('OBJ04', Catalog(source.cards, objectives))
    cow = put(g, 'TCTOY001', 'IN_PLAY')
    for _ in range(3): g.move(cow, 'HAND'); g.move(cow, 'IN_PLAY')
    g.end_turn(); g.begin_turn()
    for _ in range(4): g.move(cow, 'HAND'); g.move(cow, 'IN_PLAY')
    g.check_win()
    assert g.progress['game_loops'][cow.uid] == 7 and not g.outcome
    g.move(cow, 'HAND'); g.move(cow, 'IN_PLAY'); g.check_win()
    assert g.outcome == 'PRIMARY_WIN'


def test_tactical_storm_fixture_sequences_five_casts_before_fluffstorm():
    g = fixture('OBJ02')
    for cid in ('TCSPL006', 'TCSPL004', 'TCSPL001', 'TCSPL009', 'TCRIT005', 'TCSPL003'):
        put(g, cid, 'HAND')
    # Five affordable enablers are visible. Fluffstorm must be the sixth cast.
    for _ in range(30):
        if g.outcome: break
        a = g.decide(g.legal_actions())
        if a.card and g.pieces[a.card].card_id == 'TCSPL003': assert g.storm >= 5
        g.apply(a)
        if a.kind == 'pass': break
    assert g.outcome == 'PRIMARY_WIN'


def test_tactical_threadbare_repeats_first_memory_through_public_actions():
    g = fixture('OBJ05')
    cow = put(g, 'TCTOY001', 'IN_PLAY'); g.first_memory = cow.uid
    ritual = put(g, 'TCRIT001', 'IN_PLAY')
    # Play path initially counts no reanimation; three paid recurrence cycles do.
    for cycle in range(3):
        if cycle:
            g.end_turn(); g.begin_turn()
            act(g, 'play', ritual.card_id)
        a = g.decide(g.legal_actions())
        assert a.kind == 'ability' and ('sacrifice', cow.uid) in a.payment
        g.apply(a)
        assert cow.zone == 'IN_PLAY'
        assert g.progress['fm_reanimated'] == cycle + 1
    assert g.outcome == 'PRIMARY_WIN'


def test_tactical_declines_empty_optional_recovery():
    g = fixture('OBJ07'); cow = put(g, 'TCTOY001', 'IN_PLAY')
    assert g.choose([cow], 'sacrifice', optional=True) is None
    threadbare = fixture('OBJ05')
    assert threadbare.yes('first_memory_prevention')
    threadbare.policy = 'tactical_v1_ai'
    assert not threadbare.yes('first_memory_prevention')


def test_tactical_actions_ignore_hidden_order_and_future_randomness():
    a = Game(Catalog.load(), 'OBJ02', 'tactical_ai', seed=7)
    a.begin_turn(); b = copy.deepcopy(a)
    b.zones['DECK'].reverse()
    b.rng.seed(999999)  # Private future environment RNG is not a decision input.
    assert a.legal_actions() == b.legal_actions()
    assert a.decide(a.legal_actions()) == b.decide(b.legal_actions())
    offered = a.pieces_in('HAND')
    assert a.choose(offered, 'discard').uid == b.choose(b.pieces_in('HAND'), 'discard').uid


@pytest.mark.parametrize('objective', ['OBJ02', 'OBJ03', 'OBJ04', 'OBJ05', 'OBJ07'])
def test_tactical_seeded_trace_repeats(objective):
    a = Game(Catalog.load(), objective, 'tactical_ai', seed=4).run()
    b = Game(Catalog.load(), objective, 'tactical_ai', seed=4, trace=True).run()
    assert a['state_hash'] == b['state_hash']
    assert a['win_status'] != 'ENGINE_ERROR', a['error']


def test_revision_experiment_persists_policy_and_loop_replay(tmp_path):
    store = ExperimentStore(tmp_path / 'revision.sqlite3')
    ident = store.create(Catalog.load(), 'OBJ04', 'tactical_ai', games=2, seed=0)
    job = store.run(ident)
    assert job['status'] == 'completed'
    assert store.replay(ident, 0)['progress']['game_loops']
    assert job['manifest']['rules_version'] == RULES_VERSION


def test_zero_discordance_does_not_claim_exact_zero_uncertainty():
    results = [{'seed': i, 'valid': True, 'win_status': 'LOSS_NIGHTFALL'} for i in range(100)]
    comparison = paired_comparison(results, results)
    assert comparison['win_rate_change'] == 0
    assert comparison['approximate_interval_95'] is None
    assert 'discordant' in comparison['interval_note']


@pytest.mark.parametrize('reverse', [False, True])
def test_unanimous_improvement_or_decline_also_withholds_degenerate_interval(reverse):
    losses = [{'seed': i, 'valid': True, 'win_status': 'LOSS_NIGHTFALL'} for i in range(100)]
    wins = [{**r, 'win_status': 'PRIMARY_WIN'} for r in losses]
    comparison = paired_comparison(wins, losses) if reverse else paired_comparison(losses, wins)
    assert comparison['win_rate_change'] == (-1 if reverse else 1)
    assert comparison['approximate_interval_95'] is None
    assert 'identical' in comparison['interval_note']
