"""Mechanical replay clues, not claims of optimal play or measured enjoyment."""
from collections import Counter


def inspect_replay(result):
    actions=result.get('decisions',[])
    repeats=Counter((a['kind'],a.get('card',0),a.get('effect',-1)) for a in actions)
    repeated=[{'kind':k[0],'card':k[1],'effect':k[2],'count':n} for k,n in repeats.items()
              if n>=8 and k[0]!='pass']
    outcome=result['win_status']
    tags=[]
    if outcome=='ENGINE_ERROR':tags.append('rules-or-runtime-error')
    if outcome.startswith('BUDGET_'):tags.append('computation-stop')
    if repeated:tags.append('repeated-action-pattern')
    if result.get('dead_turns',0):tags.append('turns-without-main-action')
    if outcome.startswith('LOSS_'):tags.append('printed-game-loss')
    return {'tags':tags or ['unclassified'], 'repeated_actions':repeated,
            'dead_turns':result.get('dead_turns',0),
            'classification':'Provisional mechanical clues. A loss is not proved unavoidable; repetition is not proved an exploit.',
            'human_experience':'Unmeasured'}


def first_divergence(left,right):
    a,b=left.get('trace',[]),right.get('trace',[])
    for index in range(max(len(a),len(b))):
        before=a[index] if index<len(a) else None
        after=b[index] if index<len(b) else None
        if before!=after:
            return {'event_index':index,'control':before,'candidate':after,
                    'scope':'First recorded event difference; it is not necessarily the cause of the outcome. Later random consumption may diverge.'}
    return None


def inspect_experiment(store,ident,offset=0):
    if type(offset) is not int or offset<0:raise ValueError('Choose a nonnegative inspection offset.')
    job=store.get(ident,True)
    if not job:raise ValueError('Unknown experiment.')
    candidates=[(i,r) for i,r in enumerate(job['results']) if not r['valid'] or r['win_status'].startswith('LOSS_')]
    groups={};rows=[]
    for index,result in candidates[offset:offset+10]:
        try:
            replay=store.replay(ident,index);clues=inspect_replay(replay)
        except (ValueError,RuntimeError) as exc:
            clues={'tags':['replay-unavailable'],'error':str(exc)}
        rows.append({'seed':result['seed'],'game_index':index,'outcome':result['win_status'],**clues})
        for tag in clues['tags']:groups.setdefault(tag,[]).append(result['seed'])
    return {'eligible_games':len(candidates),'offset':offset,'inspected_games':len(rows),
            'next_offset':offset+len(rows) if offset+len(rows)<len(candidates) else None,
            'groups':groups,'games':rows,
            'scope':'At most ten strict replays per request. Provisional patterns, not causal diagnoses or unavoidable-loss claims.'}
