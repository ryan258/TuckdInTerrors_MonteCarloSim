"""Controlled tabletop positions: expected card behavior, not win-rate evidence.

Resources/positions are declared fixtures; every tested play/activation pays its
real legal costs. Expectations below are independent of effect JSON parameters.
"""
import pytest
from tuck_in_terrors_sim.catalog import Catalog
from tuck_in_terrors_sim.engine import Game


class Table(Game):
    def __init__(self, objective='OBJ01', catalog=None):
        self.targets={};self.optional={}
        super().__init__(catalog or Catalog.load(),objective,'scoring_ai',8,trace=True)
        self.outcome=None;self.error=None;self.first_memory=None
        self.turn=self.round=1;self.phase='MAIN';self.mana=30
        self.spirits=self.memory=self.empowered=self.restricted_mana=0
        for p in list(self.pieces.values()):
            self._raw_move(p,'DECK');p.tapped=False;p.entered=p.entry_order=0
            p.exile_on_leave=p.face_down=p.animated=False;p.evolved=p.hand_tax=0
            p.protected=p.exiled_by=None;p.counters.clear()
        for k,v in self.progress.items():
            if isinstance(v,(set,dict)):v.clear()
            else:self.progress[k]=False if type(v) is bool else 0
        for value in [self.used_abilities,self.left_this_turn,self.awaiting_reentry,self.echo_prevented]:value.clear()
        self.free_toy_used=False;self.flashback_used=self.evolve_used=self.discard_play_used=0
        self.fm_prevention_used=False;self.delayed_memory=[];self.temp_effects=[]
        self.creep_offset=self.creep_skips=0;self.creep_happened=False;self.creep_replacement=None
        self.protect_spirits=False;self.storm=self.drawn_this_turn=self.extra_turns=0

    def choose(self,candidates,purpose='value',optional=False,context=None):
        if not candidates:return None
        if purpose in self.targets:
            target=self.targets[purpose]
            if callable(target):target=target(candidates)
            if target is None and optional:return None
            if target in candidates:return target
            raise AssertionError('The expected target was not offered: '+purpose)
        return candidates[0]

    def yes(self,purpose='optional',context=None):return self.optional.get(purpose,True)


def put(g,cid,zone='HAND'):
    p=next(p for p in g.pieces_in('DECK') if p.card_id==cid);g._raw_move(p,zone)
    if getattr(g,'_example_started',False):g.emit('fixture_placement',card=p.uid,zone=zone)
    return p


def start(g):
    if not getattr(g,'_example_started',False):
        g._example_started=True;g.example_initial=g.snapshot()
        g.events=[];g.action_history=[];g.emit('fixture_initial',state=g.example_initial)


def cast(g,p,kind='play'):
    start(g)
    a=next(a for a in g.legal_actions() if a.kind==kind and a.card==p.uid);g.apply(a);return a


def ability(g,p,target=None,effect=None):
    start(g)
    choices=[a for a in g.legal_actions() if a.kind=='ability' and a.card==p.uid and (effect is None or a.effect==effect)]
    if target:choices=[a for a in choices if any(uid==target.uid for k,uid in a.payment if k!='mana')]
    assert choices,'The described payment must be legal.'
    g.apply(choices[0]);return choices[0]


def test_toy001_cow_entrance_departure_and_return():
    g=Table();cow=put(g,'TCTOY001');cast(g,cow)
    assert g.spirits==1
    g.move(cow,'DISCARD');assert g.spirits==2
    caller=put(g,'TCTOY003');g.targets['reanimate']=cow;cast(g,caller)
    assert g.spirits==4 and cow.zone=='IN_PLAY' and cow.exile_on_leave


def test_toy002_ghost_first_memory_replaces_discard_exile():
    g=Table();ghost=put(g,'TCTOY002','IN_PLAY');g.move(ghost,'DISCARD');assert g.spirits==1
    g.first_memory=ghost.uid;assert not g.move(ghost,'EXILE')
    assert ghost.zone=='HAND' and g.spirits==2
    other=put(g,'TCTOY002','DISCARD');g.move(other,'EXILE');assert other.zone=='EXILE'


