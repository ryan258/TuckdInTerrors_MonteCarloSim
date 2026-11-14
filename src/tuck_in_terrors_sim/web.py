"""Loopback-only, dependency-free HTTP adapter for the shared application service."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import json
import mimetypes
import threading
from .catalog import Catalog
from .experiments import ExperimentStore
from .play import PlayStore
from .playtest import PlaytestStore
from .inspection import inspect_replay, first_divergence, inspect_experiment


@contextmanager
def workbench_lock(database):
    """One serving application per database, including an embedded host.

    Take this lock before recovering interrupted jobs. It is independent of
    study locks, which continue to protect their own frozen workers.
    """
    path = Path(database).resolve().with_suffix('.server.lock')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a+b') as handle:
        try:
            import fcntl
        except ImportError:  # Windows keeps the standalone launcher supported.
            import msvcrt
            handle.write(b'0'); handle.flush(); handle.seek(0)
            try: msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                raise RuntimeError('This Terrors workspace is already open. Stop its other launcher first.') from None
            try: yield
            finally:
                handle.seek(0); msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            try: fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise RuntimeError('This Terrors workspace is already open. Stop its other launcher first.') from None
            try: yield
            finally: fcntl.flock(handle, fcntl.LOCK_UN)


class WorkbenchServer(ThreadingHTTPServer):
    daemon_threads = True
    def __init__(self, address, store, catalog):
        self.store, self.catalog = store, catalog
        self.play_store = PlayStore(store.path, catalog)
        self.worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix='experiment')
        self.pending = set()
        self.pending_lock = threading.Lock()
        super().__init__(address, Handler)

    def schedule(self, ident):
        with self.pending_lock:
            if ident in self.pending: return
            if len(self.pending) >= 8: raise ValueError('Queue is full; finish or pause an experiment first')
            self.pending.add(ident)
        def execute():
            try:
                if self.store.get(ident)['status'] == 'queued': self.store.run(ident)
            except Exception as exc:
                self.store.set_status(ident, 'error', f'{type(exc).__name__}: {exc}')
            finally:
                with self.pending_lock:
                    self.pending.discard(ident)
                    restart = self.store.get(ident)['status'] == 'queued'
                if restart: self.schedule(ident)
        self.worker.submit(execute)

    def server_close(self):
        for job in self.store.list():
            if job['status'] in ('running', 'queued'): self.store.cancel(job['id'])
        self.worker.shutdown(wait=True, cancel_futures=True)
        super().server_close()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def respond(self, payload, status=200, mime='application/json', download=None):
        body = json.dumps(payload).encode() if mime == 'application/json' else payload
        self.send_response(status)
        self.send_header('Content-Type', mime + ('; charset=utf-8' if mime.startswith(('text/', 'application/json')) else ''))
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        if download: self.send_header('Content-Disposition', f'attachment; filename="{download}"')
        self.end_headers(); self.wfile.write(body)

    def trusted_origin(self):
        host = self.headers.get('Host', '')
        expected = {f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}'}
        origin = self.headers.get('Origin')
        return host in expected and (origin is None or origin in {f'http://{h}' for h in expected})

    def do_GET(self):
        if not self.trusted_origin(): return self.respond({'error': 'Local access only'}, 403)
        parsed = urlparse(self.path); path = parsed.path
        try:
            if path == '/api/catalog':
                return self.respond({'cards': self.server.catalog.cards, 'objectives': self.server.catalog.objectives,
                                     'content_hash': self.server.catalog.hash})
            if path == '/api/experiments': return self.respond(self.server.store.list())
            if path == '/api/play': return self.respond(self.server.play_store.list())
            if path.startswith('/api/play/'):
                parts = path.split('/');ident = parts[3]
                testing=PlaytestStore(self.server.play_store)
                if len(parts) == 5 and parts[4] == 'export':
                    return self.respond(testing.export(ident), download=f'terrors-night-{ident}.json')
                if len(parts)==5 and parts[4]=='decisions':return self.respond(testing.decisions(ident))
                if len(parts) == 4: return self.respond(testing.view(ident))
                raise ValueError('Unknown play route')
            if path.startswith('/api/experiments/'):
                parts = path.split('/'); ident = parts[3]
                if len(parts)==5 and parts[4]=='triage':
                    offset=int(parse_qs(parsed.query).get('offset',['0'])[0])
                    return self.respond(inspect_experiment(self.server.store,ident,offset))
                if len(parts) == 5 and parts[4] == 'replay':
                    index = int(parse_qs(parsed.query).get('index', ['0'])[0])
                    result=self.server.store.replay(ident,index)
                    result['inspection']=inspect_replay(result)
                    baseline=self.server.store.get(ident)['manifest'].get('baseline')
                    if baseline:
                        before=self.server.store.replay(baseline,index)
                        result['baseline_divergence']=first_divergence(before,result)
                    return self.respond(result)
                download = len(parts) == 5 and parts[4] == 'export'
                job = self.server.store.get(ident, include_results=True)
                if not job: return self.respond({'error': 'Experiment not found'}, 404)
                if download: return self.respond(job, download=f'terrors-{ident}.json')
                job['manifest'].pop('catalog', None)
                return self.respond(job)
            assets = {'/': ('index.html', 'text/html'), '/app.js': ('app.js', 'text/javascript'), '/app.css': ('app.css', 'text/css'), '/nursery.png': ('nursery.png', 'image/png'),
                      '/play': ('play.html', 'text/html'), '/play.js': ('play.js', 'text/javascript'), '/play.css': ('play.css', 'text/css')}
            if path in assets:
                name, mime = assets[path]
                return self.respond((Path(__file__).parent / 'assets' / name).read_bytes(), mime=mime)
            return self.respond({'error': 'Not found'}, 404)
        except (ValueError, KeyError, RuntimeError) as exc:
            return self.respond({'error': str(exc)}, 400)

    def do_POST(self):
        if not self.trusted_origin(): return self.respond({'error': 'Local access only'}, 403)
        try:
            length = int(self.headers.get('Content-Length', '0'))
            limit = 5_000_000 if urlparse(self.path).path == '/api/play/restore' else 1_000_000
            if not 0 < length <= limit: raise ValueError('Invalid request size')
            if self.headers.get('Content-Type', '').split(';')[0] != 'application/json': raise ValueError('JSON request required')
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict): raise ValueError('Expected a JSON object')
            path = urlparse(self.path).path
            if path == '/api/play':
                return self.respond(self.server.play_store.create(data.get('objective', 'OBJ01'), data.get('seed')), 201)
            if path == '/api/play/restore':
                return self.respond(PlaytestStore(self.server.play_store).restore(data), 201)
            if path.startswith('/api/play/'):
                parts = path.split('/')
                if len(parts) != 5: raise ValueError('Unknown play action')
                ident, action = parts[3:]
                testing=PlaytestStore(self.server.play_store)
                if action=='branch':return self.respond(testing.branch(ident,data.get('index'),data.get('token')),201)
                if action=='observe':return self.respond(testing.observe(ident,data.get('token'),data.get('tag'),data.get('text','')))
                if action == 'answer': result = self.server.play_store.answer(ident, data.get('token'), data.get('answer'))
                elif action == 'undo': result = self.server.play_store.undo(ident, data.get('token'))
                elif action == 'feedback': result = self.server.play_store.feedback(ident, data.get('text'))
                else: raise ValueError('Unknown play action')
                return self.respond(testing.view(result['id']))
            if path == '/api/experiments':
                with self.server.pending_lock:
                    if len(self.server.pending) >= 8: raise ValueError('Queue is full')
                ident = self.server.store.create(self.server.catalog,
                    data.get('objective', 'OBJ01'), data.get('policy', 'scoring_ai'),
                    data.get('games', 100), data.get('seed', 0), data.get('name', ''),
                    data.get('changes', []), data.get('baseline'), data.get('notes', ''))
                self.server.schedule(ident)
                return self.respond({'id': ident}, 201)
            parts = path.split('/')
            if len(parts) == 5 and parts[1:3] == ['api', 'experiments']:
                ident, action = parts[3:]
                job = self.server.store.get(ident)
                if not job: raise ValueError('Unknown experiment')
                if action == 'pause': self.server.store.cancel(ident)
                elif action == 'resume':
                    if job['status'] not in ('paused', 'error'): raise ValueError('Only paused or failed jobs can resume')
                    self.server.store.set_status(ident, 'queued'); self.server.schedule(ident)
                else: raise ValueError('Unknown action')
                return self.respond({'id': ident})
            return self.respond({'error': 'Not found'}, 404)
        except (ValueError, KeyError, TypeError, RuntimeError) as exc:
            return self.respond({'error': str(exc)}, 400)


def serve(database='results/workbench.sqlite3', port=8765, start_path='/'):
    with workbench_lock(database):
        store = ExperimentStore(database); store.recover()
        server = WorkbenchServer(('127.0.0.1', port), store, Catalog.load())
        print(f"Tuck'd-In Terrors: http://127.0.0.1:{server.server_port}{start_path}", flush=True)
        print('Local database:', store.path, flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
        finally: server.server_close()
