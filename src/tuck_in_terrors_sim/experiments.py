"""Persistent, resumable experiments and descriptive statistics."""
from __future__ import annotations
from collections import Counter
from pathlib import Path
import json
import math
import sqlite3
import statistics
import time
import uuid
import hashlib
from .catalog import Catalog, POLICIES, RULES_VERSION
from .engine import Game, EngineError

ENGINE_HASH = hashlib.sha256((Path(__file__).parent / 'engine.py').read_bytes()).hexdigest()


def summarize(results):
    valid = [r for r in results if r['valid']]
    wins = [r for r in valid if r['win_status'] in ('PRIMARY_WIN', 'ALTERNATIVE_WIN')]
    losses = [r for r in valid if r['win_status'].startswith('LOSS_')]
    n, k = len(valid), len(wins)
    interval = None
    rate = k / n if n else None
    if n:
        z = 1.959963984540054
        denom = 1 + z*z/n
        center = (rate + z*z/(2*n))/denom
        radius = z*math.sqrt(rate*(1-rate)/n + z*z/(4*n*n))/denom
        interval = [max(0, center-radius), min(1, center+radius)]
    mean = lambda rows, field: statistics.mean(r[field] for r in rows) if rows else None
    return {'games': len(results), 'valid_games': n, 'invalid_games': len(results)-n,
            'wins': k, 'losses': len(losses), 'win_rate': rate, 'win_interval_95': interval,
            'outcomes': dict(Counter(r['win_status'] for r in results)),
            'avg_turns_wins': mean(wins, 'turns_taken'), 'avg_turns_losses': mean(losses, 'turns_taken'),
            'avg_actions': mean(valid, 'actions'), 'avg_dead_turns': mean(valid, 'dead_turns'),
            'turn_distribution': dict(sorted(Counter(r['turns_taken'] for r in valid).items())),
            'interpretation': 'Diagnostic results present; resolve them before a balance conclusion.' if len(valid)!=len(results) else
                              'Small sample; use as an exploratory check.' if n < 100 else
                              'Policy-specific estimate under the recorded rules. Human playtesting is still needed.'}


def paired_comparison(baseline, variant):
    a = {r['seed']: r for r in baseline if r['valid']}
    b = {r['seed']: r for r in variant if r['valid']}
    attempted = {r['seed']:r for r in variant}
    common = sorted(a.keys() & b.keys())
    deltas = [int(b[s]['win_status'].endswith('_WIN'))-int(a[s]['win_status'].endswith('_WIN')) for s in common]
    mean = statistics.mean(deltas) if deltas else None
    interval = None
    discordant = sum(d != 0 for d in deltas)
    varied = len(set(deltas)) > 1
    if len(deltas) >= 30 and varied:
        margin = 1.96 * statistics.stdev(deltas) / math.sqrt(len(deltas))
        interval = [max(-1, mean-margin), min(1, mean+margin)]
    return {'paired_games': len(common), 'excluded_pairs': max(len(baseline), len(variant))-len(common),
            'route_transitions': dict(Counter(a[s]['win_status']+' → '+b[s]['win_status'] for s in common)),
            'lost_primary_seeds': [s for s in sorted(a.keys()&attempted.keys()) if a[s]['win_status']=='PRIMARY_WIN' and attempted[s]['win_status']!='PRIMARY_WIN'],
            'lost_alternative_seeds': [s for s in sorted(a.keys()&attempted.keys()) if a[s]['win_status']=='ALTERNATIVE_WIN' and attempted[s]['win_status']!='ALTERNATIVE_WIN'],
            'route_preservation_scope':'All matching attempts, including candidate diagnostics. Statistical differences use valid pairs only.',
            'changed_primary_hash_seeds': [s for s in common if a[s]['win_status']==b[s]['win_status']=='PRIMARY_WIN'
                                            and a[s].get('state_hash')!=b[s].get('state_hash')],
            'excluded_seeds': sorted(({r['seed'] for r in baseline}|{r['seed'] for r in variant})-set(common)),
            'win_rate_change': mean, 'approximate_interval_95': interval,
            'discordant_pairs': discordant,
            'interval_note': ('No discordant pairs observed; zero empirical variance cannot establish zero uncertainty.' if deltas and not discordant else
                              'All paired differences are identical; zero empirical variance cannot establish zero uncertainty.' if deltas and not varied else
                              'Difference interval requires 30 valid pairs.' if len(deltas) < 30 else
                              'Normal approximation; sparse discordant pairs can make this interval unreliable.'),
            'method': 'Paired seed differences; normal approximation only for 30+ valid pairs. Divergent actions can consume random streams differently.'}


