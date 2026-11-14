"""Defer a useful midgame Goodbye cast without changing other policy choices."""
import copy
import pytest
from tuck_in_terrors_sim.engine import Game
from tuck_in_terrors_sim.catalog import Catalog
from test_threadbare_late_finish import finish_board
from test_threadbare_routing import put


def midgame():
    g,fm,fresh,spell=finish_board();g.turn=g.round=4;g.mana=4
    return g,fm,fresh,spell


def test_defers_the_spirit_only_cast_but_keeps_it_legal():
    g,fm,fresh,spell=midgame();actions=g.legal_actions()
    cast=next(a for a in actions if a.kind=='play' and a.card==spell.uid)
    assert g.threadbare_reserve_goodbye()==spell.uid
    assert g.tactical_score(cast,actions)<g.tactical_score(next(a for a in actions if a.kind=='pass'),actions)
    assert g.decide(actions).kind=='pass'
    g.apply(cast)  # The policy preference does not ban a legal action.
    assert spell.zone=='DISCARD'


@pytest.mark.parametrize('block',['opening','nightfall','no_fresh','wrong_count','exile','wrong_fm','protector','visible_cuddles','unaffordable_future','not_held'])
def test_deferral_requires_a_visible_affordable_future_finish(block):
    g,fm,fresh,spell=midgame()
    if block=='opening':g.round=3
    if block=='nightfall':g.round=8
    if block=='no_fresh':g.progress['reanimated']={'TCTOY001','TCTOY003',fresh.card_id}
    if block=='wrong_count':g.progress['reanimated']={'TCTOY001','TCTOY003'}
    if block=='exile':fm.exile_on_leave=True
    if block=='wrong_fm':g.first_memory=next(p.uid for p in g.pieces_in('IN_PLAY') if p.card_id=='TCTOY001')
    if block=='protector':put(g,'TCTOY005','IN_PLAY').protected=fm.uid  # Unknown protection still blocks.
    if block=='visible_cuddles':put(g,'TCRIT001','HAND').hand_tax=20
    if block=='unaffordable_future':spell.hand_tax=2
    if block=='not_held':g._raw_move(spell,'DISCARD')
    assert g.threadbare_reserve_goodbye() is None


def test_known_tax_boundary_is_checked_again_when_the_hand_tax_changes():
    g,fm,fresh,spell=midgame();spell.hand_tax=1
    assert g.mana_cost(spell)+4==8
    assert g.threadbare_reserve_goodbye()==spell.uid
    spell.hand_tax+=1
    assert g.threadbare_reserve_goodbye() is None


def test_discard_priority_is_not_changed_to_keep_the_spell():
    g,fm,fresh,spell=midgame();other=put(g,'TCTOY003','HAND')
    assert g.choose([spell,other],'discard').uid==spell.uid


def test_nightfall_releases_the_existing_actual_replay_finish():
    g,fm,fresh,spell=midgame();g.round=g.turn=8;g.mana=8
    assert g.threadbare_reserve_goodbye() is None
    a=g.decide(g.legal_actions());assert a.card==spell.uid
    g.apply(a);g.apply(g.decide(g.legal_actions()))
    assert g.outcome=='ALTERNATIVE_WIN'


def test_reservation_reads_no_hidden_order_or_future_randomness():
    g,fm,fresh,spell=midgame();other=copy.deepcopy(g)
    other.zones['DECK'].reverse();other.rng.seed(119902)
    assert g.threadbare_reserve_goodbye()==other.threadbare_reserve_goodbye()
    assert g.decide(g.legal_actions())==other.decide(other.legal_actions())


@pytest.mark.parametrize('seed,outcome',[(72080,'ALTERNATIVE_WIN'),(8278,'ALTERNATIVE_WIN'),(8368,'ALTERNATIVE_WIN'),(76082,'PRIMARY_WIN'),(8414,'ALTERNATIVE_WIN')])
def test_natural_rescues_and_rejected_probe_win_regressions(seed,outcome):
    r=Game(Catalog.load(),'OBJ05','tactical_ai',seed=seed).run()
    assert r['valid'] and r['win_status']==outcome