@pytest.mark.parametrize('remembered',[True,False])
def test_toy003_plushcaller_reanimation_restriction_and_delayed_memory(remembered):
    g=Table();toy=put(g,'TCTOY007','DISCARD');g.first_memory=toy.uid if remembered else None
    caller=put(g,'TCTOY003');g.targets['reanimate']=toy;cast(g,caller)
    assert toy.zone=='IN_PLAY' and toy.exile_on_leave is not remembered
    assert g.memory==0
    g.end_turn();assert g.memory==int(remembered)


def test_toy004_feeding_chair_counter_cost_and_threshold():
    g=Table();chair=put(g,'TCTOY004','IN_PLAY');first=put(g,'TCTOY007','IN_PLAY');g.first_memory=first.uid
    ability(g,chair,first);assert g.memory==1 and chair.counters['FEEDING']==1 and first.zone=='DISCARD'
    assert not [a for a in g.legal_actions() if a.kind=='ability' and a.card==chair.uid]
    for cid in ['TCTOY008','TCTOY009']:
        g.end_turn();g.begin_turn();target=put(g,cid,'IN_PLAY');ability(g,chair,target)
    assert chair.zone=='DISCARD' and g.spirits==3 and g.progress['sacrifices']==4


def test_toy005_dirge_distinguishes_first_memory_and_own_departure():
    g=Table();bear=put(g,'TCTOY005','IN_PLAY');cow=put(g,'TCTOY001','IN_PLAY');g.first_memory=cow.uid;g.mana=0
    g.move(cow,'DISCARD');assert g.mana==2
    before=len(g.zones['DECK']);g.move(cow,'IN_PLAY');assert len(g.zones['DECK'])==before-2
    g.mana=0;g.move(bear,'DISCARD');assert g.mana==0


def test_toy006_echo_return_and_once_per_turn_prevention():
    g=Table();fm=put(g,'TCTOY007','DISCARD');g.first_memory=fm.uid;bear=put(g,'TCTOY006');cast(g,bear)
    assert fm.zone=='HAND';assert not g.move(bear,'DISCARD');assert bear.zone=='IN_PLAY' and g.memory==1
    assert g.move(bear,'DISCARD') and bear.zone=='DISCARD'


def test_toy007_tower_mana_is_restricted_to_toys_and_first_memory_abilities():
    g=Table();tower=put(g,'TCTOY007','IN_PLAY');g.mana=0;ability(g,tower)
    assert tower.tapped and g.restricted_mana==1 and g.progress['effect_mana']==1
    spell=put(g,'TCSPL006');toy=put(g,'TCTOY010')
    assert not [a for a in g.legal_actions() if a.kind=='play' and a.card==spell.uid]
    cast(g,toy);assert g.restricted_mana==0


@pytest.mark.parametrize('discard_memory',[True,False])
def test_toy008_scout_recovery_or_deck_search(discard_memory):
    g=Table();fm=put(g,'TCTOY007','DISCARD' if discard_memory else 'DECK');g.first_memory=fm.uid
    g.targets['search']=fm;scout=put(g,'TCTOY008');cast(g,scout)
    assert fm.zone=='IN_PLAY'  # Accepted free play of the obtained First Memory.
    assert g.progress['reanimations_total']==0  # Obtained through hand/deck, not discard-to-play.


def test_toy009_keeper_play_from_discard_and_self_recovery():
    g=Table('OBJ04');keeper=put(g,'TCTOY009','IN_PLAY');g.first_memory=keeper.uid
    ability(g,keeper,keeper);assert keeper.zone=='HAND' and g.memory==2  # Printed + Loop remembrance.
    cast(g,keeper,'free_toy');other=put(g,'TCTOY007','DISCARD');g.memory=3;cast(g,other,'flashback')
    assert g.spirits==1 and other.exile_on_leave and g.memory==2


