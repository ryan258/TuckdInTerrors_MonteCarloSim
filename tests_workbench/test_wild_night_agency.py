"""The final night must establish its First Memory before either victory."""
import copy
import pytest
from tuck_in_terrors_sim.catalog import Catalog
from tuck_in_terrors_sim.engine import Game
from test_engine import sandbox,put


def test_wild_night_canonical_contract_is_explicit_and_shared():
    o=Catalog.load().objective_by_id[Catalog.load().objective_id('OBJ08')]
    assert o['nightfall_turn']==9
    assert o['primary_win_condition']['params']['memory_tokens_needed']==5
    assert all(o[s+'_win_condition']['params']['requires_first_memory'] is True for s in ('primary','alternative'))


@pytest.mark.parametrize('side',['primary','alternative'])
def test_sufficient_counters_cannot_finish_before_first_memory_is_established(side):
    g=sandbox(Catalog.load(),'OBJ08');g.progress.update(rolls=20,exile_plays=5);g.memory=5
    assert g.first_memory is None
    assert not g.win_condition(g.objective[side+'_win_condition'])
    g.check_win();assert g.outcome is None


def test_dreamcatcher_establishes_memory_and_primary_has_priority_when_both_are_met():
    g=sandbox(Catalog.load(),'OBJ08');dream=put(g,'TCRIT006','IN_PLAY');toy=put(g,'TCTOY001','DECK')
    g.progress.update(rolls=10,exile_plays=5);g.memory=5
    g.move(toy,'EXILE',source=dream)
    assert g.first_memory==toy.uid
    assert g.win_condition(g.objective['primary_win_condition']) and g.win_condition(g.objective['alternative_win_condition'])
    g.check_win();assert g.outcome=='PRIMARY_WIN'


def test_unrelated_exile_does_not_satisfy_the_memory_prerequisite():
    g=sandbox(Catalog.load(),'OBJ08');toy=put(g,'TCTOY001','HAND')
    g.move(toy,'EXILE');g.progress.update(rolls=20,exile_plays=5);g.memory=5
    g.check_win();assert g.first_memory is None and g.outcome is None


def test_primary_counts_held_and_spent_memory_without_requiring_hoarding():
    g=sandbox(Catalog.load(),'OBJ08');dream=put(g,'TCRIT006','IN_PLAY');toy=put(g,'TCTOY001','DECK');g.move(toy,'EXILE',source=dream)
    g.progress['rolls']=10;g.memory=2;g.progress['memory_spent']=2
    assert not g.win_condition(g.objective['primary_win_condition'])
    g.progress['memory_spent']=3
    assert g.win_condition(g.objective['primary_win_condition'])


def test_alternative_needs_the_remembered_identity_but_not_the_primary_memory_total():
    g=sandbox(Catalog.load(),'OBJ08');dream=put(g,'TCRIT006','IN_PLAY');toy=put(g,'TCTOY001','DECK');g.move(toy,'EXILE',source=dream)
    g.progress['exile_plays']=5;g.memory=0;g.progress['rolls']=0
    g._raw_move(toy,'DISCARD')  # Remembered identity persists; staying exiled is not required.
    g.check_win();assert g.outcome=='ALTERNATIVE_WIN'


def test_classic_catalog_without_the_optional_flag_keeps_its_old_semantics():
    c=Catalog.load();objs=copy.deepcopy(c.objectives);o=next(o for o in objs if o['objective_id'].startswith('OBJ08'))
    for s in ('primary','alternative'):o[s+'_win_condition']['params'].pop('requires_first_memory')
    o['primary_win_condition']['params']['memory_tokens_needed']=1
    g=sandbox(Catalog(c.cards,objs),'OBJ08');g.progress['rolls']=10;g.memory=2
    g.check_win();assert g.first_memory is None and g.outcome=='PRIMARY_WIN'


@pytest.mark.parametrize('value',[1,'true',None])
def test_first_memory_flag_requires_a_real_boolean(value):
    c=Catalog.load();objs=copy.deepcopy(c.objectives);o=next(o for o in objs if o['objective_id'].startswith('OBJ08'))
    o['primary_win_condition']['params']['requires_first_memory']=value
    with pytest.raises(ValueError,match='requires_first_memory must be a boolean'):Catalog(c.cards,objs)


