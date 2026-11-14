import copy
import json
from pathlib import Path
import shutil
import pytest
from tuck_in_terrors_sim.studies import ROOT, StudyStore, exclusive, template
from tuck_in_terrors_sim.experiments import ExperimentStore
from tuck_in_terrors_sim.catalog import Catalog


@pytest.fixture
def setup(tmp_path):
    root=tmp_path/'runtime';root.mkdir()
    for name in ('src','data'):
        shutil.copytree(ROOT/name,root/name,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    for name in ('main.py','pyproject.toml'):shutil.copy2(ROOT/name,root/name)
    (root/'tests_workbench').mkdir()
    (root/'tests_workbench/test_literal.py').write_text(
        "from tuck_in_terrors_sim.catalog import Catalog\n"
        "def test_literal_cost():\n    assert Catalog.load().card_by_id['TCTOY001']['cost']==2\n")
    plan=template('OBJ01')
    for arm in plan['arms'].values():arm.update(runtime=str(root),policy='scoring_ai')
    plan.update(discovery={'seed':136000,'games':2},confirmation={'seed':137000,'games':2},
                checks=[{'node':'tests_workbench/test_literal.py::test_literal_cost','expectation':'Printed Cow base cost is two.'}])
    plan['acceptance']['min_recovered']=0
    return StudyStore(tmp_path/'registry.sqlite3'),root,plan


def test_frozen_two_arm_study_runs_checks_discovery_confirmation_and_resumes(setup):
    store,root,plan=setup;ident=store.create(plan)
    with pytest.raises(ValueError,match='Discovery'):store.run(ident,'confirmation')
    first=store.run('latest')
    assert first['passed'] and first['cells'][0]['comparison']['paired_games']==2
    assert set(first['cells'][0]['strategy_screens']['candidate'])=={'wait','prepare','protect'}
    assert store.run(ident)==first
    confirmation=store.run('latest','confirmation');assert confirmation['passed']
    cell=store.get(ident)
    assert cell['checks']['passed']
    assert cell['plan']['plan_hash']==confirmation['plan_hash']
    for arm in ('control','candidate'):
        db=ExperimentStore(Path(cell['folder'])/(arm+'.sqlite3'))
        assert len(db.list())==2 and all(j['finished_games']==2 for j in db.list())
    with store.connect() as db:
        assert {r['state'] for r in db.execute('SELECT state FROM seed_ledger WHERE source=?',(ident,))}=={'consumed'}


def test_interrupted_cell_reuses_the_original_experiment(setup):
    store,root,plan=setup;ident=store.create(plan);study=store.get(ident)
    db=ExperimentStore(Path(study['folder'])/'control.sqlite3')
    job=db.create(Catalog.load(),games=2,seed=136000,name=ident+'-discovery-OBJ01-control')
    db.run(job,lambda done,total:db.cancel(job))
    assert db.get(job)['finished_games']==1
    db.set_status(job,'running') # Declared stopped-worker fixture, no live lock.
    assert store.run(ident)['passed']
    assert len(db.list())==1 and db.get(job)['finished_games']==2


def test_live_worker_lock_prevents_duplicate_execution(setup):
    store,root,plan=setup;ident=store.create(plan);folder=Path(store.get(ident)['folder'])
    with exclusive(folder/'.worker.lock'):
        with pytest.raises(ValueError,match='live worker'):store.run(ident)


@pytest.mark.parametrize('kind',['runtime','plan'])
def test_mutated_frozen_source_or_plan_is_rejected(setup,kind):
    store,root,plan=setup;ident=store.create(plan);study=store.get(ident)
    file=Path(study['plan']['arms']['candidate']['snapshot'])/'src/tuck_in_terrors_sim/engine.py' if kind=='runtime' else Path(study['folder'])/'plan.json'
    file.write_text(file.read_text()+'\n# altered\n')
    with pytest.raises((ValueError,json.JSONDecodeError)):store.verify(ident)


def test_reserved_and_consumed_seeds_cannot_be_called_fresh(setup):
    store,root,plan=setup
    store.consume('old','OBJ01',137000,1)
    with pytest.raises(ValueError,match='Confirmation seeds'):store.create(plan)
    plan['confirmation']['seed']=138000
    store.consume('development','OBJ01',136000,1)
    ident=store.create(plan)
    assert store.get(ident)['plan']['discovery_prior_use']['OBJ01']
    other=copy.deepcopy(plan);other['discovery']['seed']=138000;other['confirmation']['seed']=139000
    with pytest.raises(ValueError,match='reserved confirmation'):store.create(other)


def test_late_consumption_blocks_confirmation_even_after_discovery(setup):
    store,root,plan=setup;ident=store.create(plan);assert store.run(ident)['passed']
    store.consume('outside-inspection','OBJ01',137001,1)
    with pytest.raises(ValueError,match='consumed or reserved elsewhere'):store.run(ident,'confirmation')


def test_player_repair_cannot_hide_route_regression_by_changing_contract(setup):
    store,root,plan=setup;plan['acceptance']['preserve_alternative']=False
    with pytest.raises(ValueError,match='both sampled victory'):store.create(plan)
    plan['kind']='game_redesign';assert store.create(plan)


def test_whole_suite_check_is_rejected(setup):
    store,root,plan=setup;plan['checks'][0]['node']='tests_workbench'
    with pytest.raises(ValueError,match='focused test nodes'):store.create(plan)


def test_failed_literal_check_stops_experiment_execution(setup):
    store,root,plan=setup
    (root/'tests_workbench/test_literal.py').write_text('def test_literal_cost():\n    assert False, "Independent expected setup mismatch"\n')
    ident=store.create(plan)
    with pytest.raises(ValueError,match='rule checks failed'):store.run(ident)
    study=store.get(ident);assert not study['checks']['passed'] and not study['reports']
    assert not (Path(study['folder'])/'candidate.sqlite3').exists()


def test_numerical_candidate_is_materialized_for_the_same_rule_checks(setup):
    store,root,plan=setup
    plan['arms']['candidate']['changes']=[{'kind':'card','id':'TCTOY001','field':'cost','value':1}]
    ident=store.create(plan);study=store.get(ident);store.check_frozen(study)
    candidate=Path(study['plan']['arms']['candidate']['snapshot'])
    assert Catalog.load(candidate/'data').card_by_id['TCTOY001']['cost']==1
    assert Catalog.load(root/'data').card_by_id['TCTOY001']['cost']==2
    # A base-cost expectation must fail on the actual altered candidate.
    assert not store.verify(ident)['passed']


def test_history_import_records_actual_experiments_and_exported_attempts(setup,tmp_path):
    store,root,plan=setup;folder=tmp_path/'history';folder.mkdir()
    old=ExperimentStore(folder/'old.sqlite3');old.create(Catalog.load(),games=2,seed=400)
    (folder/'attempts.json').write_text(json.dumps([{'objective_id':'OBJ05_THREADBARE_MOON','seed':500}]))
    assert store.import_history(folder)==2
    assert store.overlaps('OBJ01',400,402) and store.overlaps('OBJ05',500,501)
    store.import_history(folder)
    with store.connect() as db:assert db.execute('SELECT COUNT(*) FROM seed_ledger').fetchone()[0]==2


@pytest.mark.parametrize('statuses,expected',[
    (['ALTERNATIVE_WIN','ALTERNATIVE_WIN','PRIMARY_WIN'],'Lost PRIMARY_WIN'),
    (['PRIMARY_WIN','PRIMARY_WIN','PRIMARY_WIN'],'Lost ALTERNATIVE_WIN'),
    (['BUDGET_ACTIONS','ALTERNATIVE_WIN','PRIMARY_WIN'],'Candidate diagnostics'),
])
def test_more_wins_cannot_offset_a_failed_preservation_gate(setup,monkeypatch,statuses,expected):
    from types import SimpleNamespace
    store,root,plan=setup;plan['discovery']['games']=3
    ident=store.create(plan)
    monkeypatch.setattr(store,'_verify',lambda *args:{'passed':True})
    def worker(command,**kwargs):
        p=json.loads(command[-1]);control=['PRIMARY_WIN','ALTERNATIVE_WIN','LOSS_NIGHTFALL']
        outcomes=control if p['name'].endswith('-control') else statuses
        rows=[{'seed':p['seed']+i,'valid':not s.startswith('BUDGET_'),'win_status':s,
               'state_hash':str(i),'turns_taken':4,'actions':8,'dead_turns':0} for i,s in enumerate(outcomes)]
        Path(p['output']).write_text(json.dumps({'id':p['name'],'status':'completed','results':rows}))
        return SimpleNamespace(returncode=0)
    monkeypatch.setattr('tuck_in_terrors_sim.studies.subprocess.run',worker)
    report=store.run(ident)
    assert not report['passed'] and any(expected in v for v in report['failures'])


def test_cli_supports_short_commands_without_retyping_study_ids(setup,tmp_path,capsys):
    from tuck_in_terrors_sim.cli import main_cli
    store,root,plan=setup;file=tmp_path/'plan.json';file.write_text(json.dumps(plan))
    assert main_cli(['study','create',str(file),'--registry',str(store.path)])==0
    created=json.loads(capsys.readouterr().out)
    assert created['next_command']=='./study run'
    assert main_cli(['study','show','--registry',str(store.path)])==0
    assert json.loads(capsys.readouterr().out)['id']==created['id']
    assert main_cli(['study','list','--registry',str(store.path)])==0
    assert len(json.loads(capsys.readouterr().out))==1
