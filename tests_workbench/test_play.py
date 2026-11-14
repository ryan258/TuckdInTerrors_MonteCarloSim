"""Guided play: actual choices, complete nights, recovery and HTTP boundaries."""
import copy
from io import BytesIO
import json
import random
from types import SimpleNamespace
import pytest
from fixture_catalogs import legacy_loop_catalog
from tuck_in_terrors_sim.catalog import Catalog
from tuck_in_terrors_sim.engine import Game, Action
from tuck_in_terrors_sim.experiments import ExperimentStore
from tuck_in_terrors_sim.play import PlayStore, PlayError, HumanGame, Decisions, NeedDecision, advance
from tuck_in_terrors_sim.web import Handler


def submit(store, view, answer):
    return store.answer(view['id'], view['request']['token'], str(answer))


def first(view):
    r=view['request']
    if r['limits']:return str(r['limits']['min'])
    if r['kind']=='yes_no':return 'no'
    if r['kind']=='action':return next(o['id'] for o in r['options'] if o['action']['kind']=='pass')
    if any(o['id']=='keep' for o in r['options']):return 'keep'
    return r['options'][0]['id']


def loop_recipe(view):
    r=view['request'];opts=r['options']
    if r['kind']=='action':
        cards={p['uid']:p.get('card_id') for rows in view['zones'].values() for p in rows}
        for kind,cid in [('free_toy','TCTOY005'),('play','TCRIT001'),('ability','TCRIT001')]:
            for o in opts:
                a=o['action']
                if a['kind']!=kind or cards.get(a['card'])!=cid:continue
                if kind=='ability' and not any(k=='sacrifice' and cards.get(uid)=='TCTOY005' for k,uid in a['payment']):continue
                return o['id']
        return first(view)
    if r['kind']=='card':
        cid='TCTOY001' if view['phase']=='SETUP' else 'TCTOY005'
        return next((o['id'] for o in opts if o.get('card',{}).get('card_id')==cid),opts[0]['id'])
    return first(view)


def choir_recipe(view):
    r=view['request']
    if r['kind']=='action':
        cards={p['uid']:p for rows in view['zones'].values() for p in rows}
        board={p.get('card_id') for p in view['zones']['IN_PLAY']}
        for o in r['options']:
            a=o['action']
            if a['kind']=='free_toy' and cards[a['card']]['card_id'] not in board:return o['id']
    return first(view)


def complete(store,view,driver=first,cap=500):
    for _ in range(cap):
        if view['request'] is None:return view
        view=submit(store,view,driver(view))
    raise AssertionError('Scripted night did not reach an ending within the declared cap')


def test_complete_primary_through_real_choices_and_cold_resume(tmp_path):
    path=tmp_path/'game.sqlite3';store=PlayStore(path,legacy_loop_catalog());view=store.create('OBJ04',0)
    view=submit(store,view,loop_recipe(view))
    expected=copy.deepcopy(view)
    store=PlayStore(path,legacy_loop_catalog())
    assert store.get(view['id'])==expected
    end=complete(store,view,loop_recipe)
    assert end['outcome']=='PRIMARY_WIN' and end['turn']==3 and end['valid']
    assert max(end['progress']['game_loops'].values())==3
    assert end['goals'][0]['met']
    saved=store.export(end['id']);restored=store.restore(json.loads(json.dumps(saved)))
    assert restored['id']!=end['id'] and restored['state_hash']==end['state_hash']
    assert len(store.list())==2


def test_complete_alternative_keeps_end_of_turn_timing(tmp_path):
    store=PlayStore(tmp_path/'db');end=complete(store,store.create('OBJ03',0),choir_recipe)
    assert end['outcome']=='ALTERNATIVE_WIN' and end['round']==4 and end['phase']=='END'
    assert end['goals'][1]['met'] and not end['goals'][0]['met']
    saved=store.feedback(end['id'],'I wanted another game. A scripted fixture, not human feedback.')
    assert saved['feedback'].startswith('I wanted')
    assert store.export(end['id'])['feedback']==saved['feedback']


@pytest.mark.parametrize('oid',['OBJ01','OBJ02','OBJ03','OBJ04','OBJ05','OBJ06','OBJ07','OBJ08'])
def test_all_eight_can_start_and_finish_without_ai_decisions(tmp_path,oid,monkeypatch):
    def no_ai(*args,**kwargs):raise AssertionError('A human choice fell through to an AI decision')
    for name in ['choose','yes','decide']:monkeypatch.setattr(Game,name,no_ai)
    store=PlayStore(tmp_path/'db');end=complete(store,store.create(oid,0))
    assert end['request'] is None and end['outcome']!='ENGINE_ERROR'
    if oid=='OBJ07':
        assert end['outcome']=='LOSS_UNRAVELLED' and end['valid']
        assert 'unravelled' in end['ending'] and end['endgame']['deadline_round'] is not None
    else:assert end['valid']


