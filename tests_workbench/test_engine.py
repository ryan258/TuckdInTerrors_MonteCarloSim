import copy
import pytest
from tuck_in_terrors_sim.catalog import Catalog, ACTIONS
from tuck_in_terrors_sim.engine import Game, Action

@pytest.fixture
def catalog(): return Catalog.load()

def piece(game, cid):
    return next(p for p in game.pieces.values() if p.card_id == cid)

def sandbox(catalog, objective='OBJ01'):
    g=Game(catalog, objective, seed=8)
    g.outcome=None; g.turn=1; g.round=1; g.phase='MAIN'
    for p in list(g.pieces.values()): g._raw_move(p,'DECK')
    g.spirits=g.memory=g.restricted_mana=0; g.mana=100
    return g

def put(g,cid,zone='HAND'):
    p=piece(g,cid); g._raw_move(p,zone); return p

def play(g,p,kind='play'):
    a=next(a for a in g.legal_actions() if a.kind==kind and a.card==p.uid)
    g.apply(a)

def activate(g,p,target=None):
    actions=[a for a in g.legal_actions() if a.kind=='ability' and a.card==p.uid]
    if target: actions=[a for a in actions if any(uid==target.uid for kind,uid in a.payment if kind!='mana')]
    g.apply(actions[0])


def test_full_deck_quantities_and_reserved_duplicate(catalog):
    g=Game(catalog,seed=0)
    assert g.total_cards==40
    assert len([p for p in g.pieces.values() if p.card_id=='TCTOY001'])==2
    assert any(p.card_id=='TCTOY001' for p in g.pieces_in('HAND'))
    assert g.fm_in('IN_PLAY')

@pytest.mark.parametrize('oid',range(1,9))
def test_setup_rules_and_bans(catalog,oid):
    g=Game(catalog,f'OBJ{oid:02}',seed=2)
    assert not ({p.card_id for p in g.pieces.values()} & set(g.objective['card_rotation']['banned_card_ids']))
    assert len(g.zones['HAND'])==(7 if oid==8 else 6 if oid==4 else 5)
    if oid==4:assert g.memory==1 and g.fm_in('HAND')  # Memory Loop's setup return follows the refill.
    if oid==8: assert g.memory==2 and g.first_memory is None
    else: assert g.first_memory is not None
    if oid==5: assert len(g.pieces_in('DISCARD','TOY'))==4 and g.memory==1
    if oid==7: assert len(g.zones['EXILE'])==3 and g.outcome is None
    g.assert_invariants()


def test_first_turn_mana_and_deadline(catalog):
    g=Game(catalog,seed=3); g.begin_turn()
    assert g.turn==g.round==g.mana==1
    while not g.outcome:
        g.end_turn()
        if not g.outcome: g.begin_turn()
    assert g.round==4 and g.outcome=='LOSS_NIGHTFALL'


def test_draw_three_uses_real_data(catalog):
    g=sandbox(catalog); p=put(g,'TCSPL001'); before=len(g.zones['DECK'])
    play(g,p)
    assert len(g.zones['DECK'])==before-3


def test_tap_ability_is_legal_paid_and_restricted(catalog):
    g=sandbox(catalog); tower=put(g,'TCTOY007','IN_PLAY'); g.mana=0
    activate(g,tower)
    assert tower.tapped and g.restricted_mana==1 and g.mana==0
    assert not [a for a in g.legal_actions() if a.kind=='ability' and a.card==tower.uid]
    spell=put(g,'TCSPL006')
    assert not [a for a in g.legal_actions() if a.kind=='play' and a.card==spell.uid]


def test_cradle_requires_both_mana_and_tap_target(catalog):
    g=sandbox(catalog); cradle=put(g,'TCRIT005','IN_PLAY'); toy=put(g,'TCTOY001','IN_PLAY')
    g.mana=0
    assert not [a for a in g.legal_actions() if a.kind=='ability' and a.card==cradle.uid]
    g.mana=1; activate(g,cradle,toy)
    assert g.mana==0 and toy.tapped and g.spirits in (1,2)


def test_rejected_action_does_not_mutate(catalog):
    g=sandbox(catalog); before=g.snapshot()
    with pytest.raises(ValueError): g.apply(Action('play',999))
    assert g.snapshot()==before