def test_toy010_beloved_protects_another_toy():
    g=Table();cow=put(g,'TCTOY001','IN_PLAY');g.first_memory=cow.uid;friend=put(g,'TCTOY010');g.targets['protect']=cow;cast(g,friend)
    assert friend.protected==cow.uid
    assert not g.move(cow,'DISCARD');assert cow.zone=='IN_PLAY' and friend.zone=='DISCARD'
    assert g.spirits==2 and g.memory==2


@pytest.mark.parametrize('roll',[1,2,3,4,5,6])
def test_toy011_doll_six_results(roll):
    g=Table();fm=put(g,'TCTOY007','DISCARD');g.first_memory=fm.uid
    target=put(g,'TCTOY008','IN_PLAY');g.targets['sacrifice']=target
    doll=put(g,'TCTOY011');g.rng.randint=lambda low,high:roll;deck=len(g.zones['DECK']);cast(g,doll)
    assert g.progress['rolls']==roll
    if roll==1:assert target.zone=='DISCARD'
    if roll==2:assert g.spirits==2
    if roll==3:assert len(g.zones['DECK'])==deck-1
    if roll==4:assert fm.zone=='IN_PLAY' and g.progress['fm_reanimated']==1
    if roll==5:assert g.memory==1
    if roll==6:assert g.extra_turns==1


def test_toy011_first_memory_accepts_second_die_only():
    g=Table();doll=put(g,'TCTOY011');g.first_memory=doll.uid;values=iter([6,2]);g.rng.randint=lambda low,high:next(values)
    cast(g,doll);assert g.progress['rolls']==2 and g.spirits==2 and g.extra_turns==0


@pytest.mark.parametrize('roll',[2,4,6])
def test_toy012_animator_three_branches(roll):
    g=Table();fm=put(g,'TCTOY007','EXILE');g.first_memory=fm.uid
    target=put(g,'TCTOY008','IN_PLAY');animator=put(g,'TCTOY012');g.rng.randint=lambda low,high:roll;g.rng.choice=lambda candidates:target
    cast(g,animator)
    if roll==2:
        assert animator.animated and target.animated
        g.apply(next(a for a in g.legal_actions() if a.kind=='animated' and a.card==target.uid));assert g.spirits==1
    if roll==4:assert fm.zone=='HAND'
    if roll==6:assert target.zone=='DISCARD' and g.memory==2


def test_toy013_shadow_skip_conversion_and_cancel():
    g=Table('OBJ04');puppet=put(g,'TCTOY013');cast(g,puppet);assert g.creep_skips==1
    g.apply(next(a for a in g.legal_actions() if a.kind=='shadow_tap'));g.gain_spirits(3)
    assert g.spirits==0 and g.memory==3 and g.progress['spirits']==0
    ability(g,puppet);assert puppet.zone=='DISCARD' and g.creep_skips==2
    g.round=4;g.creep();assert g.creep_skips==1


def test_ritual001_cuddles_paid_once_per_turn_reanimation():
    g=Table();ritual=put(g,'TCRIT001','IN_PLAY');fm=put(g,'TCTOY007','IN_PLAY');g.first_memory=fm.uid;g.targets['reanimate']=fm
    ability(g,ritual,fm);assert fm.zone=='IN_PLAY' and ritual.zone=='HAND' and g.memory==1
    cast(g,ritual);assert not [a for a in g.legal_actions() if a.kind=='ability' and a.card==ritual.uid]


def test_ritual002_survival_requires_discard_and_checks_remaining_deck():
    g=Table();ritual=put(g,'TCRIT002','IN_PLAY');payment=put(g,'TCTOY007');found=next(p for p in g.pieces_in('DECK') if p.card_id=='TCTOY005')
    for p in list(g.pieces_in('DECK'))[10:]:g._raw_move(p,'EXILE')
    if found.zone!='DECK':g._raw_move(found,'DECK');g._raw_move(g.pieces_in('DECK')[0],'EXILE')
    g.targets['search']=found;ability(g,ritual,payment)
    assert payment.zone=='DISCARD' and found.zone=='HAND' and len(g.zones['DECK'])==9 and g.memory==1


