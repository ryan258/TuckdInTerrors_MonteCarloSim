"""Dual-route targeting and visible-recovery gates for the second design round."""
import copy

from tuck_in_terrors_sim.catalog import Catalog
from tuck_in_terrors_sim.engine import Game


def board():
    g=Game(Catalog.load(),'OBJ05','tactical_ai',seed=12)
    for p in list(g.pieces.values()):g._raw_move(p,'DECK')
    g.turn=g.round=3;g.phase='MAIN';g.mana=6
    g.memory=1;g.spirits=0;g.outcome=None
    return g


def put(g,cid,zone):
    p=next(p for p in g.pieces.values() if p.card_id==cid and p.zone=='DECK')
    g._raw_move(p,zone);return p


def test_reanimation_takes_visible_alternative_win_over_first_memory_increment():
    g=board();fm=put(g,'TCTOY001','DISCARD');g.first_memory=fm.uid
    fresh=put(g,'TCTOY007','DISCARD');g.progress['reanimated']={'TCTOY001','TCTOY002','TCTOY009'}
    g.progress['fm_reanimated']=1
    caller=put(g,'TCTOY003','HAND')
    a=next(a for a in g.legal_actions() if a.kind=='free_toy' and a.card==caller.uid)
    g.apply(a)
    assert fresh.zone=='IN_PLAY' and g.outcome=='ALTERNATIVE_WIN'
    assert fm.zone=='DISCARD'


def test_reanimation_finishes_first_memory_primary_when_it_is_one_return_away():
    g=board();fm=put(g,'TCTOY001','DISCARD');g.first_memory=fm.uid
    put(g,'TCTOY007','DISCARD');g.progress['fm_reanimated']=2
    caller=put(g,'TCTOY003','HAND')
    g.apply(next(a for a in g.legal_actions() if a.kind=='free_toy' and a.card==caller.uid))
    assert g.outcome=='PRIMARY_WIN' and g.progress['fm_reanimated']==3


def test_protection_is_used_without_visible_recovery_and_declined_with_recovery():
    g=board();fm=put(g,'TCTOY001','IN_PLAY');g.first_memory=fm.uid
    assert g.threadbare_prevention({'destination':'DISCARD'})
    caller=put(g,'TCTOY003','HAND')
    assert not g.threadbare_prevention({'destination':'DISCARD'})
    g._raw_move(caller,'DECK');g.free_toy_used=True;g.mana=0
    caller=put(g,'TCTOY003','HAND')
    assert g.threadbare_prevention({'destination':'DISCARD'})  # Unaffordable recovery is not a route.
    assert g.threadbare_prevention({'destination':'EXILE'})


def test_flashback_marked_toy_is_not_a_sacrifice_reanimation_target():
    g=board();fm=put(g,'TCTOY001','IN_PLAY');g.first_memory=fm.uid;fm.exile_on_leave=True
    g.progress['fm_reanimated']=2
    other=put(g,'TCTOY002','IN_PLAY');ritual=put(g,'TCRIT001','IN_PLAY')
    options=[a for a in g.legal_actions() if a.kind=='ability' and a.card==ritual.uid]
    burn=next(a for a in options if ('sacrifice',fm.uid) in a.payment)
    recover=next(a for a in options if ('sacrifice',other.uid) in a.payment)
    assert g.tactical_score(burn,options)<g.tactical_score(recover,options)


def test_threadbare_choices_ignore_hidden_order_and_environment_rng():
    a=board();fm=put(a,'TCTOY001','DISCARD');a.first_memory=fm.uid
    put(a,'TCTOY003','HAND');put(a,'TCTOY007','DISCARD')
    b=copy.deepcopy(a);b.zones['DECK'].reverse();b.rng.seed(910239)
    assert a.decide(a.legal_actions())==b.decide(b.legal_actions())
    assert a.choose(a.pieces_in('DISCARD'),'reanimate').uid==b.choose(b.pieces_in('DISCARD'),'reanimate').uid


def test_choir_memory_farming_seed_stops_before_action_budget():
    for policy in ('scoring_ai','tactical_ai'):
        result=Game(Catalog.load(),'OBJ03',policy,seed=5019).run()
        assert result['valid'],(policy,result['win_status'],result['error'])


def test_choir_memory_loop_is_legal_but_stops_being_preferred_when_saturated():
    g=Game(Catalog.load(),'OBJ03','tactical_ai',seed=5019)
    g.begin_turn()
    for _ in range(60):
        if g.outcome:break
        actions=g.legal_actions();a=g.decide(actions)
        if a.kind=='pass':break
        g.apply(a)
    assert g.action_count<60
    assert g.memory<=10


def test_choir_timed_alternative_waits_until_the_declared_round_end():
    source=Catalog.load();objectives=copy.deepcopy(source.objectives)
    o=next(o for o in objectives if o['objective_id'].startswith('OBJ03'))
    o['alternative_win_condition']['params'].update(cards_needed=4,not_before_round=4,end_step_only=True)
    g=Game(Catalog(source.cards,objectives),'OBJ03','scoring_ai',seed=0)
    g.begin_turn()
    p=next(p for p in g.pieces_in('HAND') if p.card_id=='TCTOY012')
    g.apply(next(a for a in g.legal_actions() if a.kind=='free_toy' and a.card==p.uid))
    assert not g.outcome
    condition=g.objective['alternative_win_condition']
    g.round=3;g.phase='END';assert not g.win_condition(condition)
    g.round=4;g.phase='MAIN';assert not g.win_condition(condition)
    g.phase='END';assert g.win_condition(condition)


def test_choir_primary_still_precedes_the_timed_alternative():
    source=Catalog.load();objectives=copy.deepcopy(source.objectives)
    o=next(o for o in objectives if o['objective_id'].startswith('OBJ03'))
    o['alternative_win_condition']['params'].update(cards_needed=4,not_before_round=4,end_step_only=True)
    g=Game(Catalog(source.cards,objectives),'OBJ03','scoring_ai',seed=0)
    g.begin_turn();p=next(p for p in g.pieces_in('HAND') if p.card_id=='TCTOY012')
    g.apply(next(a for a in g.legal_actions() if a.kind=='free_toy' and a.card==p.uid))
    g.round=4;g.phase='END';g.spirits=7  # Boundary/priority fixture, not a natural win witness.
    assert g.win_condition(g.objective['alternative_win_condition'])
    g.check_win();assert g.outcome=='PRIMARY_WIN'
