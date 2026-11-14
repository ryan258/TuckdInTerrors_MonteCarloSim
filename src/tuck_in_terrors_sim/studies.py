"""Frozen local study plans, consumed seeds and bounded two-arm execution.

Each arm runs in its own source snapshot. This service does not decide whether
the supplied rule expectations are independent or whether a game is enjoyable.
"""
from contextlib import contextmanager
import copy
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import time
import uuid
from .catalog import fingerprint
from .experiments import paired_comparison, summarize

ROOT=Path(__file__).resolve().parents[2]
NODE=re.compile(r'^tests_workbench/test_[A-Za-z0-9_]+\.py::test_[A-Za-z0-9_]+$')


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


@contextmanager
def exclusive(path):
    with Path(path).open('a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise ValueError('This study still has a live worker; return to it before starting another run.')
        yield lock


def template(objective='OBJ05'):
    names={
        'OBJ01':'test_OBJ01_primary_three_designs_and_created_spirits',
        'OBJ02':'test_OBJ02_primary_five_preceding_casts_then_fluffstorm',
        'OBJ03':'test_OBJ03_primary_seven_controlled_spirits',
        'OBJ04':'test_OBJ04_primary_from_normal_setup_through_human_actions',
        'OBJ05':'test_OBJ05_primary_reanimates_the_physical_first_memory_three_times',
        'OBJ06':'test_OBJ06_primary_five_distinct_non_toys_in_one_turn',
        'OBJ07':'test_OBJ07_primary_from_normal_opening_and_last_stitch',
        'OBJ08':'test_OBJ08_primary_identity_rolls_and_total_memory'}
    if objective not in names:raise ValueError('Choose OBJ01 through OBJ08.')
    return {'name':objective+' player investigation','question':'Does the candidate improve decisions while retaining both sampled victory routes?',
            'kind':'player_repair','objectives':[objective],
            'arms':{'control':{'runtime':str(ROOT),'policy':'scoring_ai','changes':[]},
                    'candidate':{'runtime':str(ROOT),'policy':'tactical_ai','changes':[]}},
            'discovery':{'seed':136000,'games':20},'confirmation':{'seed':137000,'games':100},
            'checks':[{'node':'tests_workbench/test_route_examples.py::'+names[objective],
                       'expectation':'The printed primary route resolves through legal payments and literal goal counters.'}],
            'acceptance':{'preserve_primary':True,'preserve_alternative':True,
                          'preserve_primary_hashes':False,'require_both_routes':False,'min_recovered':1},
            'screens':['wait','prepare','protect'],'reject_sampled_universal_screens':False,
            'success_criteria':'A recovered printed loss with no sampled primary or alternative regression. Human enjoyment remains unmeasured.'}


class StudyStore:
    def __init__(self,path='results/playtests.sqlite3'):
        self.path=Path(path).resolve();self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.connect() as db:
            db.executescript('''CREATE TABLE IF NOT EXISTS studies (
                id TEXT PRIMARY KEY,created REAL NOT NULL,plan TEXT NOT NULL,folder TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS seed_ledger (
                source TEXT NOT NULL,objective TEXT NOT NULL,start INTEGER NOT NULL,stop INTEGER NOT NULL,
                phase TEXT NOT NULL,state TEXT NOT NULL,note TEXT NOT NULL,
                PRIMARY KEY(source,objective,start,stop));
                CREATE TABLE IF NOT EXISTS study_records (
                study TEXT NOT NULL,kind TEXT NOT NULL,payload TEXT NOT NULL,PRIMARY KEY(study,kind));''')

    def connect(self):
        db=sqlite3.connect(self.path,timeout=20);db.row_factory=sqlite3.Row;return db

    def overlaps(self,objective,start,stop,exclude=''):
        with self.connect() as db:
            return [dict(r) for r in db.execute('SELECT * FROM seed_ledger WHERE objective=? AND start<? AND stop>? AND source!=?',
                                               (objective,stop,start,exclude))] # stop is exclusive

    def consume(self,source,objective,start,games,note='Observed or used for tuning'):
        if type(start) is not int or type(games) is not int or start<0 or games<1 or start+games>2**53 or not isinstance(objective,str) or not re.fullmatch(r'OBJ0[1-8]',objective[:5]):raise ValueError('Invalid objective or seed range.')
        with self.connect() as db:
            db.execute('INSERT OR REPLACE INTO seed_ledger VALUES (?,?,?,?,?,?,?)',
                       (source,objective[:5],start,start+games,'development','consumed',note))

    def import_history(self,folder):
        """Read canonical saved experiments; do not execute or rewrite them."""
        imported=0
        own_folders=[Path(r['folder']) for r in self.list()]
        for file in Path(folder).resolve().rglob('*.sqlite3'):
            if file==self.path or any(root in file.parents for root in own_folders) or any(p in ('control-runtime','candidate-runtime','runtimes') for p in file.parts):continue
            with sqlite3.connect(file.as_uri()+'?mode=ro',uri=True) as db:
                if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='experiments'").fetchone():continue
                for ident,raw in db.execute('SELECT id,manifest FROM experiments'):
                    m=json.loads(raw)
                    self.consume(str(file)+':'+ident,m['objective'],m['seed'],m['games'],'Imported saved experiment; range conservatively consumed')
                    imported+=1
        for file in Path(folder).resolve().rglob('*attempts.json'):
            rows=json.loads(file.read_text())
            if not isinstance(rows,list):continue
            for row in rows:
                if isinstance(row,dict) and isinstance(row.get('objective_id'),str) and type(row.get('seed')) is int:
                    self.consume(str(file),row['objective_id'],row['seed'],1,'Imported exported development attempt');imported+=1
        return imported

    def create(self,raw,output=None):
        plan=copy.deepcopy(raw)
        if not isinstance(plan,dict) or plan.get('kind') not in ('player_repair','game_redesign'):raise ValueError('Declare player_repair or game_redesign.')
        for key in ('name','question','success_criteria'):
            if not isinstance(plan.get(key),str) or not plan[key].strip():raise ValueError('Declare '+key+'.')
        objectives=plan.get('objectives')
        if not isinstance(objectives,list) or not objectives or len(set(objectives))!=len(objectives) or any(not re.fullmatch(r'OBJ0[1-8]',o) for o in objectives):raise ValueError('List distinct OBJ01 through OBJ08 objectives.')
        for phase in ('discovery','confirmation'):
            block=plan.get(phase,{})
            if type(block.get('seed')) is not int or type(block.get('games')) is not int or not 1<=block['games']<=10000 or not 0<=block['seed']<2**53 or block['seed']+block['games']>2**53:
                raise ValueError('Declare a bounded seed block for '+phase+'.')
        d,c=plan['discovery'],plan['confirmation']
        if d['seed']<c['seed']+c['games'] and c['seed']<d['seed']+d['games']:raise ValueError('Discovery and confirmation blocks must not overlap.')
        for o in objectives:
            if self.overlaps(o,c['seed'],c['seed']+c['games']):raise ValueError('Confirmation seeds are already reserved or consumed for '+o+'. Choose an unused block.')
            if any(r['phase']=='confirmation' and r['state']=='reserved' for r in self.overlaps(o,d['seed'],d['seed']+d['games'])):
                raise ValueError('Discovery would consume another study\'s reserved confirmation seeds.')
        checks=plan.get('checks')
        if not isinstance(checks,list) or not 1<=len(checks)<=12 or any(not isinstance(v,dict) or not NODE.fullmatch(v.get('node','')) or not v.get('expectation') for v in checks):
            raise ValueError('Declare 1–12 exact focused test nodes and their written expectations; whole suites are not accepted.')
        acceptance=plan.get('acceptance',{})
        flags=('preserve_primary','preserve_alternative','preserve_primary_hashes','require_both_routes')
        if any(type(acceptance.get(k)) is not bool for k in flags) or type(acceptance.get('min_recovered')) is not int or acceptance['min_recovered']<0:raise ValueError('Declare all acceptance flags and a nonnegative min_recovered.')
        if plan['kind']=='player_repair' and not (acceptance['preserve_primary'] and acceptance['preserve_alternative']):raise ValueError('Player repairs must preserve both sampled victory routes. Declare a game redesign for intentional tradeoffs.')
        if set(plan.get('arms',{}))!={'control','candidate'}:raise ValueError('Declare control and candidate arms.')
        plan.setdefault('screens',[]);plan.setdefault('reject_sampled_universal_screens',False)
        if not isinstance(plan['screens'],list) or len(set(plan['screens']))!=len(plan['screens']) or any(v not in ('wait','prepare','protect') for v in plan['screens']) or type(plan['reject_sampled_universal_screens']) is not bool:
            raise ValueError('Choose distinct wait, prepare or protect screens and an explicit screen gate.')
        if plan['reject_sampled_universal_screens'] and (not plan['screens'] or plan['discovery']['games']<20):raise ValueError('A sampled universal-screen gate requires screens and at least 20 discovery seeds.')
        ident=uuid.uuid4().hex
        folder=Path(output).resolve() if output else self.path.parent/'studies'/ident
        if folder.exists():raise ValueError('Choose a new study folder; existing evidence will not be replaced.')
        # Resolve and validate before creating any frozen files.
        for arm,config in plan['arms'].items():
            root=Path(config.get('runtime',str(ROOT))).resolve()
            if not (root/'main.py').is_file() or not (root/'src/tuck_in_terrors_sim/engine.py').is_file():raise ValueError('Arm needs a checkout/runtime with main.py, src and data.')
            if not isinstance(config.get('policy'),str) or not isinstance(config.get('changes',[]),list):raise ValueError('Declare an arm policy and numerical changes.')
            if any(not (root/v['node'].split('::')[0]).is_file() for v in checks):raise ValueError('The arm runtime is missing a required rule-check file.')
            config['runtime']=str(root)
        folder.mkdir(parents=True)
        try:
            for arm,config in plan['arms'].items():
                root=Path(config['runtime']);dest=folder/'runtimes'/arm
                for name in ('src','data','tests_workbench'):
                    shutil.copytree(root/name,dest/name,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
                for name in ('main.py','pyproject.toml'):
                    shutil.copy2(root/name,dest/name)
                # Materialize numerical variants in the private snapshot so
                # focused checks and simulations read the same catalog.
                if config.get('changes'):
                    subprocess.run([sys.executable,'-c',MATERIALIZE,json.dumps(config['changes'])],cwd=dest,check=True,capture_output=True,timeout=10)
                config['snapshot']=str(dest)
                config['hashes']={str(f.relative_to(dest)):digest(f) for f in sorted(dest.rglob('*')) if f.is_file() and '__pycache__' not in f.parts}
            shutil.copy2(Path(__file__).with_name('strategy_screens.py'),folder/'strategy_screens.py')
            plan['support_hashes']={'strategy_screens.py':digest(folder/'strategy_screens.py')}
            plan['discovery_prior_use']={o:self.overlaps(o,d['seed'],d['seed']+d['games']) for o in objectives}
            plan['schema_version']=1;plan['plan_hash']=fingerprint(plan)
            (folder/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
            with self.connect() as db:
                db.execute('BEGIN IMMEDIATE')
                # Recheck inside the write transaction, including reservations
                # made by another creator while source files were copied.
                for o in objectives:
                    if db.execute('SELECT 1 FROM seed_ledger WHERE objective=? AND start<? AND stop>?',
                                  (o,c['seed']+c['games'],c['seed'])).fetchone():raise ValueError('Confirmation block was reserved by another study.')
                db.execute('INSERT INTO studies VALUES (?,?,?,?)',(ident,time.time(),json.dumps(plan),str(folder)))
                for phase in ('discovery','confirmation'):
                    block=plan[phase]
                    for o in objectives:
                        db.execute('INSERT INTO seed_ledger VALUES (?,?,?,?,?,?,?)',
                                   (ident,o,block['seed'],block['seed']+block['games'],phase,'reserved','Frozen study '+plan['name']))
        except Exception:
            shutil.rmtree(folder);raise
        return ident

    def get(self,ident):
        with self.connect() as db:
            row=db.execute('SELECT * FROM studies ORDER BY created DESC LIMIT 1').fetchone() if ident=='latest' else db.execute('SELECT * FROM studies WHERE id=?',(ident,)).fetchone()
        if row is None:raise ValueError('Unknown study.')
        result=dict(row);result['plan']=json.loads(result['plan'])
        with self.connect() as db:
            records={r['kind']:json.loads(r['payload']) for r in db.execute('SELECT kind,payload FROM study_records WHERE study=?',(row['id'],))}
        result['reports']={phase:records[phase] for phase in ('discovery','confirmation') if phase in records}
        result['checks']=records.get('checks')
        return result

    def record(self,study,kind,value):
        with self.connect() as db:db.execute('INSERT OR REPLACE INTO study_records VALUES (?,?,?)',(study['id'],kind,json.dumps(value)))
        name='checks.json' if kind=='checks' else kind+'-report.json'
        (Path(study['folder'])/name).write_text(json.dumps(value,indent=2)+'\n')

    def list(self):
        with self.connect() as db:return [dict(r) for r in db.execute('SELECT id,created,folder FROM studies ORDER BY created DESC')]

    def check_frozen(self,study):
        plan=study['plan'];copy_plan={k:v for k,v in plan.items() if k!='plan_hash'}
        if fingerprint(copy_plan)!=plan['plan_hash'] or json.loads((Path(study['folder'])/'plan.json').read_text())!=plan:raise ValueError('Frozen plan changed. Preserve it and create a new study.')
        for arm,config in plan['arms'].items():
            root=Path(config['snapshot'])
            actual={str(f.relative_to(root)):digest(f) for f in sorted(root.rglob('*')) if f.is_file() and '__pycache__' not in f.parts and '.pytest_cache' not in f.parts}
            if actual!=config['hashes']:raise ValueError('Frozen '+arm+' source changed; create a new study.')
        for file,sha in plan['support_hashes'].items():
            if digest(Path(study['folder'])/file)!=sha:raise ValueError('Frozen strategy screen source changed.')

    def verify(self,ident):
        study=self.get(ident)
        with exclusive(Path(study['folder'])/'.worker.lock') as lock:
            return self._verify(study,lock)

    def _verify(self,study,lock):
        self.check_frozen(study);folder=Path(study['folder'])
        if study.get('checks') is not None:return study['checks']
        rows=[]
        for arm,config in study['plan']['arms'].items():
            with (folder/(arm+'-checks.txt')).open('w') as log:
                try:
                    code=subprocess.run([sys.executable,'-m','pytest','-q',*[v['node'] for v in study['plan']['checks']]],
                        cwd=config['snapshot'],stdout=log,stderr=subprocess.STDOUT,timeout=60,pass_fds=(lock.fileno(),)).returncode
                except subprocess.TimeoutExpired:code=124
            rows.append({'arm':arm,'exit_code':code,'log':arm+'-checks.txt'})
        value={'passed':all(r['exit_code']==0 for r in rows),'checks':rows,'plan_hash':study['plan']['plan_hash'],
               'scope':'Recorded focused checks passed; independence and adequacy of their literal expectations still require review.'}
        self.record(study,'checks',value);return value

    def run(self,ident,phase='discovery'):
        if phase not in ('discovery','confirmation'):raise ValueError('Choose discovery or confirmation.')
        study=self.get(ident);folder=Path(study['folder']);plan=study['plan']
        ident=study['id']
        with exclusive(folder/'.worker.lock') as lock:
            self.check_frozen(study)
            if phase in study['reports']:return study['reports'][phase]
            if phase=='confirmation' and not study['reports'].get('discovery',{}).get('passed'):raise ValueError('Discovery must pass its declared gates before confirmation.')
            if not self._verify(study,lock)['passed']:raise ValueError('Focused rule checks failed; inspect the saved receipts before interpreting balance.')
            block=plan[phase]
            with self.connect() as db:
                for o in plan['objectives']:
                    if phase=='confirmation':
                        conflicts=db.execute("SELECT 1 FROM seed_ledger WHERE objective=? AND start<? AND stop>? AND source!=?",(o,block['seed']+block['games'],block['seed'],ident)).fetchone()
                        if conflicts:raise ValueError('Confirmation seeds were consumed or reserved elsewhere after freezing.')
                    db.execute("UPDATE seed_ledger SET state='consumed' WHERE source=? AND objective=? AND phase=?",(ident,o,phase))
            cells=[]
            for o in plan['objectives']:
                results={}
                for arm,config in plan['arms'].items():
                    name=phase+'-'+o+'-'+arm;database=folder/(arm+'.sqlite3');output=folder/(name+'.json')
                    # The frozen worker finds an existing cell by its stable
                    # name and resumes its own job after interruption.
                    payload={'database':str(database),'output':str(output),'name':ident+'-'+name,
                             'objective':o,'policy':config['policy'],'changes':[],
                             'screens':plan['screens'],'screen_source':str(folder/'strategy_screens.py'),**block}
                    with (folder/(name+'.txt')).open('a') as log:
                        try:
                            process=subprocess.run([sys.executable,'-c',WORKER,json.dumps(payload)],cwd=config['snapshot'],
                                stdout=log,stderr=subprocess.STDOUT,timeout=60,pass_fds=(lock.fileno(),))
                        except subprocess.TimeoutExpired:raise ValueError('Study cell timed out; evidence and consumed seeds are preserved. Resume this study to continue its existing cell.')
                    if process.returncode:raise ValueError('Study cell failed; inspect '+str(folder/(name+'.txt')))
                    job=json.loads(output.read_text())
                    if job['status']!='completed':raise ValueError('Cell did not complete; inspect its saved experiment.')
                    if [r['seed'] for r in job['results']]!=list(range(block['seed'],block['seed']+block['games'])):
                        raise ValueError('Cell seed inventory differs from its frozen plan.')
                    results[arm]=job
                left,right=(results[a]['results'] for a in ('control','candidate'))
                comparison=paired_comparison(left,right);gates=[];accept=plan['acceptance']
                if any(not r['valid'] for r in right):gates.append('Candidate diagnostics')
                # Invalid candidate outcomes must also fail preservation; paired
                # statistics exclude them, so check the complete seed inventory.
                candidates={r['seed']:r for r in right}
                for outcome,flag in (('PRIMARY_WIN','preserve_primary'),('ALTERNATIVE_WIN','preserve_alternative')):
                    if accept[flag] and any(r['win_status']==outcome and candidates.get(r['seed'],{}).get('win_status')!=outcome for r in left):gates.append('Lost '+outcome)
                if accept['preserve_primary_hashes'] and comparison['changed_primary_hash_seeds']:gates.append('Changed primary final hashes')
                if accept['require_both_routes'] and not all(any(r['win_status']==v for r in right) for v in ('PRIMARY_WIN','ALTERNATIVE_WIN')):gates.append('Both candidate routes not observed')
                screens={arm:{key:summarize(rows) for key,rows in job.get('strategy_screens',{}).items()} for arm,job in results.items()}
                for profile,summary in screens['candidate'].items():
                    if summary['invalid_games']:gates.append('Strategy screen diagnostics: '+profile)
                if plan['reject_sampled_universal_screens']:
                    for profile,summary in screens['candidate'].items():
                        if summary['wins']==block['games']:gates.append('Sampled universal recipe: '+profile)
                recovered=[a['seed'] for a,b in zip(left,right) if a['valid'] and a['win_status'].startswith('LOSS_') and b['valid'] and b['win_status'].endswith('_WIN')]
                cells.append({'objective':o,'control':summarize(left),'candidate':summarize(right),
                              'comparison':comparison,'recovered_seeds':recovered,'failures':gates,
                              'experiments':{a:results[a]['id'] for a in results},'strategy_screens':screens})
            failures=[o+': '+f for cell in cells for o in [cell['objective']] for f in cell['failures']]
            if sum(len(c['recovered_seeds']) for c in cells)<plan['acceptance']['min_recovered']:failures.append('Minimum recovered printed losses not met')
            report={'phase':phase,'plan_hash':plan['plan_hash'],'passed':not failures,'failures':failures,'cells':cells,
                    'sampling':'Fresh reserved block relative to this registry' if phase=='confirmation' else 'Development evidence; inspected seeds are consumed',
                    'interpretation':'Declared automated gates only; this is not human acceptance or proof of fun.'}
            self.record(study,phase,report)
            return self.get(ident)['reports'][phase]


WORKER='''import json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'src'))
from tuck_in_terrors_sim.catalog import Catalog
from tuck_in_terrors_sim.experiments import ExperimentStore
p=json.loads(sys.argv[1]);store=ExperimentStore(p['database'])
with store.connect() as db:
 rows=db.execute('SELECT id,manifest FROM experiments').fetchall()
ident=next((r[0] for r in rows if json.loads(r[1])['name']==p['name']),None)
if ident is None:ident=store.create(Catalog.load(),p['objective'],p['policy'],p['games'],p['seed'],p['name'],p['changes'])
if store.get(ident)['status']=='running':store.set_status(ident,'paused')
job=store.run(ident)
if job['status']!='completed':raise RuntimeError(job.get('error') or job['status'])
value=store.get(ident,True)
if p['screens']:
 import importlib.util
 spec=importlib.util.spec_from_file_location('frozen_strategy_screens',p['screen_source']);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 with store.connect() as db:db.execute('CREATE TABLE IF NOT EXISTS study_screen_games (cell TEXT,profile TEXT,seed INTEGER,result TEXT,PRIMARY KEY(cell,profile,seed))')
 value['strategy_screens']={}
 for profile in p['screens']:
  with store.connect() as db:done={r[0]:json.loads(r[1]) for r in db.execute('SELECT seed,result FROM study_screen_games WHERE cell=? AND profile=?',(p['name'],profile))}
  for seed in range(p['seed'],p['seed']+p['games']):
   if seed not in done:
    done[seed]=module.ScreenGame(Catalog.load(),p['objective'],'scoring_ai',seed,screen=profile).run()
    with store.connect() as db:db.execute('INSERT INTO study_screen_games VALUES (?,?,?,?)',(p['name'],profile,seed,json.dumps(done[seed])))
  value['strategy_screens'][profile]=[done[seed] for seed in range(p['seed'],p['seed']+p['games'])]
 value['strategy_screen_scope']='Developer counterfactual subclasses, not canonical experiment games or additional independent samples. Source is frozen with the study.'
Path(p['output']).write_text(json.dumps(value,indent=2))
'''

MATERIALIZE='''import json,sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'src'))
from tuck_in_terrors_sim.catalog import Catalog
c=Catalog.load().variant(json.loads(sys.argv[1]))
for name,rows in [('cards',c.cards),('objectives',c.objectives)]:
 Path('data',name+'.json').write_text(json.dumps(rows,indent=2))
'''
