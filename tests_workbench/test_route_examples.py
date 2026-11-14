"""All sixteen routes have ordinary-opening examples; controls remain separate.

These prove legal action/goal behavior from those positions, not deal frequency
or enjoyable difficulty. Fourteen controlled positions and two historical Loop
cases remain explicit supplementary evidence, not additional ordinary games.
"""
import pytest
from fixture_catalogs import legacy_loop_catalog
from tuck_in_terrors_sim.catalog import Catalog
from tuck_in_terrors_sim.engine import Game
from tuck_in_terrors_sim.play import PlayStore
from test_card_examples import Table,put,cast,ability,start
from test_play import loop_recipe,complete
from test_loop_opening import scripted_night
from test_infinity_ending import scripted_infinity
from ordinary_openings import scripted_opening
from route_recipes import goal_opening
from storm_opening_recipe import storm_opening

WITNESSES={}

def won(g,key,outcome):
    assert g.outcome==outcome
    if not key.startswith('legacy-') and not key.endswith('-controlled'):
        key += '-controlled'
    g.assert_invariants();WITNESSES[key]={'kind':'controlled-position','initial_position':g.example_initial,'result':g.result()}


ORDINARY_CASES = [
    ('OBJ01',135000,'ordinary','PRIMARY_WIN'),
    ('OBJ01',135004,'goal','ALTERNATIVE_WIN'),
    ('OBJ02',135008,'storm','PRIMARY_WIN'),
    ('OBJ02',135000,'ordinary','ALTERNATIVE_WIN'),
    ('OBJ03',135000,'ordinary','PRIMARY_WIN'),
    ('OBJ03',135006,'ordinary','ALTERNATIVE_WIN'),
    ('OBJ05',135000,'goal','PRIMARY_WIN'),
    ('OBJ05',135000,'ordinary','ALTERNATIVE_WIN'),
    ('OBJ06',135002,'ordinary','PRIMARY_WIN'),
    ('OBJ06',135000,'ordinary','ALTERNATIVE_WIN'),
    ('OBJ08',135001,'ordinary','PRIMARY_WIN'),
    ('OBJ08',135000,'ordinary','ALTERNATIVE_WIN'),
]


@pytest.mark.parametrize('objective,seed,recipe,outcome', ORDINARY_CASES)
def test_remaining_routes_from_ordinary_openings(tmp_path,monkeypatch,objective,seed,recipe,outcome):
    def no_ai_fallback(*args,**kwargs):
        raise AssertionError('A guided-play choice fell through to the simulated player')
    for name in ('choose','yes','decide'):
        monkeypatch.setattr(Game,name,no_ai_fallback)
    if recipe=='storm':g,result,export,requests=storm_opening(seed)
    else:g,result,export,requests=(goal_opening if recipe=='goal' else scripted_opening)(objective,seed)
    assert result['valid'] and result['win_status']==outcome
    g.assert_invariants();q=g.progress
    primary=outcome=='PRIMARY_WIN'
    if objective=='OBJ01':
        if primary:assert len(q['toys'])>=3 and q['spirits']>=3
        else:assert q['effect_mana']>=5 and len(q['toys'])<3
    elif objective=='OBJ02':
        if primary:assert q['storm_event'] and g.storm>=6
        else:assert q['spirits']>=10 and not q['storm_event']
    elif objective=='OBJ03':
        if primary:assert g.spirits>=7
        else:
            # Literal printed generators plus the remembered Dirge, with an
            # end-step gate. Do not recompute this through win_condition().
            assert g.round>=4 and g.phase=='END' and g.fm_in('IN_PLAY')
            assert {'TCTOY002','TCRIT005','TCTOY011'} <= {p.card_id for p in g.pieces_in('IN_PLAY')}
    elif objective=='OBJ05':
        if primary:assert q['fm_reanimated']==3 and len(q['reanimated'])<4
        else:assert len(q['reanimated'])>=4 and q['fm_reanimated']<3
    elif objective=='OBJ06':
        if primary:assert len(q['turn_spells'])>=5
        else:assert len(q['spells'])>=8 and len(q['turn_spells'])<5
    else:
        assert g.first_memory is not None
        if primary:assert q['rolls']>=10 and g.memory+q['memory_spent']>=5
        else:assert q['exile_plays']>=5 and (q['rolls']<10 or g.memory+q['memory_spent']<5)
    store=PlayStore(tmp_path/'ordinary.sqlite3');end=store.restore(export)
    assert end['state_hash']==result['state_hash']
    assert store.restore(store.export(end['id']))['state_hash']==result['state_hash']
    request=next(r for r in requests if r['phase']!='SETUP' and len(r['options'])>1)
    paused=store.restore({**export,'answers':export['answers'][:request['index']]})
    assert PlayStore(store.path).get(paused['id'])['request']==request
    resumed=paused
    for answer in export['answers'][request['index']:]:
        resumed=store.answer(resumed['id'],answer['request'],answer['answer'])
    assert resumed['state_hash']==result['state_hash']
    side='primary' if primary else 'alternative'
    WITNESSES[objective+'-'+side]={'kind':'normal-setup-scripted-human-session',
        'recipe':recipe,'seed':seed,'night_round':g.round,'accepted_decisions':len(export['answers']),
        'session':store.export(end['id']),'cold_resume_index':request['index']}


