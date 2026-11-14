"""Short, dependency-free command line workflows for the local workbench."""
import argparse
import json
import sys
from pathlib import Path
from .catalog import Catalog, POLICIES
from .experiments import ExperimentStore


def main_cli(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0].startswith('--') and argv[0] not in ('--help', '-h'):
        argv.insert(0, 'run')
    parser = argparse.ArgumentParser(description="Tuck'd-In Terrors game-design workbench")
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('validate', help='Validate the complete game catalog')
    sub.add_parser('catalog', help='List objectives and policies')
    run = sub.add_parser('run', help='Run a reproducible experiment')
    run.add_argument('--objective', '-o', default='OBJ01')
    run.add_argument('--ai', default='scoring_ai')
    run.add_argument('--simulations', '-n', type=int, default=100)
    run.add_argument('--seed', type=int, default=0)
    run.add_argument('--name', default='')
    run.add_argument('--variant', help='JSON file containing a list of numerical changes')
    run.add_argument('--baseline', help='Completed experiment ID for a paired comparison')
    run.add_argument('--output-file', help='Export the full experiment JSON')
    run.add_argument('--output-dir', default='results')
    run.add_argument('--balance-report', action='store_true', help='Compatibility alias; every run includes a summary')
    run.add_argument('--no-scorecard', action='store_true')
    run.add_argument('--visualize', action='store_true', help='Open results with the serve command for charts')
    run.add_argument('--deep-dive', type=int, default=0, help='Export traces for the first N experiment games')
    run.add_argument('--verbose', action='store_true', help='Print the first game replay')
    resume = sub.add_parser('resume'); resume.add_argument('id')
    replay = sub.add_parser('replay'); replay.add_argument('id'); replay.add_argument('index', type=int, nargs='?', default=0)
    history = sub.add_parser('history')
    serve = sub.add_parser('serve', help='Open the local browser workbench')
    serve.add_argument('--port', type=int, default=8765)
    play = sub.add_parser('play', help='Start the local guided game')
    play.add_argument('--port', type=int, default=8765)
    study=sub.add_parser('study',help='Freeze, verify and run a local two-arm playtest study')
    study.add_argument('action',choices=['init','create','verify','run','show','list','import-history','consume'])
    study.add_argument('target',nargs='?')
    study.add_argument('--registry',default='results/playtests.sqlite3')
    study.add_argument('--objective',default='OBJ05')
    study.add_argument('--phase',choices=['discovery','confirmation'],default='discovery')
    study.add_argument('--folder')
    study.add_argument('--seed',type=int)
    study.add_argument('--games',type=int)
    study.add_argument('--note',default='Manually recorded prior inspection or tuning')
    for cmd in (run, resume, replay, serve, play, history): cmd.add_argument('--database', default='results/workbench.sqlite3')
    args = parser.parse_args(argv)
    try:
        if args.command=='study':
            from .studies import StudyStore,template
            if args.action=='init':
                output=Path(args.target or 'study-plan.json')
                with output.open('x') as file:json.dump(template(args.objective),file,indent=2)
                print('Study template:',output.resolve());return 0
            studies=StudyStore(args.registry)
            if args.action=='create':
                ident=studies.create(json.loads(Path(args.target or 'study-plan.json').read_text()),args.folder)
                value={'id':ident,'folder':studies.get(ident)['folder'],'next_command':'./study run'}
            elif args.action=='list':value=studies.list()
            elif args.action=='import-history':value={'imported_records':studies.import_history(args.target or 'results/studies')}
            elif args.action=='consume':
                if args.seed is None or args.games is None:raise ValueError('Supply --seed and --games for the inspected block.')
                import uuid
                studies.consume('manual:'+uuid.uuid4().hex,args.objective,args.seed,args.games,args.note);value={'recorded':'consumed development seeds'}
            else:
                target=args.target or 'latest'
                value=studies.get(target) if args.action=='show' else studies.verify(target) if args.action=='verify' else studies.run(target,args.phase)
            print(json.dumps(value,indent=2));return 2 if isinstance(value,dict) and value.get('passed') is False else 0
        catalog = Catalog.load()
        if args.command == 'validate':
            print(f'Valid catalog: {len(catalog.cards)} cards, {sum(c["quantity_in_deck"] for c in catalog.cards)} copies, {len(catalog.objectives)} objectives. Content {catalog.hash[:12]}')
            return 0
        if args.command == 'catalog':
            for o in catalog.objectives: print(f'{o["objective_id"]}: {o["title"]}')
            print('Policies: ' + ', '.join(POLICIES)); return 0
        if args.command in ('serve', 'play'):
            from .web import serve
            serve(args.database, args.port, start_path='/play' if args.command == 'play' else '/'); return 0
        store = ExperimentStore(getattr(args, 'database', 'results/workbench.sqlite3'))
        if args.command == 'history':
            for job in store.list(): print(job['id'], job['status'], job['manifest']['name'] or job['manifest']['objective'])
            return 0
        if args.command == 'replay':
            print(json.dumps(store.replay(args.id, args.index), indent=2)); return 0
        if args.command == 'resume':
            job = store.run(args.id)
        else:
            if args.deep_dive < 0: raise ValueError('Deep dive count must be nonnegative')
            changes = json.loads(Path(args.variant).read_text()) if args.variant else []
            ident = store.create(catalog, args.objective, args.ai, args.simulations, args.seed,
                                 args.name, changes, args.baseline)
            print(f'Experiment {ident}')
            job = store.run(ident)
            if args.output_file:
                output = Path(args.output_file)
                if not output.is_absolute(): output = Path(args.output_dir) / output
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_text(json.dumps(store.get(ident, True), indent=2))
                print(f'Export: {output.resolve()}')
            if args.visualize: print('View charts: python3 main.py serve --database ' + str(store.path))
            for i in range(min(args.deep_dive, args.simulations)):
                out = Path(args.output_dir) / ident / f'replay_{i}.json'; out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(json.dumps(store.replay(ident, i), indent=2))
            if args.verbose and job['finished_games']: print(json.dumps(store.replay(ident, 0), indent=2))
        if job['status'] == 'error': raise ValueError(job['error'])
        print(json.dumps(job['summary'], indent=2))
        if job['summary'] and job['summary']['invalid_games']:
            print('Diagnostic outcomes detected. Inspect replays before drawing balance conclusions.', file=sys.stderr)
            return 2
        return 0
    except (ValueError, OSError, KeyError, RuntimeError, TypeError) as exc:
        print(f'Error: {exc}', file=sys.stderr); return 1


if __name__ == '__main__':
    raise SystemExit(main_cli())
