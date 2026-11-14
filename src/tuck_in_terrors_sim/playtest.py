"""Non-destructive branches and observations without changing game-save hashes."""
import copy
import json
import time
from .play import PlayError, advance


class PlaytestStore:
    TAGS=('interesting','confusing','unfair','repetitive','recovery','play-again','other')

    def __init__(self,play_store):
        self.play=play_store
        with self.play.connect() as db:
            db.executescript('''CREATE TABLE IF NOT EXISTS play_branches (
                child TEXT PRIMARY KEY,parent TEXT NOT NULL,decision_index INTEGER NOT NULL,
                request_token TEXT NOT NULL,original_answer TEXT,created REAL NOT NULL);
                CREATE TABLE IF NOT EXISTS play_observations (
                id INTEGER PRIMARY KEY,session TEXT NOT NULL,decision_index INTEGER NOT NULL,
                anchor TEXT NOT NULL,round INTEGER NOT NULL,tag TEXT NOT NULL,text TEXT NOT NULL,created REAL NOT NULL,
                transcript TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS playtest_imports (session TEXT PRIMARY KEY,provenance TEXT NOT NULL);''')

    def branch(self,ident,index,token):
        if type(index) is not int or index<0:raise PlayError('Choose a saved decision number.')
        with self.play.lock:
            original=self.play._load(ident)
            if index>len(original['answers']):raise PlayError('That decision is not in this night.')
            prefix=copy.deepcopy(original['answers'][:index])
            view=advance(original['manifest'],prefix);request=view.get('request')
            if not request or request['token']!=token:raise PlayError('This decision has changed. Refresh before branching.')
            # Creation and provenance are committed together. No later answers,
            # revisions or subjective observations are copied into the branch.
            with self.play.connect() as db:
                import uuid
                child=uuid.uuid4().hex;now=time.time()
                db.execute('INSERT INTO play_sessions VALUES (?,?,?,?,?,?,?)',
                    (child,now,now,json.dumps(original['manifest']),json.dumps(prefix),'[]','""'))
                answer=original['answers'][index]['answer'] if index<len(original['answers']) else None
                db.execute('INSERT INTO play_branches VALUES (?,?,?,?,?,?)',
                           (child,ident,index,token,answer,now))
            return self.view(child)

    def decisions(self,ident):
        saved=self.play._load(ident)
        return [{'index':i,'number':i+1,'choice':a['label'],'token':a['request']}
                for i,a in enumerate(saved['answers'])]

    def observe(self,ident,token,tag,text):
        if tag not in self.TAGS:raise PlayError('Choose a listed observation tag.')
        if not isinstance(text,str) or len(text)>4000:raise PlayError('Keep the observation under 4,000 characters.')
        with self.play.lock:
            view=self.play.get(ident)
            anchor=view['request']['token'] if view['request'] else view['state_hash']
            if token!=anchor:raise PlayError('This night changed. Refresh to attach the observation to the right moment.')
            with self.play.connect() as db:
                if db.execute('SELECT COUNT(*) FROM play_observations WHERE session=?',(ident,)).fetchone()[0]>=200:
                    raise PlayError('This night has 200 observations. Export it before collecting more.')
                saved=self.play._load(ident)
                db.execute('INSERT INTO play_observations VALUES (NULL,?,?,?,?,?,?,?,?)',
                    (ident,view['decisions'],anchor,view['round'],tag,text,time.time(),json.dumps(saved['answers'])))
        return self.view(ident)

    def view(self,ident):
        view=self.play.get(ident)
        with self.play.connect() as db:
            row=db.execute('SELECT parent,decision_index,request_token,original_answer FROM play_branches WHERE child=?',(ident,)).fetchone()
            observations=db.execute('SELECT decision_index,anchor,round,tag,text,created FROM play_observations WHERE session=? ORDER BY id',(ident,)).fetchall()
            origin=db.execute('SELECT provenance FROM playtest_imports WHERE session=?',(ident,)).fetchone()
        view['branch']=(dict(zip(('parent','decision_index','request_token','original_answer'),row)) if row else None)
        view['observations']=[dict(zip(('decision_index','anchor','round','tag','text','created'),r)) for r in observations]
        view['branch_origin']=json.loads(origin[0]) if origin else None
        return view

    def export(self,ident):
        payload=self.play.export(ident)
        # Export remains possible when an old game cannot be replayed.
        with self.play.connect() as db:
            row=db.execute('SELECT parent,decision_index,request_token,original_answer FROM play_branches WHERE child=?',(ident,)).fetchone()
            notes=db.execute('SELECT decision_index,anchor,round,tag,text,created,transcript FROM play_observations WHERE session=? ORDER BY id',(ident,)).fetchall()
            origin=db.execute('SELECT provenance FROM playtest_imports WHERE session=?',(ident,)).fetchone()
        payload['playtest']={'branch':dict(zip(('parent','decision_index','request_token','original_answer'),row)) if row else None,
            'observations':[{**dict(zip(('decision_index','anchor','round','tag','text','created'),r[:6])),
                             'answers':json.loads(r[6])} for r in notes],
            'imported_from':json.loads(origin[0]) if origin else None}
        return payload

    def restore(self,payload):
        if not isinstance(payload,dict):raise PlayError('Choose an exported night.')
        extra=payload.get('playtest',{})
        if not isinstance(extra,dict):raise PlayError('Invalid playtest observations.')
        notes=extra.get('observations',[])
        if not isinstance(notes,list) or len(notes)>200:raise PlayError('Invalid playtest observations.')
        origin=extra.get('branch') or extra.get('imported_from')
        if origin is not None and (not isinstance(origin,dict) or len(json.dumps(origin))>8000):raise PlayError('Invalid branch provenance.')
        # Validate every anchor against the actual transcript before persisting.
        for note in notes:
            if not isinstance(note,dict) or type(note.get('decision_index')) is not int or not isinstance(note.get('answers'),list) or len(note['answers'])>2000 or note['decision_index']!=len(note['answers']):
                raise PlayError('Invalid observation position.')
            if note.get('tag') not in self.TAGS or not isinstance(note.get('text'),str) or len(note['text'])>4000:
                raise PlayError('Invalid observation text or tag.')
            if any(not isinstance(a,dict) or not isinstance(a.get('request'),str) or not isinstance(a.get('answer'),str)
                   or not isinstance(a.get('label'),str) or len(a['label'])>8000 for a in note['answers']):
                raise PlayError('Invalid observation transcript.')
            view=advance(payload['manifest'],note['answers'])
            anchor=view['request']['token'] if view.get('request') else view['state_hash']
            if anchor!=note.get('anchor') or view['round']!=note.get('round'):raise PlayError('Observation does not match its saved moment.')
        restored=self.play.restore(payload)
        with self.play.connect() as db:
            for note in notes:
                db.execute('INSERT INTO play_observations VALUES (NULL,?,?,?,?,?,?,?,?)',
                    (restored['id'],note['decision_index'],note['anchor'],note['round'],note['tag'],note['text'],time.time(),json.dumps(note['answers'])))
            if origin is not None:db.execute('INSERT INTO playtest_imports VALUES (?,?)',(restored['id'],json.dumps(origin)))
        # Imported parent IDs are historical provenance, never links to an
        # unrelated local save. Original provenance stays in the input export.
        return self.view(restored['id'])
