"""Late Goodbye/Plushcaller finish, with visible resources and route safeguards."""
import copy
import pytest
from tuck_in_terrors_sim.catalog import Catalog
from tuck_in_terrors_sim.engine import Game
from test_threadbare_routing import state,put


def finish_board():
    g,_=state(8);fm=put(g,'TCTOY003','IN_PLAY');g.first_memory=fm.uid
    g.progress.update(reanimated={'TCTOY001','TCTOY002','TCTOY003'},fm_reanimated=1,reanimations_total=3)
    g.flashback_used=1  # Isolate the replay finish; unused Flashback can win directly.
    fresh=put(g,'TCTOY007','DISCARD');spell=put(g,'TCSPL010','HAND')
    return g,fm,fresh,spell


@pytest.mark.parametrize('payment',['free_toy','paid_toy','restricted_mana'])
def test_goodbye_finishes_alternative_with_actual_legal_actions(payment):
    g,fm,fresh,spell=finish_board()
    if payment=='free_toy':g.mana=g.mana_cost(spell)
    else:
        g.free_toy_used=True
        g.mana=g.mana_cost(spell)+(3 if payment=='paid_toy' else 0)
        g.restricted_mana=3 if payment=='restricted_mana' else 0
    a=g.decide(g.legal_actions());assert a.card==spell.uid
    g.apply(a)
    assert fm.zone=='HAND' and not g.fm_prevention_used and not g.outcome
    assert g.progress['fm_reanimated']==1  # A hand return is not a reanimation.
    a=g.decide(g.legal_actions());assert a.card==fm.uid
    g.apply(a)
    assert fresh.zone=='IN_PLAY' and g.outcome=='ALTERNATIVE_WIN'
    assert g.progress['fm_reanimated']==1 and len(g.progress['reanimated'])==4


@pytest.mark.parametrize('block',['early','exile_marked','no_fresh_design','two_designs','no_replay_mana','unknown_protector','different_fm','primary_route'])
def test_late_finish_declines_unsecured_or_primary_conflicting_lines(block):
    g,fm,fresh,spell=finish_board()
    if block=='early':g.round=7
    if block=='exile_marked':fm.exile_on_leave=True
    if block=='no_fresh_design':g.progress['reanimated']={'TCTOY001','TCTOY003',fresh.card_id}
    if block=='two_designs':g.progress['reanimated']={'TCTOY001','TCTOY003'}
    if block=='no_replay_mana':g.free_toy_used=True;g.mana=g.mana_cost(spell)
    if block=='unknown_protector':put(g,'TCTOY005','IN_PLAY').protected=fm.uid
    if block=='different_fm':g.first_memory=next(p.uid for p in g.pieces_in('IN_PLAY') if p.card_id=='TCTOY001')
    if block=='primary_route':
        put(g,'TCRIT001','IN_PLAY');g.progress['fm_reanimated']=2
    assert not g.threadbare_goodbye_finish(g.mana-g.mana_cost(spell))
    if block=='primary_route':
        assert g.threadbare_route()['route']=='primary'
        assert g.decide(g.legal_actions()).kind=='ability'


def test_prevention_and_targeting_only_change_during_goodbye_resolution():
    g,fm,fresh,spell=finish_board()
    assert g.threadbare_prevention({'destination':'DISCARD'})
    assert g.choose(g.pieces_in('IN_PLAY','TOY'),'sacrifice').uid!=fm.uid
    g._raw_move(spell,'BEING_CAST')
    assert not g.threadbare_prevention({'destination':'DISCARD'})
    assert g.threadbare_prevention({'destination':'EXILE'})
    assert g.choose(g.pieces_in('IN_PLAY','TOY'),'sacrifice').uid==fm.uid


def test_late_finish_does_not_read_hidden_order_or_future_environment_rng():
    g,fm,fresh,spell=finish_board();other=copy.deepcopy(g)
    other.zones['DECK'].reverse();other.rng.seed(324456)
    assert g.threadbare_goodbye_finish()==other.threadbare_goodbye_finish()
    assert g.decide(g.legal_actions())==other.decide(other.legal_actions())


@pytest.mark.parametrize('seed,outcome',[(72029,'ALTERNATIVE_WIN'),(8173,'ALTERNATIVE_WIN'),(8290,'PRIMARY_WIN'),(72032,'ALTERNATIVE_WIN')])
def test_natural_loss_recovery_and_previous_route_wins(seed,outcome):
    r=Game(Catalog.load(),'OBJ05','tactical_ai',seed=seed).run()
    assert r['valid'] and r['win_status']==outcome
    if seed in (72029,8173):assert r['progress']['fm_reanimated']==1 and len(r['progress']['reanimated'])==4