def test_ritual003_offering_age_first_memory_and_creep():
    g=Table('OBJ06');g.turn=g.round=4;ritual=put(g,'TCRIT003','IN_PLAY');toy=put(g,'TCTOY007','IN_PLAY');toy.entered=2;g.first_memory=toy.uid
    card=put(g,'TCSPL001');g.targets['discard']=card;before=g.mana;ability(g,ritual,toy)
    assert g.mana==before+6 and g.progress['effect_mana']==6 and g.memory==1 and g.creep_happened


def test_ritual004_memory_loop_requires_a_different_card_and_advances_creep():
    g=Table();fm=put(g,'TCTOY007','DISCARD');g.first_memory=fm.uid;ritual=put(g,'TCRIT004');cast(g,ritual)
    assert fm.zone=='HAND'
    payment=put(g,'TCTOY009','IN_PLAY');returned=put(g,'TCTOY008','DISCARD');g.targets.update(sacrifice=payment,return_=returned)
    g.targets['return']=returned
    g.end_turn();g.begin_turn();assert payment.zone=='IN_PLAY'
    g.end_turn();g.begin_turn();assert payment.zone=='DISCARD' and returned.zone=='HAND' and g.creep_offset==1


def test_ritual005_cradle_cost_first_memory_bonus_and_browse():
    g=Table();cradle=put(g,'TCRIT005','IN_PLAY');fm=put(g,'TCTOY007','IN_PLAY');g.first_memory=fm.uid;g.mana=1
    deck=list(g.zones['DECK']);ability(g,cradle,fm)
    assert g.mana==0 and fm.tapped and g.spirits==2 and g.zones['DECK']==deck
    assert any(e['kind']=='browse' and e['cards']==deck[:1] for e in g.events)


def test_ritual006_dreamcatcher_owns_its_exiles_and_activates_once():
    g=Table();ritual=put(g,'TCRIT006','IN_PLAY');target=next(p for p in g.pieces_in('DECK') if p.card_id=='TCTOY007');g._raw_move(target,'DECK_TOP')
    g.end_turn();assert target.zone=='EXILE' and target.face_down and target.exiled_by==ritual.uid
    g.begin_turn();g.targets['sacrifice']=target;ability(g,ritual)
    assert target.zone=='DISCARD' and not target.face_down
    assert not [a for a in g.legal_actions() if a.kind=='ability' and a.card==ritual.uid]


def test_ritual007_theater_payment_and_beginning_memory():
    g=Table();theater=put(g,'TCRIT007','IN_PLAY');fm=put(g,'TCTOY007','IN_PLAY');g.first_memory=fm.uid;g.mana=1
    g.move(fm,'DISCARD','sacrifice');assert fm.zone=='DECK' and g.zones['DECK'][0]==fm.uid and g.mana==0
    g._raw_move(fm,'IN_PLAY');g.end_turn();g.begin_turn();assert g.memory==1


def test_spell001_echoes_draws_three_then_browses_two():
    g=Table();fm=put(g,'TCTOY007','IN_PLAY');g.first_memory=fm.uid;spell=put(g,'TCSPL001');before=len(g.zones['DECK']);cast(g,spell)
    assert len(g.zones['DECK'])==before-3
    assert any(e['kind']=='browse' and len(e['cards'])==2 for e in g.events)


def test_spell002_stuffing_first_memory_additional_cost_and_delay():
    g=Table();fm=put(g,'TCTOY007','IN_PLAY');g.first_memory=fm.uid;spell=put(g,'TCSPL002');deck=len(g.zones['DECK']);before=g.mana
    a=cast(g,spell);assert ('sacrifice',fm.uid) in a.payment
    assert fm.zone=='DISCARD' and g.mana==before-3 and g.spirits==2 and len(g.zones['DECK'])==deck-3 and g.creep_offset==-1


