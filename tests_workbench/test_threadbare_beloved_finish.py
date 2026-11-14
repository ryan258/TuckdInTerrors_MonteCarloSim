"""Use Beloved Friend's optional protection only when it helps the night."""
import copy
import pytest
from tuck_in_terrors_sim.catalog import Catalog
from tuck_in_terrors_sim.engine import Game
from test_threadbare_late_finish import finish_board
from test_threadbare_routing import put


def protected_board():
    g,fm,fresh,spell=finish_board()
    friend=put(g,'TCTOY010','IN_PLAY');friend.protected=fm.uid;g.trace_enabled=True
    return g,fm,fresh,spell,friend


@pytest.mark.parametrize('theater',[False,True])
@pytest.mark.parametrize('replay',['free','paid','restricted'])
def test_protected_finish_uses_legal_actions_and_keeps_friend(theater,replay):
    g,fm,fresh,spell,friend=protected_board()
    if theater:put(g,'TCRIT007','IN_PLAY')
    g.free_toy_used=replay!='free'
    g.mana=g.mana_cost(spell)+(3 if replay=='paid' else 0)
    g.restricted_mana=3 if replay=='restricted' else 0
    a=g.decide(g.legal_actions());assert a.card==spell.uid;g.apply(a)
    assert fm.zone=='HAND' and friend.zone=='IN_PLAY'
    assert not g.fm_prevention_used and g.progress['fm_reanimated']==1
    assert any(e['kind']=='choice' and e['purpose']=='YES_NO' and e['chosen'] is False for e in g.events)
    a=g.decide(g.legal_actions());assert a.card==fm.uid;g.apply(a)
    assert fresh.zone=='IN_PLAY' and g.outcome=='ALTERNATIVE_WIN'
    assert g.progress['fm_reanimated']==1 and len(g.progress['reanimated'])==4


def test_normal_protection_still_saves_first_memory():
    g,fm,fresh,spell,friend=protected_board();g.fm_prevention_used=True
    assert not g.move(fm,'DISCARD','sacrifice')
    assert fm.zone=='IN_PLAY' and friend.zone=='DISCARD'


@pytest.mark.parametrize('block',['wrong_choice','no_goodbye','early','wrong_toy','wrong_origin','wrong_destination','wrong_reason','wrong_source','missing_source','not_attached','not_in_play','insufficient_mana','primary_route','old_policy','scoring','wrong_objective','no_fresh','exile_marked','wrong_count','unknown_protector'])
def test_refusal_requires_exact_visible_finishing_context(block):
    g,fm,fresh,spell,friend=protected_board();g._raw_move(spell,'BEING_CAST')
    ctx={'choice_id':'SACRIFICE_BELOVED_FRIEND_CHOICE','event_card':fm,'origin':'IN_PLAY','destination':'DISCARD','reason':'sacrifice','source':friend.uid}
    if block=='wrong_choice':ctx['choice_id']='UNRELATED_OPTIONAL_CHOICE'
    if block=='no_goodbye':g._raw_move(spell,'DISCARD')
    if block=='early':g.round=7
    if block=='wrong_toy':ctx['event_card']=fresh
    if block=='wrong_origin':ctx['origin']='HAND'
    if block=='wrong_destination':ctx['destination']='EXILE'
    if block=='wrong_reason':ctx['reason']='effect'
    if block=='wrong_source':ctx['source']=fm.uid
    if block=='missing_source':ctx.pop('source')
    if block=='not_attached':friend.protected=fresh.uid
    if block=='not_in_play':g._raw_move(friend,'DISCARD')
    if block=='insufficient_mana':g.free_toy_used=True;g.mana=g.restricted_mana=0
    if block=='primary_route':put(g,'TCRIT001','IN_PLAY');g.progress['fm_reanimated']=2
    if block=='old_policy':g.policy='tactical_v2_ai'
    if block=='scoring':g.policy='scoring_ai'
    if block=='wrong_objective':g.number=4
    if block=='no_fresh':g.progress['reanimated']={'TCTOY001','TCTOY003',fresh.card_id}
    if block=='exile_marked':fm.exile_on_leave=True
    if block=='wrong_count':g.progress['reanimated']={'TCTOY003'}
    if block=='unknown_protector':put(g,'TCTOY005','IN_PLAY').protected=fm.uid
    assert g.yes('YES_NO',ctx)


def test_midgame_reservation_recognizes_attached_friends_optional_protection():
    g,fm,fresh,spell,friend=protected_board();g.round=4
    assert g.threadbare_reserve_goodbye()==spell.uid


def test_finish_does_not_read_hidden_order_or_future_environment_rng():
    g,fm,fresh,spell,friend=protected_board();other=copy.deepcopy(g)
    other.zones['DECK'].reverse();other.rng.seed(191919)
    before=g.rng.getstate(),g.ai_rng.getstate()
    assert g.threadbare_goodbye_finish()==other.threadbare_goodbye_finish()
    assert (g.rng.getstate(),g.ai_rng.getstate())==before
    assert g.decide(g.legal_actions())==other.decide(other.legal_actions())
    assert g.rng.getstate()==before[0]  # Ordinary action tie breaking may use the AI stream.


@pytest.mark.parametrize('seed',[72016,72044,8163,8466,78026,8688,80053])
def test_natural_development_losses_recover_with_no_extra_first_memory_credit(seed):
    r=Game(Catalog.load(),'OBJ05','tactical_ai',seed=seed).run()
    assert r['valid'] and r['win_status']=='ALTERNATIVE_WIN'
    assert r['progress']['fm_reanimated']==1 and len(r['progress']['reanimated'])==4