def test_OBJ01_primary_three_designs_and_created_spirits():
    g=Table();cow=put(g,'TCTOY001');g.first_memory=cow.uid
    ritual=put(g,'TCRIT001','IN_PLAY')
    for p in [cow,put(g,'TCTOY002'),put(g,'TCTOY007')]:cast(g,p)
    assert len(g.progress['toys'])==3 and g.spirits==1 and not g.outcome
    g.targets['reanimate']=cow;ability(g,ritual,cow)
    assert g.progress['spirits']==4;won(g,'OBJ01-primary','PRIMARY_WIN')


def test_OBJ01_alternative_effect_mana_excludes_base_mana():
    g=Table();g.mana=0;fm=put(g,'TCTOY001','IN_PLAY');g.first_memory=fm.uid
    ritual=put(g,'TCRIT003','IN_PLAY');ability(g,ritual,fm)
    assert g.progress['effect_mana']==6 and len(g.progress['toys'])==0
    won(g,'OBJ01-alternative','ALTERNATIVE_WIN')


def test_OBJ02_primary_five_preceding_casts_then_fluffstorm():
    g=Table('OBJ02');fm=put(g,'TCTOY007','IN_PLAY');g.first_memory=fm.uid
    cards=[put(g,cid) for cid in ['TCSPL006','TCSPL004','TCSPL001','TCSPL009','TCRIT005','TCSPL003']]
    for p in cards[:-1]:cast(g,p)
    assert g.storm==5 and not g.outcome
    cast(g,cards[-1]);assert g.progress['spirits']==6
    won(g,'OBJ02-primary','PRIMARY_WIN')


def test_OBJ02_alternative_ten_created_spirits_without_a_storm():
    g=Table('OBJ02');fm=put(g,'TCTOY012');g.first_memory=fm.uid;cradle=put(g,'TCRIT005','IN_PLAY')
    toys=[p for p in g.pieces_in('DECK','TOY') if p.card_id!='TCTOY013'][:10]
    for p in toys:g._raw_move(p,'IN_PLAY')
    for i,p in enumerate(toys):
        ability(g,cradle,p)
        if i<9:assert g.outcome is None
    assert g.progress['spirits']==10 and not g.progress['storm_event']
    won(g,'OBJ02-alternative','ALTERNATIVE_WIN')


def test_OBJ03_primary_seven_controlled_spirits():
    g=Table('OBJ03');cradle=put(g,'TCRIT005','IN_PLAY')
    toys=[put(g,cid,'IN_PLAY') for cid in ['TCTOY002','TCTOY003','TCTOY004','TCTOY005','TCTOY006','TCTOY007']]
    g.first_memory=toys[0].uid
    for p in toys:ability(g,cradle,p)
    assert g.spirits==7;won(g,'OBJ03-primary','PRIMARY_WIN')


def test_OBJ03_alternative_four_slots_wait_until_round_four_end():
    g=Table('OBJ03');fm=put(g,'TCTOY002','IN_PLAY');g.first_memory=fm.uid
    put(g,'TCTOY009','IN_PLAY');put(g,'TCRIT005','IN_PLAY');g.turn=g.round=4
    start(g)
    g.check_win();assert g.outcome is None and g.spirits==0
    g.end_turn();won(g,'OBJ03-alternative','ALTERNATIVE_WIN')


def test_OBJ04_primary_from_normal_setup_through_human_actions(tmp_path):
    _,result,export=scripted_night(98003)
    store=PlayStore(tmp_path/'play.sqlite3');end=store.restore(export)
    assert end['outcome']=='PRIMARY_WIN' and end['round']==5
    assert max(end['progress']['game_loops'].values())==3
    WITNESSES['OBJ04-primary']={'kind':'normal-setup-scripted-human-session','session':store.export(end['id'])}


def test_OBJ04_alternative_three_designs_from_normal_setup(tmp_path):
    _,result,export=scripted_night(98005)
    store=PlayStore(tmp_path/'play.sqlite3');end=store.restore(export)
    assert end['outcome']=='ALTERNATIVE_WIN' and end['round']==5
    assert len(end['progress']['returned'])==3
    WITNESSES['OBJ04-alternative']={'kind':'normal-setup-scripted-human-session','session':store.export(end['id'])}


