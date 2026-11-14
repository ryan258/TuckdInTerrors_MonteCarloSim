import copy
from types import SimpleNamespace
import pytest
from tuck_in_terrors_sim.catalog import Catalog
from tuck_in_terrors_sim.engine import Game
from tuck_in_terrors_sim.experiments import ExperimentStore,paired_comparison
from tuck_in_terrors_sim.inspection import inspect_replay,first_divergence,inspect_experiment
from tuck_in_terrors_sim.play import PlayStore,PlayError
from tuck_in_terrors_sim.playtest import PlaytestStore
from test_play import first,submit,http
from storm_opening_recipe import storm_opening,StormOpeningDecisions


def test_branch_restores_same_request_and_keeps_the_original_ending(tmp_path):
    g,r,export,requests=storm_opening(135008)
    play=PlayStore(tmp_path/'db');original=play.restore(export);testing=PlaytestStore(play)
    preserved=play.export(original['id']);index=9;answer=export['answers'][index]
    branch=testing.branch(original['id'],index,answer['request'])
    assert branch['request']['token']==answer['request'] and branch['decisions']==index
    assert branch['branch']['parent']==original['id']
    early=next(o for o in branch['request']['options'] if o.get('action',{}).get('card')==7 and o['action']['kind']=='play')
    changed=play.answer(branch['id'],answer['request'],early['id'])
    d=StormOpeningDecisions(play.export(branch['id'])['answers'])
    from tuck_in_terrors_sim.play import HumanGame
    alt=HumanGame(Catalog.load(),'OBJ02',135008,d).run()
    assert alt['win_status']=='ALTERNATIVE_WIN'
    completed=testing.restore({**export,'answers':d.answers})
    assert completed['state_hash']==alt['state_hash']
    assert play.export(original['id'])==preserved
    with pytest.raises(PlayError):testing.branch(original['id'],index,'stale')
    imported=testing.restore(testing.export(branch['id']))
    assert imported['branch'] is None and imported['branch_origin']['parent']==original['id']


def test_observation_is_anchored_and_survives_undo_export_and_restore(tmp_path):
    play=PlayStore(tmp_path/'db');testing=PlaytestStore(play);v=play.create('OBJ01',0)
    v=submit(play,v,first(v));token=v['request']['token']
    noted=testing.observe(v['id'],token,'confusing','Which resource matters here?')
    assert noted['observations'][0]['anchor']==token
    undone=play.undo(v['id'],token)
    exported=testing.export(v['id']);assert exported['playtest']['observations'][0]['decision_index']==1
    restored=testing.restore(exported)
    assert restored['request']==undone['request'] and restored['observations'][0]['anchor']==token
    assert restored['observations'][0]['text']=='Which resource matters here?'
    bad=copy.deepcopy(exported);bad['playtest']['observations'][0]['anchor']='wrong'
    count=len(play.list())
    with pytest.raises(PlayError,match='does not match'):testing.restore(bad)
    assert len(play.list())==count
    with pytest.raises(PlayError,match='changed'):testing.observe(v['id'],'old','other','')


def test_new_http_branch_notes_and_export_follow_local_origin_rules(tmp_path):
    cat=Catalog.load();play=PlayStore(tmp_path/'db');v=play.create('OBJ01',0);v=submit(play,v,first(v))
    server=SimpleNamespace(server_port=8765,play_store=play,store=ExperimentStore(play.path),catalog=cat)
    status,rows=http(server,'/api/play/'+v['id']+'/decisions');assert status==200 and rows[0]['index']==0
    status,branch=http(server,'/api/play/'+v['id']+'/branch',{'index':0,'token':rows[0]['token']})
    assert status==201 and branch['branch']['parent']==v['id']
    status,noted=http(server,'/api/play/'+branch['id']+'/observe',{'token':branch['request']['token'],'tag':'interesting','text':'A fixture observation, not human feedback.'})
    assert status==200 and noted['observations']
    status,export=http(server,'/api/play/'+branch['id']+'/export');assert status==200 and export['playtest']['observations']
    status,restored=http(server,'/api/play/restore',export);assert status==201 and restored['observations']
    assert http(server,'/api/play/'+v['id']+'/branch',{'index':0,'token':rows[0]['token']},origin='https://example.com')[0]==403


def test_route_transitions_do_not_hide_lost_routes_or_diagnostics():
    def r(seed,status,valid=True):return {'seed':seed,'win_status':status,'valid':valid,'state_hash':str(seed)}
    left=[r(1,'PRIMARY_WIN'),r(2,'ALTERNATIVE_WIN'),r(3,'PRIMARY_WIN')]
    right=[r(1,'ALTERNATIVE_WIN'),r(2,'PRIMARY_WIN'),r(3,'BUDGET_ACTIONS',False)]
    comparison=paired_comparison(left,right)
    assert comparison['win_rate_change']==0 and comparison['lost_primary_seeds']==[1,3]
    assert comparison['lost_alternative_seeds']==[2] and comparison['excluded_seeds']==[3]
    assert comparison['route_transitions']['PRIMARY_WIN → ALTERNATIVE_WIN']==1


def test_inspection_names_repetition_without_claiming_unavoidable_loss():
    r={'win_status':'BUDGET_ACTIONS','decisions':[{'kind':'ability','card':4,'effect':0}]*9,'dead_turns':0}
    clues=inspect_replay(r)
    assert clues['tags']==['computation-stop','repeated-action-pattern']
    assert clues['repeated_actions'][0]['count']==9 and clues['human_experience']=='Unmeasured'
    assert first_divergence({'trace':[{'kind':'choice','chosen':1}]},{'trace':[{'kind':'choice','chosen':2}]})['event_index']==0


def test_failure_groups_are_bounded_and_replay_failures_remain_visible():
    class Store:
        calls=[]
        def get(self,ident,include):
            return {'results':[{'seed':i,'win_status':'LOSS_NIGHTFALL','valid':True} for i in range(13)]}
        def replay(self,ident,index):
            self.calls.append(index)
            if index==2:raise ValueError('Needs original runtime')
            return {'win_status':'LOSS_NIGHTFALL','decisions':[],'dead_turns':1}
    store=Store();first=inspect_experiment(store,'fixture')
    assert store.calls==list(range(10)) and first['next_offset']==10
    assert first['groups']['replay-unavailable']==[2]
    second=inspect_experiment(store,'fixture',10)
    assert second['inspected_games']==3 and second['next_offset'] is None


def test_http_inspection_and_baseline_divergence_use_strict_actual_replays(tmp_path):
    cat=Catalog.load();store=ExperimentStore(tmp_path/'db')
    before=store.create(cat,games=1,seed=0);store.run(before)
    after=store.create(cat,games=1,seed=0,baseline=before,
        changes=[{'kind':'objective','id':cat.objective_id('OBJ01'),'field':'nightfall_turn','value':1}])
    store.run(after)
    server=SimpleNamespace(server_port=8765,store=store,catalog=cat,play_store=PlayStore(store.path))
    status,replay=http(server,'/api/experiments/'+after+'/replay')
    assert status==200 and replay['inspection']['tags']
    assert replay['baseline_divergence']['event_index']>=0
    status,triage=http(server,'/api/experiments/'+after+'/triage')
    assert status==200 and triage['eligible_games']==triage['inspected_games']==1
    assert triage['groups']['printed-game-loss']==[0]
