"""Keep the already legal optional-protection finish available through midgame."""
import copy
import pytest
from tuck_in_terrors_sim.catalog import Catalog
from tuck_in_terrors_sim.engine import Game
from test_threadbare_beloved_finish import protected_board
from test_threadbare_routing import put


@pytest.mark.parametrize('theater',[False,True])
def test_retained_goodbye_survives_real_turn_boundary_and_finishes(theater):
    g,fm,fresh,spell,friend=protected_board()
    g.turn=g.round=7;g.mana=7
    if theater:put(g,'TCRIT007','IN_PLAY')
    assert g.threadbare_reserve_goodbye()==spell.uid
    a=g.decide(g.legal_actions());assert a.kind=='pass'
    g.apply(a);g.end_turn();g.begin_turn()
    assert g.round==8 and spell.zone=='HAND' and fm.zone=='IN_PLAY'
    # Keep the ordinary legal-action path, including any freshly drawn action.
    for _ in range(20):
        if g.outcome:break
        g.apply(g.decide(g.legal_actions()))
    assert g.outcome=='ALTERNATIVE_WIN' and friend.zone=='IN_PLAY'
    assert g.progress['fm_reanimated']==1 and len(g.progress['reanimated'])==4
    assert any(e['kind']=='route' and 'Decline Beloved Friend' in e.get('reason','') for e in g.events)


@pytest.mark.parametrize('block',['opening','nightfall','unknown_also_attached','no_fresh','insufficient_future_mana','visible_cuddles'])
def test_optional_friend_does_not_override_other_reservation_safeguards(block):
    g,fm,fresh,spell,friend=protected_board();g.turn=g.round=7;g.mana=7
    if block=='opening':g.round=3
    if block=='nightfall':g.round=8
    if block=='unknown_also_attached':put(g,'TCTOY005','IN_PLAY').protected=fm.uid
    if block=='no_fresh':g._raw_move(fresh,'EXILE')
    if block=='insufficient_future_mana':spell.hand_tax=5
    if block=='visible_cuddles':put(g,'TCRIT001','HAND')
    assert g.threadbare_reserve_goodbye() is None


def test_reservation_changes_neither_ordinary_departure_nor_hidden_state_access():
    g,fm,fresh,spell,friend=protected_board();g.turn=g.round=7;g.mana=7
    other=copy.deepcopy(g);other.zones['DECK'].reverse();other.rng.seed(122999)
    rng=g.rng.getstate(),g.ai_rng.getstate()
    assert g.threadbare_reserve_goodbye()==other.threadbare_reserve_goodbye()==spell.uid
    assert (g.rng.getstate(),g.ai_rng.getstate())==rng
    # Without a resolving Goodbye the optional Friend still saves First Memory.
    g.fm_prevention_used=True
    assert not g.move(fm,'DISCARD','sacrifice')
    assert fm.zone=='IN_PLAY' and friend.zone=='DISCARD'


@pytest.mark.parametrize('policy',['scoring_ai','tactical_v1_ai','tactical_v2_ai'])
def test_other_players_do_not_consult_the_current_tactical_reservation(policy,monkeypatch):
    g,fm,fresh,spell,friend=protected_board();g.round=7;g.mana=7;g.policy=policy
    actions=g.legal_actions();rng=g.ai_rng.getstate();expected=g.decide(actions);g.ai_rng.setstate(rng)
    def forbidden():raise AssertionError('Other policy consulted current tactical reservation')
    monkeypatch.setattr(g,'threadbare_reserve_goodbye',forbidden)
    assert g.decide(actions)==expected


def test_natural_seed_keeps_goodbye_then_declines_optional_protection_to_win():
    r=Game(Catalog.load(),'OBJ05','tactical_ai',76083,trace=True).run()
    assert r['valid'] and r['win_status']=='ALTERNATIVE_WIN' and r['night_round']==8
    assert r['progress']['fm_reanimated']==1 and len(r['progress']['reanimated'])==4
    assert any(e['kind']=='route' and 'Decline Beloved Friend' in e.get('reason','') for e in r['trace'])
