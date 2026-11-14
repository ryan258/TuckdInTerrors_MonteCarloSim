"""Theater's optional payment must not interrupt a verified Goodbye finish."""
import copy
import pytest
from tuck_in_terrors_sim.engine import Game
from tuck_in_terrors_sim.catalog import Catalog
from test_threadbare_late_finish import finish_board
from test_threadbare_routing import put


def theater_board():
    g,fm,fresh,spell=finish_board();theater=put(g,'TCRIT007','IN_PLAY');g.trace_enabled=True
    return g,fm,fresh,spell,theater


@pytest.mark.parametrize('replay',['free','paid'])
def test_declines_only_the_interrupting_payment_and_finishes_with_real_actions(replay):
    g,fm,fresh,spell,theater=theater_board();g.free_toy_used=replay=='paid'
    spare=3 if replay=='paid' else 1;g.mana=g.mana_cost(spell)+spare
    a=g.decide(g.legal_actions());assert a.card==spell.uid;g.apply(a)
    assert fm.zone=='HAND' and g.mana==spare and not g.fm_prevention_used
    assert any(e['kind']=='choice' and e['purpose']=='YES_NO_PAY_COST' and e['chosen'] is False for e in g.events)
    a=g.decide(g.legal_actions());assert a.card==fm.uid;g.apply(a)
    assert g.outcome=='ALTERNATIVE_WIN' and g.progress['fm_reanimated']==1
    assert fresh.zone=='IN_PLAY' and len(g.progress['reanimated'])==4


def test_midgame_reservation_can_keep_goodbye_with_an_optional_theater_present():
    g,fm,fresh,spell,theater=theater_board();g.round=4
    assert g.threadbare_reserve_goodbye()==spell.uid


def test_normal_theater_sacrifice_payment_still_happens():
    g,fm,fresh,spell,theater=theater_board();g.mana=2
    other=next(p for p in g.pieces_in('IN_PLAY','TOY') if p.uid!=fm.uid)
    g.move(other,'DISCARD','sacrifice')
    assert other.zone=='DECK' and g.mana==1


def test_another_sacrificed_toy_during_goodbye_does_not_get_the_exception():
    g,fm,fresh,spell,theater=theater_board();g.mana=2;g._raw_move(spell,'BEING_CAST')
    other=next(p for p in g.pieces_in('IN_PLAY','TOY') if p.uid!=fm.uid)
    g.move(other,'DISCARD','sacrifice')
    assert other.zone=='DECK' and g.mana==1


@pytest.mark.parametrize('block',['wrong_choice','no_goodbye','too_early','wrong_toy','no_replay_mana','primary_route','old_policy'])
def test_payment_override_requires_the_exact_visible_finishing_context(block):
    g,fm,fresh,spell,theater=theater_board();g._raw_move(spell,'BEING_CAST');g._raw_move(fm,'DISCARD')
    context={'choice_id':'THEATER_RETURN_TO_DECK_CHOICE','source':theater.uid,'sacrificed':fm}
    if block=='wrong_choice':context['choice_id']='SOME_OTHER_PAYMENT'
    if block=='no_goodbye':g._raw_move(spell,'DISCARD')
    if block=='too_early':g.round=7
    if block=='wrong_toy':context['sacrificed']=fresh
    if block=='no_replay_mana':g.free_toy_used=True;g.mana=0
    if block=='primary_route':
        put(g,'TCRIT001','IN_PLAY');g.progress['fm_reanimated']=2
    if block=='old_policy':g.policy='tactical_v2_ai'
    assert g.yes('YES_NO_PAY_COST',context)


def test_theater_finish_does_not_read_hidden_order_or_future_environment_rng():
    g,fm,fresh,spell,theater=theater_board();other=copy.deepcopy(g)
    other.zones['DECK'].reverse();other.rng.seed(127734)
    assert g.threadbare_goodbye_finish()==other.threadbare_goodbye_finish()
    assert g.decide(g.legal_actions())==other.decide(other.legal_actions())


@pytest.mark.parametrize('seed', [8294,8395,8443])
def test_natural_theater_loss_recovers_without_first_memory_credit(seed):
    r=Game(Catalog.load(),'OBJ05','tactical_ai',seed=seed).run()
    assert r['valid'] and r['win_status']=='ALTERNATIVE_WIN'
    assert r['progress']['fm_reanimated']==1 and len(r['progress']['reanimated'])==4