class ExperimentStore:
    def __init__(self, path='results/workbench.sqlite3'):
        self.path = Path(path).resolve()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript('''
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS experiments (
                    id TEXT PRIMARY KEY, created REAL NOT NULL, status TEXT NOT NULL,
                    manifest TEXT NOT NULL, summary TEXT, error TEXT);
                CREATE TABLE IF NOT EXISTS games (
                    experiment_id TEXT NOT NULL, game_index INTEGER NOT NULL, result TEXT NOT NULL,
                    PRIMARY KEY(experiment_id, game_index));
            ''')

    def connect(self):
        db = sqlite3.connect(self.path, timeout=20)
        db.row_factory = sqlite3.Row
        return db

    def create(self, catalog, objective='OBJ01', policy='scoring_ai', games=100, seed=0,
               name='', changes=None, baseline=None, notes=''):
        if type(games) is not int or not 1 <= games <= 10000: raise ValueError('Games must be an integer from 1 to 10,000')
        if type(seed) is not int or not 0 <= seed < 2**53: raise ValueError('Seed must be an integer from 0 to 2^53−1')
        if policy not in POLICIES: raise ValueError('Unknown policy')
        changes = changes or []
        variant = catalog.variant(changes) if changes else catalog
        oid = variant.objective_id(objective)
        # Validate setup before creating a job, using the exact selected seed.
        Game(variant, oid, policy, seed)
        if baseline:
            previous = self.get(baseline)
            if not previous: raise ValueError('Unknown baseline')
            m = previous['manifest']
            if m.get('engine_hash') != ENGINE_HASH or m['rules_version'] != RULES_VERSION:
                raise ValueError('Baseline uses a different engine; run a fresh baseline')
            if (m['objective'], m['policy'], m['seed'], m['games']) != (oid, policy, seed, games):
                raise ValueError('Comparison must use the same objective, policy, seed and game count as its baseline')
            if previous['status'] != 'completed': raise ValueError('Baseline must be completed')
        manifest = {'schema_version': 1, 'rules_version': RULES_VERSION, 'engine_hash': ENGINE_HASH, 'objective': oid,
                    'policy': policy, 'games': games, 'seed': seed, 'name': str(name)[:160],
                    'notes': str(notes)[:4000], 'changes': changes, 'baseline': baseline,
                    'content_hash': variant.hash, 'catalog': {'cards': variant.cards, 'objectives': variant.objectives}}
        ident = uuid.uuid4().hex
        with self.connect() as db:
            db.execute('INSERT INTO experiments VALUES (?, ?, ?, ?, NULL, NULL)',
                       (ident, time.time(), 'queued', json.dumps(manifest)))
        return ident

    def get(self, ident, include_results=False):
        with self.connect() as db:
            row = db.execute('SELECT * FROM experiments WHERE id=?', (ident,)).fetchone()
            if row is None: return None
            count = db.execute('SELECT COUNT(*) FROM games WHERE experiment_id=?', (ident,)).fetchone()[0]
            result = dict(row)
            result['manifest'] = json.loads(result['manifest'])
            result['summary'] = json.loads(result['summary']) if result['summary'] else None
            result['finished_games'] = count
            if include_results:
                result['results'] = [json.loads(r[0]) for r in db.execute('SELECT result FROM games WHERE experiment_id=? ORDER BY game_index', (ident,))]
            return result

    def list(self):
        with self.connect() as db:
            rows = db.execute('SELECT id FROM experiments ORDER BY created DESC LIMIT 100').fetchall()
        jobs = [self.get(row[0]) for row in rows]
        for job in jobs: job['manifest'].pop('catalog', None)
        return jobs

    def set_status(self, ident, status, error=None):
        with self.connect() as db:
            db.execute('UPDATE experiments SET status=?, error=? WHERE id=?', (status, error, ident))

    def recover(self):
        with self.connect() as db:
            db.execute("UPDATE experiments SET status='paused' WHERE status IN ('running', 'queued')")

    def cancel(self, ident):
        job = self.get(ident)
        if not job: raise ValueError('Unknown experiment')
        if job['status'] in ('running', 'queued'): self.set_status(ident, 'paused')

    def run(self, ident, progress=None):
        job = self.get(ident, True)
        if job is None: raise ValueError('Unknown experiment')
        if job['status'] == 'completed': return job
        m = job['manifest']
        if m['rules_version'] != RULES_VERSION or m.get('engine_hash') != ENGINE_HASH: raise ValueError('Rules version changed; start a new experiment')
        catalog = Catalog(**m['catalog'])
        with self.connect() as db:
            claimed = db.execute("UPDATE experiments SET status='running', error=NULL WHERE id=? AND status IN ('queued','paused','error')", (ident,)).rowcount
        if not claimed: raise ValueError('Experiment is already running')
        try:
            results = job['results']
            for i in range(len(results), m['games']):
                if self.get(ident)['status'] != 'running': return self.get(ident)
                try:
                    game = Game(catalog, m['objective'], m['policy'], m['seed'] + i)
                    result = game.run()
                except (EngineError, ValueError) as exc:
                    raise EngineError(f'Game {i}: setup failed: {exc}') from exc
                results.append(result)
                with self.connect() as db:
                    db.execute('INSERT INTO games VALUES (?, ?, ?)', (ident, i, json.dumps(result)))
                if progress: progress(i+1, m['games'])
            summary = summarize(results)
            if m.get('baseline'):
                summary['comparison'] = paired_comparison(self.get(m['baseline'], True)['results'], results)
            with self.connect() as db:
                db.execute("UPDATE experiments SET status='completed', summary=? WHERE id=?", (json.dumps(summary), ident))
        except Exception as exc:
            self.set_status(ident, 'error', f'{type(exc).__name__}: {exc}')
        return self.get(ident)

    def replay(self, ident, index):
        job = self.get(ident, True)
        if not job or not 0 <= index < len(job['results']): raise ValueError('Unknown completed game index')
        m = job['manifest']; original = job['results'][index]
        if m['rules_version'] != RULES_VERSION or m.get('engine_hash') != ENGINE_HASH: raise ValueError('Replay requires the original rules version')
        result = Game(Catalog(**m['catalog']), m['objective'], m['policy'], original['seed'], trace=True).run()
        if result['state_hash'] != original['state_hash']: raise EngineError('Replay checksum differs from stored result')
        return result
