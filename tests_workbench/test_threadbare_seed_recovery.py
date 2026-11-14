"""Recover the fallback tie without changing secured First Memory decisions."""
import copy
import pytest
from tuck_in_terrors_sim.engine import Game
from tuck_in_terrors_sim.catalog import Catalog
from test_threadbare_routing import state,put


def fallback():
    g,fm=state()
    keeper=put(g,'TCTOY009','DISCARD');animator=put(g,'TCTOY012','DISCARD')
    actions=g.legal_actions()
    ka=next(a for a in actions if a.kind=='flashback' and a.card==keeper.uid)
    aa=next(a for a in actions if a.kind=='flashback' and a.card==animator.uid)
    return g,keeper,animator,actions,ka,aa


def test_fallback_chooses_deterministic_memory_source_over_tied_animator():
    g,k,a,actions,ka,aa=fallback()
    assert g.tactical_score_v2(ka,actions)==g.tactical_score_v2(aa,actions)
    assert g.decide(actions)==ka
    g.apply(ka)
    assert k.card_id in g.progress['reanimated'] and k.exile_on_leave


@pytest.mark.parametrize('change',['animator_absent','keeper_counted','animator_counted','different_score'])
def test_fallback_preference_requires_two_fresh_equally_ranked_legal_targets(change):
    g,k,a,actions,ka,aa=fallback()
    if change=='animator_absent':g._raw_move(a,'DECK')
    if change=='keeper_counted':g.progress['reanimated'].add(k.card_id)
    if change=='animator_counted':g.progress['reanimated'].add(a.card_id)
    if change=='different_score':
        g.first_memory=a.uid;g.progress['fm_reanimated']=2  # An immediate primary must rank higher.
    actions=g.legal_actions()
    assert g.tactical_score(ka,actions)==g.tactical_score_v2(ka,actions)
    if change=='different_score':assert g.decide(actions)==aa


def test_keeper_preference_is_not_applied_inside_a_secured_primary_route():
    g,k,a,actions,ka,aa=fallback();put(g,'TCRIT001','IN_PLAY')
    actions=g.legal_actions();assert g.threadbare_route()['route']=='primary'
    assert g.tactical_score(ka,actions)==g.tactical_score_v2(ka,actions)-400
    assert g.decide(actions).kind=='ability'


def test_fallback_tie_does_not_inspect_hidden_order_or_future_rng():
    g,k,a,actions,ka,aa=fallback();other=copy.deepcopy(g)
    other.zones['DECK'].reverse();other.rng.seed(12345678)
    assert g.decide(actions)==other.decide(other.legal_actions())==ka


@pytest.mark.parametrize('seed,outcome',[(72032,'ALTERNATIVE_WIN'),(8170,'PRIMARY_WIN')])
def test_natural_seed_recovers_alternative_and_preserves_rejected_candidate_primary(seed,outcome):
    g=Game(Catalog.load(),'OBJ05','tactical_ai',seed=seed,trace=True);r=g.run()
    assert r['valid'] and r['win_status']==outcome
    if seed==72032:
        assert r['turns_taken']==6 and r['progress']['fm_reanimated']==1
        assert len(r['progress']['reanimated'])==4
        assert not any(e['kind']=='route' and e['route']=='primary' for e in r['trace'])
    else:assert r['progress']['fm_reanimated']==3
