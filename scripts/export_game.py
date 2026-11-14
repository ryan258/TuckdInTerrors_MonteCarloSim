"""Export the current local game, reference catalog and matching source build."""
import argparse
from datetime import datetime,timezone
import hashlib
import html
import json
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile
import zipfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from tuck_in_terrors_sim.catalog import Catalog,RULES_VERSION
from tuck_in_terrors_sim.studies import StudyStore


def reference(catalog):
    esc=html.escape
    parts=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tuck’d-In Terrors cards and scenarios</title><style>body{font:18px/1.5 system-ui,sans-serif;max-width:1100px;margin:auto;padding:2rem;color:#222;background:#faf8f1}a{color:#65305a}article{background:white;padding:1.2rem;border:1px solid #aaa;margin:1rem 0;break-inside:avoid}h2{margin-top:3rem}h3{margin-top:0}.meta{font-weight:600}.flavor{font-style:italic}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:1rem}@media print{body{font-size:11pt;background:white;padding:0}.cards{display:block}article{border-color:#444}nav{display:none}}</style>
<h1>Tuck’d-In Terrors</h1>''',f'<p>Rules prototype {esc(RULES_VERSION)} · 31 designs · 40 physical copies · 8 scenarios.</p>',
    '<p>This is an offline card and scenario reference, printable as a reference sheet. Use the guided game for play and automatic bookkeeping. The rules ledger records unresolved interpretations; this export does not establish finished game balance or human enjoyment.</p>',
    '<nav><a href="#cards">Cards</a> · <a href="#scenarios">Scenarios</a> · <a href="START_HERE.html">Launch instructions</a></nav><h2 id="cards">Cards</h2><div class="cards">']
    for card in catalog.cards:
        parts.append(f'<article><h3>{esc(card["name"])}</h3><p class="meta">{esc(card["card_id"])} · {esc(card["card_type"])} · {card["cost"]} mana · {card["quantity_in_deck"]} copies</p><p>{esc(card["text_rules"])}</p>')
        for effect in card['effect_logic_list']:
            parts.append('<p>'+esc(effect['description'])+'</p>')
        parts.append('<p class="flavor">'+esc(card['text_flavor'])+'</p></article>')
    parts.append('</div><h2 id="scenarios">Scenarios</h2>')
    for objective in catalog.objectives:
        parts.append(f'<article><h3>{esc(objective["title"])}</h3><p class="meta">{esc(objective["objective_id"])} · {esc(str(objective["difficulty"]))} · Nightfall {objective["nightfall_turn"] or "see scenario ending"}</p>')
        for label,field in [('Setup','setup_instructions'),('First Memory','first_memory_setup'),('Primary goal','primary_win_condition'),('Alternative goal','alternative_win_condition')]:
            parts.append('<p><strong>'+label+':</strong> '+esc(objective[field]['description'])+'</p>')
        for label,field in [('First Memory effects','first_memory_ongoing_effects'),('Nightmare Creep','nightmare_creep_effect')]:
            parts.append('<h4>'+label+'</h4>')
            for effect in objective[field]:parts.append('<p>'+esc(effect['description'])+'</p>')
        for text in objective['special_rules_text']:parts.append('<p>'+esc(text)+'</p>')
        banned=objective['card_rotation']['banned_card_ids']
        parts.append('<p>Rotation exclusions: '+esc(', '.join(banned) if banned else 'none')+'</p></article>')
    parts.append('</html>');return '\n'.join(parts)


def export(destination=None):
    catalog=Catalog.load()
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')
    destination=Path(destination or ROOT/'exports'/f'Tuckd-In-Terrors-{RULES_VERSION}-{stamp}.zip').resolve()
    if destination.exists():raise ValueError('That export already exists; choose a new filename.')
    destination.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='terrors-export-') as temp:
        stage=Path(temp)/f'Tuckd-In-Terrors-{RULES_VERSION}';stage.mkdir()
        package=stage/'src/tuck_in_terrors_sim';package.mkdir(parents=True)
        for name in ('__init__.py','__main__.py','catalog.py','engine.py','experiments.py','cli.py','play.py','web.py','studies.py','playtest.py','inspection.py','strategy_screens.py'):
            shutil.copy2(ROOT/'src/tuck_in_terrors_sim'/name,package/name)
        shutil.copytree(ROOT/'src/tuck_in_terrors_sim/assets',package/'assets')
        for name in ('data','docs','tests_workbench'):
            shutil.copytree(ROOT/name,stage/name,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        for name in ('main.py','pyproject.toml','README.md','ROADMAP.md','AGENTS.md','play','study'):
            shutil.copy2(ROOT/name,stage/name)
        (stage/'scripts').mkdir();shutil.copy2(Path(__file__),stage/'scripts/export_game.py')
        command=stage/'Start Game.command'
        command.write_text('#!/bin/sh\ncd "$(dirname "$0")" || exit 1\nexec python3 main.py play\n');command.chmod(0o755)
        (stage/'Cards and Scenarios.html').write_text(reference(catalog))
        (stage/'START_HERE.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Start Tuck’d-In Terrors</title><style>body{font:20px/1.6 system-ui,sans-serif;max-width:760px;margin:3rem auto;padding:1rem}code{background:#eee;padding:.2rem}</style>
<h1>Tuck’d-In Terrors</h1><p>This export includes the local guided game, all 31 card designs and eight scenarios, the playtest workbench, and matching source files.</p>
<h2>Play on this computer</h2><ol><li>Extract the entire ZIP. Keep the folders together.</li><li>Use Python 3.10 or newer. The guided game needs no additional Python packages.</li><li>On a Mac, open <strong>Start Game.command</strong>, or run <code>python3 main.py play</code> in this folder.</li><li>Open <a href="http://127.0.0.1:8765/play">http://127.0.0.1:8765/play</a>. Keep the terminal open. Ctrl+C stops the game.</li></ol>
<p>On Windows the equivalent source command is <code>py main.py play</code>. Device and browser acceptance remain separate from the local extraction checks.</p>
<h2>Read without starting the game</h2><p><a href="Cards%20and%20Scenarios.html">Open the offline card and scenario reference</a>. It can be printed as a reference sheet; it is not a finished cut-and-play deck layout.</p>
<h2>Saves and examples</h2><p>New games save to <code>results/workbench.sqlite3</code> inside this extracted folder. Export a night through Play before moving it to another build. The <code>examples</code> folder contains sixteen automated ordinary-opening route transcripts for the Restore control; they are examples, not actual human play observations.</p>
<h2>Playtest tools</h2><p>Use <code>python3 main.py serve</code> for the experiment notebook. Study plans, seed tracking, saved-choice branches and moment observations are described in <code>docs/PLAYTEST_SYSTEM.md</code>. Running study rule checks requires the optional pytest development dependency.</p>
<p>This is the current rules prototype. The full goal of enjoyable, rewarding and replayable human play remains unverified. The generic Memory Anchor note has no available action; current implemented protection and Infinity’s Last Stitch retain their explicit rules. See <code>docs/RULES.md</code> for interpretations.</p></html>''')
        examples=stage/'examples';examples.mkdir()
        matrix=ROOT/'results/studies/2026-10-18-ordinary-openings/current-route-matrix.json'
        if matrix.exists():
            entries=json.loads(matrix.read_text())
            for key,entry in entries.items():
                if not entry['current_matrix']:continue
                witness=json.loads((matrix.parent/'current-route-witnesses'/(key+'.json')).read_text())
                payload={k:witness['session'][k] for k in ('manifest','answers','revisions','feedback')}
                payload['example_scope']='Automated ordinary-opening route example, not human feedback.'
                (examples/(key+'.json')).write_text(json.dumps(payload,indent=2)+'\n')
        elif (ROOT/'examples').is_dir():
            shutil.copytree(ROOT/'examples',examples,dirs_exist_ok=True)
        registry=ROOT/'results/playtests.sqlite3';history=0
        if registry.exists():
            destination_store=StudyStore(stage/'results/playtests.sqlite3')
            with sqlite3.connect(registry.as_uri()+'?mode=ro',uri=True) as source,destination_store.connect() as target:
                for row in source.execute('SELECT source,objective,start,stop,phase,state,note FROM seed_ledger'):
                    key='exported-history:'+hashlib.sha256(row[0].encode()).hexdigest()
                    target.execute('INSERT OR IGNORE INTO seed_ledger VALUES (?,?,?,?,?,?,?)',
                        (key,row[1],row[2],row[3],row[4],'consumed','Prior local exposure or reservation retained conservatively in this export.'))
                    history+=1
        files=sorted(f for f in stage.rglob('*') if f.is_file())
        manifest={'game_rules_version':RULES_VERSION,'exported_at_utc':datetime.now(timezone.utc).isoformat(),
            'content_hash':catalog.hash,'designs':len(catalog.cards),'physical_copies':sum(c['quantity_in_deck'] for c in catalog.cards),
            'scenarios':len(catalog.objectives),'ordinary_route_examples':len(list(examples.glob('*.json'))),
            'historical_seed_records':history,'scope':'Current local prototype and matching source; not human acceptance or finished print production.',
            'files':{str(f.relative_to(stage)):{'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size} for f in files}}
        (stage/'EXPORT_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
        partial=destination.with_suffix('.zip.partial')
        try:
            with zipfile.ZipFile(partial,'w',zipfile.ZIP_DEFLATED) as archive:
                for file in files+[stage/'EXPORT_MANIFEST.json']:archive.write(file,arcname=stage.name+'/'+str(file.relative_to(stage)))
            with zipfile.ZipFile(partial) as archive:
                assert archive.testzip() is None
                for file,entry in manifest['files'].items():
                    assert hashlib.sha256(archive.read(stage.name+'/'+file)).hexdigest()==entry['sha256'],file
            partial.replace(destination)
        finally:
            if partial.exists():partial.unlink()
    return destination,manifest


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output');args=parser.parse_args()
    path,manifest=export(args.output)
    print(json.dumps({'export':str(path),'bytes':path.stat().st_size,
        'cards':manifest['designs'],'copies':manifest['physical_copies'],'scenarios':manifest['scenarios'],
        'examples':manifest['ordinary_route_examples'],'crc_and_hashes':'passed'},indent=2))