def test_sacrifice_cost_and_once_per_turn(catalog):
    g=sandbox(catalog); ritual=put(g,'TCRIT001','IN_PLAY'); cow=put(g,'TCTOY001','IN_PLAY')
    activate(g,ritual,cow)
    assert ritual.zone=='HAND' and cow.zone=='IN_PLAY'
    assert g.progress['sacrifices']==1 and g.progress['reanimations_total']==1
    g.outcome=None; play(g,ritual)
    assert not [a for a in g.legal_actions() if a.kind=='ability' and a.card==ritual.uid]


def test_creep_penalty_changes_resources(catalog):
    g=Game(catalog,'OBJ02',seed=3);g.turn=g.round=5;g.spirits=2
    before=len(g.zones['HAND']);g.creep()
    assert len(g.zones['HAND'])==before-1 and g.spirits==2


def test_zone_events_and_first_memory_doubling(catalog):
    g=sandbox(catalog);cow=put(g,'TCTOY001','IN_PLAY');g.first_memory=cow.uid
    bear=put(g,'TCTOY005','IN_PLAY');g.mana=0
    g.move(cow,'DISCARD','sacrifice')
    assert g.spirits==1 and g.mana==2
    before=len(g.zones['DECK']);g.move(cow,'IN_PLAY')
    assert len(g.zones['DECK'])==before-2 and g.spirits==3


def test_ghost_doll_replaces_exile(catalog):
    g=sandbox(catalog);doll=put(g,'TCTOY002','DISCARD');g.first_memory=doll.uid
    g.move(doll,'EXILE')
    assert doll.zone=='HAND' and g.spirits==1


def test_echo_prevention_once_per_turn(catalog):
    g=sandbox(catalog);bear=put(g,'TCTOY006','IN_PLAY')
    g.move(bear,'DISCARD')
    assert bear.zone=='IN_PLAY' and g.memory==1
    g.move(bear,'DISCARD')
    assert bear.zone=='DISCARD'


def test_beloved_friend_replaces_departure(catalog):
    g=sandbox(catalog);friend=put(g,'TCTOY010','IN_PLAY');cow=put(g,'TCTOY001','IN_PLAY')
    g.first_memory=cow.uid;friend.protected=cow.uid
    g.move(cow,'DISCARD')
    assert cow.zone=='IN_PLAY' and friend.zone=='DISCARD'
    assert g.spirits==2 and g.memory==2


def test_feeding_chair_pays_and_reaches_threshold(catalog):
    g=sandbox(catalog);chair=put(g,'TCTOY004','IN_PLAY')
    for cid in ['TCTOY001','TCTOY002','TCTOY007']:
        target=put(g,cid,'IN_PLAY');chair.tapped=False;activate(g,chair,target);g.outcome=None
    assert chair.zone=='DISCARD' and g.progress['sacrifices']==4
    assert g.spirits>=3


def test_storm_event_produced_by_casts(catalog):
    g=sandbox(catalog,'OBJ02')
    for cid in ['TCSPL006','TCSPL004','TCSPL001','TCSPL009','TCRIT005']:
        play(g,put(g,cid));g.outcome=None
    assert g.storm==5
    play(g,put(g,'TCSPL003'))
    assert g.progress['storm_event'] and g.outcome=='PRIMARY_WIN'


def test_scenario_spell_diversity_from_real_plays(catalog):
    g=sandbox(catalog,'OBJ06')
    for cid in ['TCSPL006','TCSPL004','TCSPL001','TCSPL009','TCRIT005']:
        play(g,put(g,cid))
    assert g.outcome=='PRIMARY_WIN'


def test_threadbare_reanimation_and_tax(catalog):
    g=sandbox(catalog,'OBJ05');fm=g.pieces[g.first_memory]
    g._raw_move(fm,'DISCARD')
    for _ in range(3):
        g.move(fm,'IN_PLAY');g._raw_move(fm,'DISCARD')
    g.check_win();assert g.outcome=='PRIMARY_WIN'
    g.outcome=None;card=put(g,'TCSPL001');g.round=4;g.creep()
    assert card.hand_tax==1
    g.move(card,'DISCARD');g.move(card,'HAND');assert card.hand_tax==0