def test_legacy_1_10_OBJ04_primary_from_guaranteed_setup(tmp_path):
    store=PlayStore(tmp_path/'play.sqlite3',legacy_loop_catalog());end=complete(store,store.create('OBJ04',0),loop_recipe)
    assert end['outcome']=='PRIMARY_WIN' and end['round']==3
    WITNESSES['legacy-1.10-OBJ04-primary']={'kind':'legacy-1.10-normal-setup-scripted-human-session','session':store.export(end['id'])}


def test_legacy_1_10_OBJ04_alternative_six_designs_through_hand():
    g=Table('OBJ04',legacy_loop_catalog());g.memory=1
    toys=[put(g,cid,'DISCARD') for cid in ['TCTOY001','TCTOY002','TCTOY005','TCTOY007','TCTOY008','TCTOY009']]
    g.first_memory=toys[0].uid;ritual=put(g,'TCRIT004')
    a=put(g,'TCSPL004');b=put(g,'TCSPL004')
    payments=[put(g,'TCTOY010','IN_PLAY'),put(g,'TCTOY013','IN_PLAY')]
    cast(g,ritual)
    g.targets['return']=toys[1];cast(g,a)
    g.targets['return']=a;cast(g,b)
    g.targets['return']=toys[2];cast(g,a)
    g.targets['return']=a;cast(g,b,'flashback')
    g.targets['return']=toys[3];cast(g,a)
    assert len(g.progress['returned'])==4 and not g.outcome
    for round_,payment,target in [(3,payments[0],toys[4]),(5,payments[1],toys[5])]:
        g.targets['sacrifice']=payment;g.targets['return']=target
        while g.round<round_:
            g.end_turn();g.begin_turn()
        if round_==3:assert len(g.progress['returned'])==5 and not g.outcome
    assert len(g.progress['returned'])==6 and not g.progress['game_loops']
    won(g,'legacy-1.10-OBJ04-alternative','ALTERNATIVE_WIN')
    WITNESSES['legacy-1.10-OBJ04-alternative']['kind']='legacy-1.10-controlled-position'


def test_OBJ05_primary_reanimates_the_physical_first_memory_three_times():
    g=Table('OBJ05');fm=put(g,'TCTOY007','DISCARD');g.first_memory=fm.uid
    ritual=put(g,'TCRIT001','IN_PLAY');body=put(g,'TCTOY008','IN_PLAY');g.targets['reanimate']=fm
    ability(g,ritual,body)
    for _ in range(2):
        g.end_turn();g.begin_turn();cast(g,ritual);ability(g,ritual,fm)
    assert g.progress['fm_reanimated']==3 and len(g.progress['reanimated'])==1
    won(g,'OBJ05-primary','PRIMARY_WIN')


def test_OBJ05_alternative_four_different_reanimated_designs():
    g=Table('OBJ05');fm=put(g,'TCTOY010');g.first_memory=fm.uid
    targets=[put(g,cid,'DISCARD') for cid in ['TCTOY007','TCTOY008','TCTOY009','TCTOY013']]
    ritual=put(g,'TCRIT001','IN_PLAY');body=put(g,'TCTOY002','IN_PLAY')
    for i,target in enumerate(targets):
        if i:g.end_turn();g.begin_turn();cast(g,ritual)
        g.targets['reanimate']=target;ability(g,ritual,body);body=target
    assert len(g.progress['reanimated'])==4 and g.progress['fm_reanimated']==0
    won(g,'OBJ05-alternative','ALTERNATIVE_WIN')


def test_OBJ06_primary_five_distinct_non_toys_in_one_turn():
    g=Table('OBJ06')
    cards=[put(g,cid) for cid in ['TCSPL006','TCSPL004','TCSPL001','TCSPL009','TCRIT005']]
    for p in cards:cast(g,p)
    assert len(g.progress['turn_spells'])==5;won(g,'OBJ06-primary','PRIMARY_WIN')


def test_OBJ06_alternative_eight_distinct_casts_split_across_turns():
    g=Table('OBJ06');fm=put(g,'TCTOY007','IN_PLAY');g.first_memory=fm.uid;body=put(g,'TCTOY009','IN_PLAY')
    batch1=[put(g,cid) for cid in ['TCSPL006','TCSPL001','TCSPL004','TCSPL007']]
    batch2=[put(g,cid) for cid in ['TCRIT002','TCRIT005','TCSPL008','TCRIT007']]
    needed={p.uid for p in batch2};g.targets['discard']=lambda candidates:next(p for p in candidates if p.uid not in needed)
    for p in batch1:cast(g,p)
    assert len(g.progress['spells'])==4 and not g.outcome
    g.end_turn();g.begin_turn();g.targets['sacrifice']=body
    for p in batch2:cast(g,p)
    assert len(g.progress['spells'])==8 and len(g.progress['turn_spells'])==4
    won(g,'OBJ06-alternative','ALTERNATIVE_WIN')


