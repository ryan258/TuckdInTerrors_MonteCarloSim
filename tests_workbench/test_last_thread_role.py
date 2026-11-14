"""Literal role comparisons and optional recovery, using paid legal plays."""
import copy
import pytest
from tuck_in_terrors_sim.catalog import Catalog
from tuck_in_terrors_sim.engine import Game
from tuck_in_terrors_sim.play import PlayStore
from test_card_examples import Table,put,cast
from test_play import state as human_state,put as human_put
from test_threadbare_routing import state as route_state,put as route_put
from test_play import first,submit,complete


def last_thread_offer(store):
    view=store.create('OBJ05',2)
    for _ in range(40):
        request=view['request'];assert request is not None
        if request['kind']=='yes_no' and 'Last Thread' in request['prompt']:return view
        answer=first(view)
        if request['kind']=='action':
            ids={p['uid']:p.get('card_id') for cards in view['zones'].values() for p in cards}
            option=next((o for o in request['options'] if o['action']['kind']=='play' and ids.get(o['action']['card'])=='TCSPL007'),None)
            if option:answer=option['id']
        view=submit(store,view,answer)
    raise AssertionError('Declared ordinary-opening recovery offer was not reached')


@pytest.mark.parametrize('answer,zone',[('yes','HAND'),('no','DISCARD')])
def test_normal_opening_can_cold_resume_and_restore_inside_the_new_choice(tmp_path,answer,zone):
    store=PlayStore(tmp_path/'play.sqlite3');pending=last_thread_offer(store);export=store.export(pending['id'])
    reopened=PlayStore(store.path).get(pending['id']);assert reopened['request']==pending['request']
    restored=store.restore(export);assert restored['request']==pending['request']
    ended=submit(store,restored,answer)
    fm=next(p for p in ended['zones'][zone] if p['first_memory'])
    assert fm and ended['progress']['fm_reanimated']==0
    resumed=store.restore(store.export(ended['id']))
    assert resumed['request']==ended['request'] and resumed['zones']==ended['zones']
    final=complete(store,resumed)
    assert store.restore(store.export(final['id']))['state_hash']==final['state_hash']


@pytest.mark.parametrize('cid,expected',[('TCSPL006',1),('TCSPL007',0)])
def test_nightlight_has_the_resource_role_when_memory_is_already_in_play(cid,expected):
    g=Table();fm=put(g,'TCTOY007','IN_PLAY');g.first_memory=fm.uid
    toy=put(g,'TCTOY008','IN_PLAY');spell=put(g,cid);g.mana=1;deck=len(g.zones['DECK'])
    cast(g,spell);assert g.mana==0 and len(g.zones['DECK'])==deck-1
    g.move(toy,'DISCARD','sacrifice');assert g.spirits==expected and g.memory==0


@pytest.mark.parametrize('cid,zone',[('TCSPL006','DISCARD'),('TCSPL007','HAND')])
def test_last_thread_has_the_recovery_role_when_memory_is_in_discard(cid,zone):
    g=Table();fm=put(g,'TCTOY007','DISCARD');g.first_memory=fm.uid;spell=put(g,cid);g.mana=1
    cast(g,spell);assert fm.zone==zone and g.mana==0
    assert g.progress['fm_reanimated']==g.progress['reanimations_total']==0
    assert g.free_toy_used is False  # Recovery itself does not play anything.
    if zone=='HAND':
        cast(g,fm,'free_toy');assert fm.zone=='IN_PLAY' and g.free_toy_used
        assert g.progress['fm_reanimated']==0


def test_declining_recovery_still_draws_and_does_not_add_a_temporary_reward():
    g=Table();fm=put(g,'TCTOY007','DISCARD');g.first_memory=fm.uid;g.optional['YES_NO']=False
    spell=put(g,'TCSPL007');deck=len(g.zones['DECK']);cast(g,spell)
    assert fm.zone=='DISCARD' and len(g.zones['DECK'])==deck-1 and not g.temp_effects