def test_loop_progress_requires_reentry(catalog):
    g=sandbox(catalog,'OBJ04');cow=put(g,'TCTOY001');g.move(cow,'IN_PLAY')
    assert g.progress['loops']=={}
    for _ in range(5):g.move(cow,'HAND');g.move(cow,'IN_PLAY')
    g.check_win()
    assert g.outcome=='PRIMARY_WIN' and g.memory>=3


def test_wild_night_assigns_first_memory_on_dreamcatcher_exile(catalog):
    g=sandbox(catalog,'OBJ08');dream=put(g,'TCRIT006','IN_PLAY');cow=put(g,'TCTOY001')
    g.move(cow,'DECK_TOP');g.effects(dream,'END_PLAYER_TURN',{})
    assert cow.zone=='EXILE' and g.first_memory==cow.uid and cow.exiled_by==dream.uid


def test_unlimited_nightfall_and_explicit_budget(catalog):
    g=Game(catalog,'OBJ07',seed=1,max_turns=1);r=g.run()
    assert r['win_status']!='LOSS_NIGHTFALL'
    if not r['valid']:assert r['win_status']=='BUDGET_TURNS'

@pytest.mark.parametrize('policy',['random_ai','greedy_ai','scoring_ai'])
@pytest.mark.parametrize('oid',range(1,9))
def test_seeded_replay_and_invariants(catalog,policy,oid):
    a=Game(catalog,f'OBJ{oid:02}',policy,seed=4).run()
    b=Game(catalog,f'OBJ{oid:02}',policy,seed=4,trace=True).run()
    assert a['win_status']!='ENGINE_ERROR',a['error']
    assert a['state_hash']==b['state_hash']
    assert a['win_status']==b['win_status']


def test_unknown_nested_action_rejected(catalog):
    cards=copy.deepcopy(catalog.cards)
    cards[0]['effect_logic_list'][0]['actions'][0]['action_type']='SILENT_NO_OP'
    with pytest.raises(ValueError,match='Unsupported action'):Catalog(cards,catalog.objectives)


def test_variant_preserves_baseline(catalog):
    variant=catalog.variant([{'kind':'card','id':'TCTOY003','field':'cost','value':1}])
    assert variant.card_by_id['TCTOY003']['cost']==1
    assert catalog.card_by_id['TCTOY003']['cost']==3 and variant.hash!=catalog.hash


def test_delayed_memory_requires_unbroken_presence(catalog):
    g=sandbox(catalog,'OBJ05'); fm=put(g,'TCTOY001','IN_PLAY'); g.first_memory=fm.uid
    g.delayed_memory=[(fm.uid,fm.entry_order)]
    g._raw_move(fm,'HAND'); g._raw_move(fm,'IN_PLAY')
    before=g.memory; g.end_turn()
    assert g.memory==before


def test_wild_night_two_evolutions_stack(catalog):
    g=sandbox(catalog,'OBJ08'); fm=put(g,'TCTOY001','IN_PLAY');g.first_memory=fm.uid;g.memory=4
    g.apply(Action('evolve',fm.uid));g.apply(Action('evolve',fm.uid))
    assert fm.evolved==2 and g.memory==0 and g.evolve_used==2
    assert not any(a.kind=='evolve' for a in g.legal_actions())


def test_wild_memory_double_rechecks_zone(catalog):
    g=sandbox(catalog,'OBJ08');fm=put(g,'TCTOY001','EXILE');g.first_memory=fm.uid;g.trace_enabled=True
    g.resolve([{'action_type':'RETURN_CARD_FROM_ZONE_TO_ZONE','params':{
        'card_to_return_id':'FIRST_MEMORY','from_zone_options':['EXILE','DISCARD'],'to_zone':'HAND'}}])
    assert fm.zone=='HAND' and g.zones['HAND'].count(fm.uid)==1
    assert any(e['kind']=='wild_memory_double' for e in g.events)
    g.assert_invariants()


def test_flashback_exile_replacement_applies_during_entrance(catalog):
    g=sandbox(catalog,'OBJ08'); doll=put(g,'TCTOY011','DISCARD');g.memory=1
    g.rng.randint=lambda low,high:1  # Doll's entrance forces its only Toy to be sacrificed.
    play(g,doll,'flashback')
    assert doll.zone=='EXILE' and g.flashback_used==1 and g.memory==0
    g.assert_invariants()