def test_OBJ07_primary_from_normal_opening_and_last_stitch(tmp_path):
    _,result,export,_=scripted_infinity(133000,primary=True)
    store=PlayStore(tmp_path/'play.sqlite3');end=store.restore(export)
    assert end['outcome']=='PRIMARY_WIN' and end['round']==12 and end['deck_count']==0
    assert len([p for p in end['zones']['IN_PLAY'] if p['type']=='TOY'])>=3
    assert len([p for p in end['zones']['IN_PLAY'] if p['type']=='RITUAL'])>=2
    assert end['endgame']['last_stitch_used']
    WITNESSES['OBJ07-primary']={'kind':'normal-setup-scripted-human-session','session':store.export(end['id'])}


def test_OBJ07_alternative_from_normal_opening_and_last_stitch(tmp_path):
    _,result,export,_=scripted_infinity(133003)
    store=PlayStore(tmp_path/'play.sqlite3');end=store.restore(export)
    assert end['outcome']=='ALTERNATIVE_WIN' and end['round']==15
    assert end['progress']['sacrifices']>=8 and end['endgame']['last_stitch_used']
    WITNESSES['OBJ07-alternative']={'kind':'normal-setup-scripted-human-session','session':store.export(end['id'])}


def test_OBJ07_primary_controlled_last_three_draws_with_required_board():
    g=Table('OBJ07');toys=[put(g,cid,'IN_PLAY') for cid in ['TCTOY002','TCTOY007','TCTOY009']];g.first_memory=toys[0].uid
    for cid in ['TCRIT004','TCRIT007']:put(g,cid,'IN_PLAY')
    spell=put(g,'TCSPL001')
    for p in list(g.pieces_in('DECK'))[3:]:g._raw_move(p,'EXILE')
    assert len(g.zones['DECK'])==3;cast(g,spell)
    assert len(g.zones['DECK'])==0;won(g,'OBJ07-primary-controlled','PRIMARY_WIN')


def test_OBJ07_alternative_first_memory_sacrifices_count_twice():
    g=Table('OBJ07');fm=put(g,'TCTOY007','IN_PLAY');g.first_memory=fm.uid
    ritual=put(g,'TCRIT001','IN_PLAY');g.targets['reanimate']=fm
    for i in range(4):
        if i:g.end_turn();g.begin_turn();cast(g,ritual)
        ability(g,ritual,fm)
        if i<3:assert g.outcome is None
    assert g.progress['sacrifices']==8 and g.zones['DECK']
    won(g,'OBJ07-alternative-controlled','ALTERNATIVE_WIN')


def test_OBJ08_primary_identity_rolls_and_total_memory():
    g=Table('OBJ08');g.memory=2;dream=put(g,'TCRIT006','IN_PLAY')
    fm=next(p for p in g.pieces_in('DECK') if p.card_id=='TCTOY007');g._raw_move(fm,'DECK_TOP')
    g.rng.randint=lambda low,high:5;g.optional['free_play']=False
    doll=put(g,'TCTOY011');cast(g,doll,'free_toy');assert g.memory==3 and not g.outcome
    g.end_turn();assert g.first_memory==fm.uid
    g.begin_turn();assert g.progress['rolls']==10 and g.memory==4 and not g.outcome
    g.end_turn();g.begin_turn();assert g.memory==5
    won(g,'OBJ08-primary','PRIMARY_WIN')


def test_OBJ08_alternative_five_exile_plays_using_earned_extra_turns():
    g=Table('OBJ08');g.turn=g.round=6;g.mana=6;g.memory=2;dream=put(g,'TCRIT006','IN_PLAY')
    exiles=[put(g,cid,'EXILE') for cid in ['TCTOY007','TCTOY008','TCTOY009','TCTOY010','TCTOY013']]
    for p in exiles:p.exiled_by=dream.uid;p.face_down=True
    g.first_memory=exiles[0].uid  # Declared late-game remembered identity/exile position.
    g.rng.randint=lambda low,high:6;g.rng.choice=lambda candidates:candidates[0]
    g.optional['recover_first_memory']=False
    cast(g,put(g,'TCTOY011'),'free_toy');assert g.extra_turns==1
    for i,target in enumerate(exiles):
        g.optional['free_play']=True;g.targets['sacrifice']=target;ability(g,dream)
        if i<4:
            assert g.outcome is None
            g.optional['free_play']=False;g.end_turn();assert g.extra_turns>0
            g.extra_turns-=1;g.begin_turn(extra=True)
    assert g.progress['exile_plays']==5 and g.round==6 and g.progress['rolls']>=10 and g.memory<5
    won(g,'OBJ08-alternative','ALTERNATIVE_WIN')