def test_stale_or_illegal_answer_cannot_mutate_save(tmp_path):
    store=PlayStore(tmp_path/'db');v=store.create('OBJ04',0);before=store.export(v['id'])
    for token,answer in [('stale','1'),(v['request']['token'],'99999'),(v['request']['token'],None)]:
        with pytest.raises(PlayError):store.answer(v['id'],token,answer)
        assert store.export(v['id'])==before
    v2=submit(store,v,loop_recipe(v))
    with pytest.raises(PlayError):submit(store,v,loop_recipe(v))
    assert store.get(v['id'])==v2


def test_undo_returns_to_exact_pending_choice_and_retains_replaced_line(tmp_path):
    store=PlayStore(tmp_path/'db');v=store.create('OBJ04',0);v2=submit(store,v,loop_recipe(v))
    undo=store.undo(v['id'],v2['request']['token'])
    assert undo['request']==v['request'] and undo['zones']==v['zones']
    assert store.export(v['id'])['revisions'][0]['removed']['answer']==loop_recipe(v)
    with pytest.raises(PlayError):store.undo(v['id'],undo['request']['token'])


def test_old_build_is_preserved_and_still_exportable(tmp_path):
    store=PlayStore(tmp_path/'db');v=store.create('OBJ04',0);saved=store._load(v['id'])
    saved['manifest']['engine_hash']='old-engine'
    with store.connect() as db:db.execute('UPDATE play_sessions SET manifest=? WHERE id=?',(json.dumps(saved['manifest']),v['id']))
    with pytest.raises(PlayError,match='original game version'):store.get(v['id'])
    export=store.export(v['id']);assert export['manifest']['engine_hash']=='old-engine'
    assert 'unavailable' in export['view']
    with pytest.raises(PlayError):store.restore(export)
    assert len(store.list())==1


def test_restore_rejects_changed_choices_and_preserves_original(tmp_path):
    store=PlayStore(tmp_path/'db');v=store.create('OBJ04',0);v=submit(store,v,loop_recipe(v));saved=store.export(v['id'])
    bad=copy.deepcopy(saved);bad['answers'][0]['answer']='invalid'
    with pytest.raises(PlayError):store.restore(bad)
    bad=copy.deepcopy(saved);bad['manifest']['catalog']['cards'][0]['cost']+=1
    with pytest.raises(PlayError,match='catalog checksum'):store.restore(bad)
    assert len(store.list())==1 and store.get(v['id'])==v


class Recorder:
    def __init__(self,pick):self.pick=pick;self.requests=[]
    def ask(self,game,kind,prompt,options=None,limits=None,revealed=None):
        request={'kind':kind,'prompt':prompt,'options':options or [],'limits':limits,'revealed':revealed or []}
        self.requests.append(request);return self.pick(request)


def state(pick):
    recorder=Recorder(pick);g=HumanGame(Catalog.load(),'OBJ01',0,recorder)
    for p in list(g.pieces.values()):g._raw_move(p,'DECK')
    g.turn=g.round=4;g.phase='MAIN';g.mana=10;g.memory=5;g.spirits=0;g.outcome=None
    return g,recorder


def put(g,cid,zone):
    p=next(p for p in g.pieces.values() if p.card_id==cid and p.zone=='DECK');g._raw_move(p,zone);return p


def test_browse_reveals_only_authorized_cards_and_lets_player_reorder():
    g,r=state(lambda q:q['options'][1]['id']);before=list(g.zones['DECK'])
    g.execute_effect('BROWSE_DECK',{'count':2},None,{})
    assert g.zones['DECK']==[before[1],before[0]]+before[2:]
    assert {c['uid'] for c in r.requests[0]['revealed']}==set(before[:2])
    view=g.public_view();assert 'DECK' not in view['zones'] and view['deck_count']==len(before)


def test_face_down_exile_hides_identity_and_rules():
    g,_=state(lambda q:'no');p=put(g,'TCTOY003','EXILE');p.face_down=True
    card=g.public_view()['zones']['EXILE'][0]
    assert card['hidden'] and 'card_id' not in card and 'rules' not in card
    assert g.visible_card(p,True)['card_id']=='TCTOY003'


