import json
import threading
import urllib.request
import urllib.error
import pytest
from tuck_in_terrors_sim.catalog import Catalog
from tuck_in_terrors_sim.experiments import ExperimentStore,summarize,paired_comparison
from tuck_in_terrors_sim.web import WorkbenchServer


def test_statistics_missing_data_and_diagnostics():
    base={'valid':True,'turns_taken':4,'actions':12,'dead_turns':0,'seed':1}
    results=[{**base,'win_status':'PRIMARY_WIN'}, {**base,'seed':2,'win_status':'LOSS_NIGHTFALL'},
             {**base,'seed':3,'valid':False,'win_status':'BUDGET_TURNS'}]
    summary=summarize(results)
    assert summary['win_rate']==.5 and summary['invalid_games']==1
    assert summary['avg_turns_wins']==4 and summary['win_interval_95'][0]<.5<summary['win_interval_95'][1]
    assert summarize([])['win_rate'] is None
    assert paired_comparison(results,results)['win_rate_change']==0


def test_persistence_pause_resume_and_replay(tmp_path):
    store=ExperimentStore(tmp_path/'db.sqlite');catalog=Catalog.load()
    ident=store.create(catalog,games=3,seed=40)
    def pause(done,total):
        if done==1:store.cancel(ident)
    store.run(ident,pause)
    assert store.get(ident)['status']=='paused' and store.get(ident)['finished_games']==1
    reopened=ExperimentStore(tmp_path/'db.sqlite');job=reopened.run(ident)
    assert job['status']=='completed' and job['finished_games']==3
    replay=reopened.replay(ident,1)
    assert replay['trace'] and replay['state_hash']==reopened.get(ident,True)['results'][1]['state_hash']
    baseline=store.create(catalog,games=3,seed=40,baseline=ident,changes=[{'kind':'card','id':'TCTOY003','field':'cost','value':1}])
    job=store.run(baseline)
    assert job['summary']['comparison']['paired_games']==3


def test_invalid_requests_and_schema(tmp_path):
    store=ExperimentStore(tmp_path/'db.sqlite');catalog=Catalog.load()
    for kw in [{'games':0},{'games':True},{'policy':'fake'},{'seed':-1},{'objective':'OBJ99'}]:
        with pytest.raises(ValueError):store.create(catalog,**kw)


def test_http_job_results_export_and_replay(tmp_path):
    store=ExperimentStore(tmp_path/'db.sqlite');server=WorkbenchServer(('127.0.0.1',0),store,Catalog.load())
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f'http://127.0.0.1:{server.server_port}'
    def get(path):
        with urllib.request.urlopen(base+path) as r:return json.load(r)
    try:
        assert len(get('/api/catalog')['cards'])==31
        request=urllib.request.Request(base+'/api/experiments',data=json.dumps({'games':1,'seed':3}).encode(),headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(request) as r:ident=json.load(r)['id']
        server.worker.shutdown(wait=True)
        job=get('/api/experiments/'+ident)
        assert job['status']=='completed' and job['summary']['valid_games']==1
        assert get('/api/experiments/'+ident+'/export')['manifest']['catalog']['cards']
        assert get('/api/experiments/'+ident+'/replay')['trace']
        forbidden=urllib.request.Request(base+'/api/experiments',data=b'{}',headers={'Content-Type':'application/json','Origin':'https://untrusted.example'})
        with pytest.raises(urllib.error.HTTPError) as exc:urllib.request.urlopen(forbidden)
        assert exc.value.code==403
    finally:
        server.shutdown();server.server_close();thread.join(timeout=2)


def test_resume_requested_while_worker_is_finishing():
    from concurrent.futures import ThreadPoolExecutor
    finished=threading.Event()
    class Store:
        status='queued'
        runs=0
        def get(self,ident):return {'status':self.status}
        def run(self,ident):
            self.runs+=1
            if self.runs==1:
                # Resume changes paused -> queued before the old worker's finally.
                self.status='queued'
                server.schedule(ident)
            else:
                self.status='completed';finished.set()
    server=WorkbenchServer.__new__(WorkbenchServer)
    server.store=Store();server.worker=ThreadPoolExecutor(max_workers=1)
    server.pending=set();server.pending_lock=threading.Lock()
    try:
        server.schedule('job')
        assert finished.wait(2), 'A resumed experiment was stranded in queued state'
        assert server.store.runs==2 and server.store.status=='completed'
    finally:server.worker.shutdown(wait=True)


def test_old_engine_baseline_is_rejected(tmp_path):
    store=ExperimentStore(tmp_path/'db.sqlite');catalog=Catalog.load()
    ident=store.create(catalog,games=1);store.run(ident)
    with store.connect() as db:
        manifest=store.get(ident)['manifest'];manifest['engine_hash']='older-engine'
        db.execute('UPDATE experiments SET manifest=? WHERE id=?',(json.dumps(manifest),ident))
    with pytest.raises(ValueError,match='different engine'):
        store.create(catalog,games=1,baseline=ident)
    with pytest.raises(ValueError,match='original rules'):
        store.replay(ident,0)