@pytest.mark.parametrize('zone',['HAND','DECK','EXILE','IN_PLAY','none'])
def test_only_the_remembered_physical_copy_in_discard_can_be_recovered(zone):
    g=Table();fm=put(g,'TCTOY001','DISCARD');other=put(g,'TCTOY001','DISCARD')
    g.first_memory=fm.uid if zone!='none' else None
    if zone!='none':g._raw_move(fm,zone)
    # Keep a designated deck copy away from the draw, without revealing it to a policy.
    if zone=='DECK':g.zones['DECK'].remove(fm.uid);g.zones['DECK'].append(fm.uid)
    cast(g,put(g,'TCSPL007'))
    assert other.zone=='DISCARD' and fm.zone==('DISCARD' if zone=='none' else zone)


@pytest.mark.parametrize('answer,zone',[('yes','HAND'),('no','DISCARD')])
def test_human_has_a_labeled_accept_or_decline_choice(answer,zone):
    g,recorder=human_state(lambda request:answer)
    fm=human_put(g,'TCTOY007','DISCARD');g.first_memory=fm.uid
    spell=human_put(g,'TCSPL007','HAND');g.mana=1;deck=len(g.zones['DECK'])
    g.apply(next(a for a in g.legal_actions() if a.kind=='play' and a.card==spell.uid))
    assert fm.zone==zone and g.mana==0 and len(g.zones['DECK'])==deck-1
    assert len(recorder.requests)==1 and recorder.requests[0]['kind']=='yes_no'
    assert 'leave it in discard' in recorder.requests[0]['prompt']
    assert g.progress['fm_reanimated']==0


def test_loop_recovery_counts_a_fresh_design_but_never_a_reanimation():
    g=Table('OBJ04')
    for cid in ['TCTOY001','TCTOY002']:
        toy=put(g,cid,'DISCARD');g.move(toy,'HAND')
    fm=put(g,'TCTOY007','DISCARD');g.first_memory=fm.uid;g.mana=1
    cast(g,put(g,'TCSPL007'))
    assert g.outcome=='ALTERNATIVE_WIN' and len(g.progress['returned'])==3
    assert g.memory==1 and g.progress['fm_reanimated']==0 and not g.progress['game_loops']


def secured_route():
    g,fm=route_state(3);g._raw_move(fm,'DISCARD')
    route_put(g,'TCTOY007','IN_PLAY');route_put(g,'TCRIT001','IN_PLAY')
    spell=route_put(g,'TCSPL007','HAND')
    assert g.threadbare_route()['route']=='primary'
    return g,fm,spell


def test_tactical_declines_the_optional_return_without_abandoning_secured_primary():
    g,fm,spell=secured_route();g.trace_enabled=True
    g.apply(next(a for a in g.legal_actions() if a.kind=='play' and a.card==spell.uid))
    assert fm.zone=='DISCARD' and any('secured recurrence' in e.get('reason','') for e in g.events)
    g.apply(g.decide(g.legal_actions()));assert fm.zone=='IN_PLAY' and g.progress['fm_reanimated']==2


@pytest.mark.parametrize('scope',['wrong_choice','wrong_source','not_resolving','no_route','old_policy','scoring','different_objective'])
def test_primary_safeguard_requires_the_exact_current_tactical_context(scope):
    g,fm,spell=secured_route();g._raw_move(spell,'BEING_CAST')
    ctx={'choice_id':'LAST_THREAD_RETURN_FIRST_MEMORY','source':spell.uid}
    if scope=='wrong_choice':ctx['choice_id']='OTHER_OPTIONAL_EFFECT'
    if scope=='wrong_source':ctx['source']=fm.uid
    if scope=='not_resolving':g._raw_move(spell,'HAND')
    if scope=='no_route':
        for p in g.pieces_in('IN_PLAY','RITUAL'):g._raw_move(p,'EXILE')
    if scope=='old_policy':g.policy='tactical_v2_ai'
    if scope=='scoring':g.policy='scoring_ai'
    if scope=='different_objective':g.number=4
    assert g.yes('YES_NO',ctx)


def test_primary_safeguard_does_not_inspect_hidden_order_or_randomness():
    g,fm,spell=secured_route();g._raw_move(spell,'BEING_CAST');other=copy.deepcopy(g)
    other.zones['DECK'].reverse();other.rng.seed(133999)
    rng=g.rng.getstate(),g.ai_rng.getstate();ctx={'choice_id':'LAST_THREAD_RETURN_FIRST_MEMORY','source':spell.uid}
    assert not g.yes('YES_NO',ctx) and not other.yes('YES_NO',ctx)
    assert (g.rng.getstate(),g.ai_rng.getstate())==rng