def test_card_search_does_not_get_an_unoffered_target():
    g,r=state(lambda q:q['options'][-1]['id']);a=put(g,'TCTOY001','DISCARD');b=put(g,'TCTOY002','DISCARD')
    assert g.choose([a,b],'reanimate') is b
    assert {o['id'] for o in r.requests[0]['options']}=={str(a.uid),str(b.uid)}


@pytest.mark.parametrize('answer',['FM_TO_TOP','EXILE_FOR_NC_MOD'])
def test_real_modal_spell_lets_player_choose_the_branch(answer):
    g,r=state(lambda q:answer if q['kind']=='mode' else q['options'][0]['id'])
    fm=put(g,'TCTOY001','DISCARD');g.first_memory=fm.uid
    other=put(g,'TCTOY002','HAND');spell=put(g,'TCSPL011','HAND')
    g.apply(next(a for a in g.legal_actions() if a.kind=='play' and a.card==spell.uid))
    assert r.requests[0]['kind']=='mode'
    if answer=='FM_TO_TOP':assert g.zones['DECK'][0]==fm.uid
    else:assert other.zone=='EXILE' and other.face_down and g.creep_replacement


@pytest.mark.parametrize('answer',['discard','spirit'])
def test_creep_payment_is_a_real_choice(answer):
    g,r=state(lambda q:answer);card=put(g,'TCTOY001','HAND');g.spirits=2
    g.execute_effect('PLAYER_CHOICE',{'choice_type':'DISCARD_CARD_OR_SACRIFICE_SPIRIT','prompt_text':'Choose a loss.'},None,{})
    assert r.requests[0]['kind']=='creep'
    assert (card.zone,g.spirits)==(('DISCARD',2) if answer=='discard' else ('HAND',1))


@pytest.mark.parametrize('amount',[0,2,5])
def test_amount_choice_changes_only_the_chosen_memory(amount):
    g,r=state(lambda q:amount);card=put(g,'TCSPL009','HAND');g.first_memory=None;before=len(g.zones['HAND'])
    g.apply(next(a for a in g.legal_actions() if a.kind=='play' and a.card==card.uid))
    assert g.memory==5-amount and g.spirits==amount and len(g.zones['HAND'])==before-1+amount
    assert r.requests[0]['limits']=={'min':0,'max':5}


@pytest.mark.parametrize('answer',['yes','no'])
def test_echo_bear_return_is_optional_in_human_play(answer):
    g,r=state(lambda q:answer);fm=put(g,'TCTOY001','DISCARD');g.first_memory=fm.uid;bear=put(g,'TCTOY006','HAND')
    g.apply(next(a for a in g.legal_actions() if a.kind=='free_toy' and a.card==bear.uid))
    assert fm.zone==('HAND' if answer=='yes' else 'DISCARD')


@pytest.mark.parametrize('answer',['yes','no'])
def test_die_modifier_shows_actual_roll_before_choice(answer):
    g,r=state(lambda q:answer);card=put(g,'TCTOY012','IN_PLAY');g.first_memory=card.uid
    g.rng.seed(1);expected=random.Random(1).randint(1,6)
    effect=g.definition(card)['effect_logic_list'][0]['actions'][0]
    g.execute_effect(effect['action_type'],effect['params'],card,{})
    assert f'({expected})' in r.requests[0]['prompt']
    dice=next(e for e in g.events if e['kind']=='dice')
    assert dice['accepted']==expected+(answer=='yes')


def test_free_play_action_does_not_claim_a_mana_payment():
    g,_=state(lambda q:'no');card=put(g,'TCTOY003','HAND')
    assert g.action_label(Action('play',card.uid,free=True)).startswith('Play free')


class MemorySocket:
    def __init__(self,data):self.incoming=BytesIO(data);self.outgoing=bytearray()
    def makefile(self,*args,**kwargs):return self.incoming
    def sendall(self,data):self.outgoing.extend(data)


def http(server,path,body=None,origin=None):
    headers=['Host: 127.0.0.1:8765']
    if origin:headers.append('Origin: '+origin)
    method='GET' if body is None else 'POST';raw=b'' if body is None else json.dumps(body).encode()
    if body is not None:headers+=['Content-Type: application/json','Content-Length: '+str(len(raw))]
    sock=MemorySocket((method+' '+path+' HTTP/1.1\r\n'+'\r\n'.join(headers)+'\r\n\r\n').encode()+raw)
    Handler(sock,('127.0.0.1',1234),server)
    head,data=bytes(sock.outgoing).split(b'\r\n\r\n',1);status=int(head.split(b' ')[1])
    return status,json.loads(data) if b'application/json' in head else data