@pytest.mark.parametrize('shadow',[False,True])
def test_spell003_fluffstorm_empowers_only_a_spirit_created_by_this_spell(shadow):
    g=Table();fm=put(g,'TCTOY007','IN_PLAY');g.first_memory=fm.uid;g.spirits=2
    if shadow:put(g,'TCTOY013','IN_PLAY').tapped=True
    cast(g,put(g,'TCSPL003'))
    assert g.empowered==(0 if shadow else 1)
    assert (g.spirits,g.memory)==((2,1) if shadow else (3,0))


@pytest.mark.parametrize('creep',[False,True])
def test_spell004_wisp_returns_memory_and_offers_free_play_after_creep(creep):
    g=Table();fm=put(g,'TCTOY007','DISCARD');g.first_memory=fm.uid;g.targets['return']=fm;g.creep_happened=creep
    cast(g,put(g,'TCSPL004'));assert fm.zone==('IN_PLAY' if creep else 'HAND') and g.memory==1
    assert g.progress['reanimations_total']==0


def test_spell005_last_echo_looks_at_six_and_moves_unselected_to_bottom():
    g=Table();spell=put(g,'TCSPL005');toy=next(p for p in g.pieces_in('DECK') if p.card_id=='TCTOY007');g._raw_move(toy,'DECK_TOP');g.targets['play']=toy
    viewed=list(g.zones['DECK'][:6]);tail=list(g.zones['DECK'][6:]);cast(g,spell)
    assert toy.zone=='IN_PLAY' and g.zones['DECK']==tail+[uid for uid in viewed if uid!=toy.uid]


def test_spell006_temporary_sacrifice_reward_and_expiry():
    g=Table();fm=put(g,'TCTOY007','IN_PLAY');g.first_memory=fm.uid;other=put(g,'TCTOY008','IN_PLAY');spell=put(g,'TCSPL006');deck=len(g.zones['DECK']);cast(g,spell)
    assert len(g.zones['DECK'])==deck-1
    g.move(other,'DISCARD','sacrifice');g.move(fm,'DISCARD','sacrifice');assert g.spirits==1 and g.memory==1
    g.end_turn();third=put(g,'TCTOY009','IN_PLAY');g.move(third,'DISCARD','sacrifice');assert g.spirits==1 and g.memory==1


def test_spell007_last_thread_recovers_memory_without_a_sacrifice_reward():
    g=Table();fm=put(g,'TCTOY007','DISCARD');g.first_memory=fm.uid
    other=put(g,'TCTOY008','IN_PLAY');spell=put(g,'TCSPL007');deck=len(g.zones['DECK']);cast(g,spell)
    assert fm.zone=='HAND' and len(g.zones['DECK'])==deck-1
    assert g.progress['reanimations_total']==0 and not g.temp_effects
    g.move(other,'DISCARD','sacrifice');assert g.spirits==g.memory==0


def test_spell008_arms_first_mode_age_and_first_memory_bonus():
    g=Table();g.turn=4;fm=put(g,'TCTOY007','IN_PLAY');fm.entered=2;g.first_memory=fm.uid;g.targets['sacrifice']=fm
    spell=put(g,'TCSPL008');deck=len(g.zones['DECK']);cast(g,spell)
    assert fm.zone=='DISCARD' and len(g.zones['DECK'])==deck-4


def test_spell009_laughter_converts_spends_draws_and_returns_memory():
    g=Table();g.memory=2;fm=put(g,'TCTOY007','DISCARD');g.first_memory=fm.uid;spell=put(g,'TCSPL009');deck=len(g.zones['DECK']);cast(g,spell)
    assert g.memory==0 and g.spirits==2 and g.progress['memory_spent']==2 and len(g.zones['DECK'])==deck-2 and fm.zone=='HAND'