def test_dreamcatcher_offers_visible_hand_toy_without_revealing_or_consuming_deck_top():
    g=sandbox(Catalog.load(),'OBJ08');g.trace_enabled=True
    dream=put(g,'TCRIT006','IN_PLAY');cow=put(g,'TCTOY001','HAND');top=put(g,'TCSPL001','DECK');g.move(top,'DECK_TOP')
    before=list(g.zones['DECK']);g.effects(dream,'END_PLAYER_TURN',{})
    assert cow.zone=='EXILE' and g.first_memory==cow.uid and cow.exiled_by==dream.uid
    assert g.zones['DECK']==before
    choice=next(e for e in g.events if e['kind']=='choice' and e['purpose']=='remember')
    assert choice['options']==[cow.uid] and choice['chosen']==cow.uid


def test_player_can_decline_the_hand_choice_and_use_the_normal_deck_exile():
    g=sandbox(Catalog.load(),'OBJ08');dream=put(g,'TCRIT006','IN_PLAY');cow=put(g,'TCTOY001','HAND');top=put(g,'TCSPL001','DECK');g.move(top,'DECK_TOP')
    original=g.choose
    g.choose=lambda candidates,purpose='value',optional=False,context=None: None if purpose=='remember' else original(candidates,purpose,optional,context)
    g.effects(dream,'END_PLAYER_TURN',{})
    assert cow.zone=='HAND' and top.zone=='EXILE' and g.first_memory is None


def test_no_hand_toy_uses_normal_dreamcatcher_exile():
    g=sandbox(Catalog.load(),'OBJ08');dream=put(g,'TCRIT006','IN_PLAY');cow=put(g,'TCTOY001','DECK');g.move(cow,'DECK_TOP')
    g.effects(dream,'END_PLAYER_TURN',{})
    assert cow.zone=='EXILE' and g.first_memory==cow.uid


def test_after_remembering_dreamcatcher_uses_deck_and_does_not_replace_identity():
    g=sandbox(Catalog.load(),'OBJ08');dream=put(g,'TCRIT006','IN_PLAY');cow=put(g,'TCTOY001','HAND')
    g.effects(dream,'END_PLAYER_TURN',{});ghost=put(g,'TCTOY002','HAND');top=put(g,'TCSPL001','DECK');g.move(top,'DECK_TOP')
    g.effects(dream,'END_PLAYER_TURN',{})
    assert g.first_memory==cow.uid and ghost.zone=='HAND' and top.zone=='EXILE'


def test_hand_choice_can_establish_memory_even_when_the_deck_is_empty():
    g=sandbox(Catalog.load(),'OBJ08')
    for p in list(g.pieces.values()):g._raw_move(p,'DISCARD')
    dream=put(g,'TCRIT006','IN_PLAY');cow=put(g,'TCTOY001','HAND')
    g.effects(dream,'END_PLAYER_TURN',{})
    assert not g.zones['DECK'] and g.first_memory==cow.uid and cow.zone=='EXILE'


def test_hand_selection_is_independent_of_hidden_deck_order_and_future_rng():
    g=sandbox(Catalog.load(),'OBJ08');dream=put(g,'TCRIT006','IN_PLAY');cow=put(g,'TCTOY001','HAND');other=copy.deepcopy(g)
    other.zones['DECK'].reverse();other.rng.seed(151919)
    g.effects(dream,'END_PLAYER_TURN',{});other.effects(other.pieces[dream.uid],'END_PLAYER_TURN',{})
    assert g.first_memory==other.first_memory==cow.uid


def test_archived_setup_without_hand_choice_keeps_deck_exile_behavior():
    c=Catalog.load();objs=copy.deepcopy(c.objectives);o=next(o for o in objs if o['objective_id'].startswith('OBJ08'));o['first_memory_setup']['params'].pop('allow_hand_choice')
    g=sandbox(Catalog(c.cards,objs),'OBJ08');dream=put(g,'TCRIT006','IN_PLAY');cow=put(g,'TCTOY001','HAND');top=put(g,'TCSPL001','DECK');g.move(top,'DECK_TOP')
    g.effects(dream,'END_PLAYER_TURN',{})
    assert cow.zone=='HAND' and top.zone=='EXILE' and g.first_memory is None


@pytest.mark.parametrize('value',[1,'true',None])
def test_hand_choice_flag_requires_a_boolean(value):
    c=Catalog.load();objs=copy.deepcopy(c.objectives);o=next(o for o in objs if o['objective_id'].startswith('OBJ08'));o['first_memory_setup']['params']['allow_hand_choice']=value
    with pytest.raises(ValueError,match='allow_hand_choice must be a boolean'):Catalog(c.cards,objs)
