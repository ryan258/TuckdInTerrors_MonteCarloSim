"""Visible-engine route choice, conservative fallback, and legal recurrence."""
import copy
import pytest
from tuck_in_terrors_sim.catalog import Catalog
from tuck_in_terrors_sim.engine import Game


def state(round_number=3):
    g=Game(Catalog.load(),'OBJ05','tactical_ai',seed=12)
    for p in list(g.pieces.values()):g._raw_move(p,'DECK')
    g.turn=g.round=round_number;g.phase='MAIN';g.mana=round_number
    g.memory=1;g.spirits=0;g.outcome=None
    fm=put(g,'TCTOY001','IN_PLAY');g.first_memory=fm.uid
    g.progress['fm_reanimated']=1;g.progress['reanimated']={fm.card_id};g.progress['reanimations_total']=1
    return g,fm


def put(g,cid,zone):
    p=next(p for p in g.pieces.values() if p.card_id==cid and p.zone=='DECK')
    g._raw_move(p,zone);return p


def test_route_uses_known_cuddles_and_completes_primary_with_real_actions():
    g,fm=state();ritual=put(g,'TCRIT001','IN_PLAY')
    assert g.threadbare_route()['route']=='primary'
    a=g.decide(g.legal_actions())
    assert a.kind=='ability' and a.card==ritual.uid and ('sacrifice',fm.uid) in a.payment
    g.apply(a);assert g.progress['fm_reanimated']==2 and not g.outcome
    g.apply(g.decide(g.legal_actions()))  # Park Cuddles rather than discard the recovery line.
    assert ritual.zone=='IN_PLAY'
    g.end_turn();g.begin_turn()
    g.apply(g.decide(g.legal_actions()))
    assert g.outcome=='PRIMARY_WIN'


def test_no_engine_no_commitment_even_with_one_reanimation_recorded():
    g,fm=state()
    assert g.threadbare_route()['route']=='alternative'
    put(g,'TCRIT001','DECK')  # A hidden copy does not supply an engine.
    assert g.threadbare_route()['route']=='alternative'


def test_late_or_exile_marked_first_memory_keeps_alternative_route():
    g,fm=state(8);put(g,'TCRIT001','IN_PLAY')
    assert g.threadbare_route()['route']=='alternative'
    g.round=3;fm.exile_on_leave=True
    assert g.threadbare_route()['route']=='alternative'


def test_unaffordable_held_ritual_does_not_start_a_primary_commitment():
    g,fm=state();r=put(g,'TCRIT001','HAND');g.mana=0;r.hand_tax=20
    assert g.threadbare_route()['route']=='alternative'


def test_known_next_turn_mana_can_reserve_a_visible_engine():
    g,fm=state(1);r=put(g,'TCRIT001','HAND');g.mana=1
    route=g.threadbare_route()
    assert route['route']=='primary' and not route['ready_this_turn']


def test_primary_route_preserves_flashback_instead_of_spending_it_on_unrelated_toy():
    g,fm=state(1);r=put(g,'TCRIT001','HAND');toy=put(g,'TCTOY007','DISCARD');g.mana=1
    a=next(a for a in g.legal_actions() if a.kind=='flashback' and a.card==toy.uid)
    assert g.tactical_score(a,g.legal_actions())<g.tactical_score(next(a for a in g.legal_actions() if a.kind=='pass'),g.legal_actions())


def test_used_ritual_needs_a_real_hand_slot_or_affordable_parking():
    g,fm=state();r=put(g,'TCRIT001','HAND');g.used_abilities.add((r.uid,0))
    g.progress['fm_reanimated']=2;g.progress['reanimations_total']=7;g.mana=0
    assert g.threadbare_route()['route']=='alternative'
    g.mana=2
    assert g.threadbare_route()['route']=='primary'


def test_discards_preserve_held_engine_when_the_slot_is_credible():
    g,fm=state();r=put(g,'TCRIT001','HAND');other=put(g,'TCTOY003','HAND')
    g.used_abilities.add((r.uid,0));g.progress['fm_reanimated']=2;g.mana=0
    assert g.threadbare_route()['route']=='primary'
    assert g.choose([r,other],'discard').uid==other.uid


def test_route_and_choices_do_not_read_hidden_order_or_future_rng():
    a,fm=state();put(a,'TCRIT001','IN_PLAY');b=copy.deepcopy(a)
    b.zones['DECK'].reverse();b.rng.seed(139999)
    assert a.threadbare_route()==b.threadbare_route()
    assert a.decide(a.legal_actions())==b.decide(b.legal_actions())


def test_route_trace_explains_the_visible_engine():
    g,fm=state();g.trace_enabled=True;r=put(g,'TCRIT001','IN_PLAY')
    g.decide(g.legal_actions())
    event=next(e for e in g.events if e['kind']=='route')
    assert event['route']=='primary' and event['engine']==r.uid


def test_natural_setup_preserves_first_memory_when_free_plushcaller_is_available():
    g=Game(Catalog.load(),'OBJ05','tactical_ai',seed=7100)
    g.begin_turn();a=g.decide(g.legal_actions())
    assert a.kind=='free_toy' and g.pieces[a.card].card_id=='TCTOY003'
    g.apply(a)
    assert g.fm_in('IN_PLAY') and not g.pieces[g.first_memory].exile_on_leave
    assert g.flashback_used==0


@pytest.mark.parametrize('objective',['OBJ01','OBJ02','OBJ03','OBJ04','OBJ06','OBJ07','OBJ08'])
def test_current_policy_retains_v2_behavior_outside_threadbare(objective):
    catalog=Catalog.load()
    current=Game(catalog,objective,'tactical_ai',seed=4).run()
    control=Game(catalog,objective,'tactical_v2_ai',seed=4).run()
    assert current['state_hash']==control['state_hash']