def test_spell010_goodbye_returns_first_memory_and_shields_next_creep():
    g=Table('OBJ06');g.turn=g.round=5;fm=put(g,'TCTOY007','IN_PLAY');g.first_memory=fm.uid;g.targets['sacrifice']=fm
    cast(g,put(g,'TCSPL010'));assert fm.zone=='HAND' and g.spirits==3 and g.memory==2 and g.protect_spirits
    g.creep();assert g.spirits==3 and not g.protect_spirits


def test_spell011_moment_places_first_memory_on_top():
    g=Table();fm=put(g,'TCTOY007','DISCARD');g.first_memory=fm.uid;cast(g,put(g,'TCSPL011'))
    assert fm.zone=='DECK' and g.zones['DECK'][0]==fm.uid


def test_fluffstorm_does_not_remove_an_older_valid_empowerment_when_replaced():
    g=Table();fm=put(g,'TCTOY007','IN_PLAY');g.first_memory=fm.uid;g.spirits=2;g.empowered=1
    put(g,'TCTOY013','IN_PLAY').tapped=True;cast(g,put(g,'TCSPL003'))
    assert g.spirits==2 and g.empowered==1 and g.memory==1


def test_fluffstorm_storm_copies_do_not_empower_old_spirits_when_all_replaced():
    g=Table();fm=put(g,'TCTOY007','IN_PLAY');g.first_memory=fm.uid;g.spirits=2
    put(g,'TCTOY013','IN_PLAY').tapped=True
    for cid in ['TCRIT002','TCRIT007']:cast(g,put(g,cid))
    cast(g,put(g,'TCSPL003'))
    assert g.spirits==2 and g.empowered==0 and g.memory==3


def test_fluffstorm_creation_count_is_new_for_each_cast():
    g=Table();fm=put(g,'TCTOY007','IN_PLAY');g.first_memory=fm.uid;g.spirits=2
    fluff=put(g,'TCSPL003');cast(g,fluff);assert g.spirits==3 and g.empowered==1
    g.targets['return']=fluff;cast(g,put(g,'TCSPL004'))
    puppet=put(g,'TCTOY013');cast(g,puppet)
    g.apply(next(a for a in g.legal_actions() if a.kind=='shadow_tap'))
    cast(g,fluff)
    assert g.spirits==3 and g.empowered==1 and g.memory==3


def test_human_fluffstorm_shadow_does_not_offer_a_false_spirit_payment():
    from test_play import state as human_state
    g,_=human_state(lambda q:'yes');fm=put(g,'TCTOY007','IN_PLAY');g.first_memory=fm.uid;g.spirits=2
    put(g,'TCTOY013','IN_PLAY').tapped=True;cast(g,put(g,'TCSPL003'))
    assert g.empowered==0 and not [a for a in g.legal_actions() if a.kind=='spirit_memory']


@pytest.mark.parametrize('cid,cost',[
    ('TCTOY001',2),('TCTOY002',1),('TCTOY003',3),('TCTOY004',1),('TCTOY005',4),
    ('TCTOY006',3),('TCTOY007',2),('TCTOY008',3),('TCTOY009',2),('TCTOY010',1),
    ('TCTOY011',3),('TCTOY012',2),('TCTOY013',2),
    ('TCRIT001',2),('TCRIT002',2),('TCRIT003',2),('TCRIT004',3),('TCRIT005',3),('TCRIT006',3),('TCRIT007',2),
    ('TCSPL001',1),('TCSPL002',3),('TCSPL003',3),('TCSPL004',2),('TCSPL005',3),
    ('TCSPL006',1),('TCSPL007',1),('TCSPL008',2),('TCSPL009',3),('TCSPL010',3),('TCSPL011',2),
])
def test_each_design_can_be_paid_at_its_printed_base_cost(cid,cost):
    g=Table();g.mana=cost;g.rng.randint=lambda low,high:3
    if cid in {'TCSPL002','TCSPL008','TCSPL010'}:put(g,'TCTOY007','IN_PLAY')
    card=put(g,cid);cast(g,card)
    assert g.mana==0 and g.restricted_mana==0
