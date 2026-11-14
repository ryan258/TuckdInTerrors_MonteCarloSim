"""One saved public decision changes the victory route under a fixed recipe."""
import copy

from storm_opening_recipe import StormOpeningDecisions, storm_opening
from tuck_in_terrors_sim.catalog import Catalog, fingerprint
from tuck_in_terrors_sim.play import HumanGame, PlayStore


def test_early_fluffstorm_keeps_an_alternative_but_gives_up_the_recorded_primary(tmp_path):
    game,result,export,requests=storm_opening(135008)
    fluff=next(p.uid for p in game.pieces.values() if p.card_id=='TCSPL003')
    def early_option(request):
        return next((o for o in request['options'] if o.get('action',{}).get('card')==fluff
                     and o['action']['kind']=='play'),None)
    request=next(r for r in requests if r['kind']=='action' and early_option(r)
                 and early_option(r)['id']!=export['answers'][r['index']]['answer'])
    option=early_option(request);index=request['index']
    answers=copy.deepcopy(export['answers'][:index])
    answers.append({'request':request['token'],'answer':option['id'],'label':option['label']})
    decisions=StormOpeningDecisions(answers)
    branch=HumanGame(Catalog.load(),'OBJ02',135008,decisions);changed=branch.run()
    assert result['win_status']=='PRIMARY_WIN' and result['night_round']==5
    assert changed['valid'] and changed['win_status']=='ALTERNATIVE_WIN' and changed['night_round']==6
    assert not changed['progress']['storm_event'] and changed['progress']['spirits']>=10
    assert decisions.answers[:index]==export['answers'][:index]
    assert decisions.answers[index]['request']==export['answers'][index]['request']
    store=PlayStore(tmp_path/'branch.sqlite3');original=store.restore(export)
    preserved=store.export(original['id'])
    paused=store.restore({**export,'answers':export['answers'][:index]})
    assert fingerprint(paused['request'])==fingerprint(request)
    alternate=store.restore({**export,'answers':decisions.answers})
    assert alternate['state_hash']==changed['state_hash']
    assert store.restore(store.export(alternate['id']))['state_hash']==changed['state_hash']
    assert store.export(original['id'])==preserved