def test_actual_http_routes_complete_save_restore_and_reject_cross_origin(tmp_path):
    cat=legacy_loop_catalog();store=ExperimentStore(tmp_path/'db');server=SimpleNamespace(server_port=8765,store=store,catalog=cat,play_store=PlayStore(store.path,cat))
    assert http(server,'/play')[0]==200
    assert http(server,'/play.js')[0]==200
    assert http(server,'/play.css')[0]==200
    assert http(server,'/api/play',{'objective':'OBJ04','seed':0},'https://unrelated.example')[0]==403
    assert server.play_store.list()==[]
    status,v=http(server,'/api/play',{'objective':'OBJ04','seed':0});assert status==201
    for _ in range(60):
        if not v['request']:break
        status,v=http(server,f"/api/play/{v['id']}/answer",{'token':v['request']['token'],'answer':loop_recipe(v)})
        assert status==200
    assert v['outcome']=='PRIMARY_WIN'
    status,export=http(server,f"/api/play/{v['id']}/export");assert status==200
    status,restored=http(server,'/api/play/restore',export);assert status==201 and restored['state_hash']==v['state_hash']
    assert http(server,'/api/play/'+v['id']+'/answer',{'token':'old','answer':'0'})[0]==400
    assert len(http(server,'/api/play')[1])==2


@pytest.mark.parametrize('choice',['play','decline_offer','decline_selection'])
def test_look_reveals_all_six_and_orders_all_unplayed_cards(choice):
    def pick(q):
        if q['kind']=='look':return 'none' if choice=='decline_selection' else str(cow.uid)
        if q['kind']=='yes_no':return 'yes' if choice=='play' else 'no'
        return 'keep'
    g,r=state(pick);g.first_memory=None
    spell=put(g,'TCSPL005','HAND');cow=next(p for p in g.pieces_in('DECK') if p.card_id=='TCTOY001')
    g.zones['DECK'].remove(cow.uid);g.zones['DECK'].insert(0,cow.uid)
    before=list(g.zones['DECK'])
    g.apply(next(a for a in g.legal_actions() if a.kind=='play' and a.card==spell.uid))
    assert {c['uid'] for c in r.requests[0]['revealed']}==set(before[:6])
    assert cow.zone==('IN_PLAY' if choice=='play' else 'DECK')
    assert g.zones['DECK']==before[6:]+(before[1:6] if choice=='play' else before[:6])
    g.assert_invariants()


@pytest.mark.parametrize('answer',['yes','no'])
def test_laughter_can_leave_first_memory_in_discard_after_zero_conversion(answer):
    g,r=state(lambda q:0 if q['kind']=='amount' else answer)
    fm=put(g,'TCTOY001','DISCARD');g.first_memory=fm.uid;card=put(g,'TCSPL009','HAND')
    g.apply(next(a for a in g.legal_actions() if a.kind=='play' and a.card==card.uid))
    assert g.memory==5 and fm.zone==('HAND' if answer=='yes' else 'DISCARD')


def test_existing_experiment_routes_still_work_through_same_http_handler(tmp_path):
    import threading
    cat=Catalog.load();store=ExperimentStore(tmp_path/'db')
    server=SimpleNamespace(server_port=8765,store=store,catalog=cat,play_store=PlayStore(store.path,cat),pending=set(),pending_lock=threading.Lock(),schedule=store.run)
    status,data=http(server,'/api/experiments',{'objective':'OBJ01','policy':'scoring_ai','games':2,'seed':0})
    assert status==201
    status,export=http(server,'/api/experiments/'+data['id']+'/export');assert status==200
    assert len(export['results'])==2 and export['manifest']['policy']=='scoring_ai'
    status,replay=http(server,'/api/experiments/'+data['id']+'/replay?index=0')
    assert status==200 and replay['state_hash']==export['results'][0]['state_hash']


@pytest.mark.parametrize('command,path',[('play','/play'),('serve','/')])
def test_cli_routes_to_the_requested_local_page(tmp_path,monkeypatch,command,path):
    from tuck_in_terrors_sim.cli import main_cli
    from tuck_in_terrors_sim import web
    calls=[]
    monkeypatch.setattr(web,'serve',lambda database,port,start_path:calls.append((database,port,start_path)))
    db=str(tmp_path/'save.sqlite3')
    assert main_cli([command,'--database',db,'--port','8899'])==0
    assert calls==[(db,8899,path)]
