"""Infinity's printed final phase, one-use recovery and actual exile pressure."""
import copy
import pytest
from tuck_in_terrors_sim.catalog import Catalog
from tuck_in_terrors_sim.engine import Game,Action
from tuck_in_terrors_sim.experiments import summarize
from test_card_examples import Table,put,cast


def scripted_infinity(seed,primary=False,answers=None):
    from tuck_in_terrors_sim.play import HumanGame,Decisions,NeedDecision,ENGINE_HASH,ADAPTER_HASH
    from tuck_in_terrors_sim.catalog import RULES_VERSION
    from test_loop_opening import PublicMenuDecisions
    class Bookmarks(PublicMenuDecisions):
        def __init__(self):super().__init__();self.bookmarks=[]
        def ask(self,g,*args,**kwargs):
            try:return Decisions.ask(self,g,*args,**kwargs)
            except NeedDecision as pending:
                r=pending.view['request'];kind=None
                stitch_ids=[o['id'] for o in r['options'] if o.get('action',{}).get('kind')=='last_stitch']
                if stitch_ids:kind='last_stitch'
                elif r['kind']=='card' and g.phase=='BEGIN' and 'to exile' in r['prompt']:kind='creep_exile'
                if kind:self.bookmarks.append({'index':self.cursor,'kind':kind,'token':r['token'],
                    'round':g.round,'deadline':g.infinity_deadline(),'stitch_options':stitch_ids})
                answer=None
                if primary and r['kind']=='action':
                    def score(option):
                        a=option['action'];a=Action(a['kind'],a['card'],a['effect'],a['free'],tuple(tuple(p) for p in a['payment']))
                        value=g.action_score(a);piece=g.pieces.get(a.card)
                        typ=g.definition(piece)['card_type'] if piece else None
                        if a.kind in ('play','free_toy','flashback','last_stitch'):
                            if typ=='RITUAL' and len(g.pieces_in('IN_PLAY','RITUAL'))<2:value+=35
                            if typ=='TOY' and len(g.pieces_in('IN_PLAY','TOY'))<3:value+=35
                        if any(k=='sacrifice' and g.definition(g.pieces[uid])['card_type']=='TOY' for k,uid in a.payment):value-=120
                        return value
                    answer=max(r['options'],key=score)['id']
                elif primary and r['kind']=='card':
                    if 'to sacrifice' in r['prompt'] and any(o['id']=='none' for o in r['options']):answer='none'
                    if 'to exile' in r['prompt'] or g.phase=='SETUP':
                        bear=next((o for o in r['options'] if o.get('card',{}).get('card_id')=='TCTOY006'),None)
                        if bear:answer=bear['id']
                    if 'discard to play' in r['prompt'] and len(g.pieces_in('IN_PLAY','TOY'))<3:
                        caller=next((o for o in r['options'] if o.get('card',{}).get('card_id')=='TCTOY003'),None)
                        if caller:answer=caller['id']
                if answer is not None:
                    self.answers.append({'request':r['token'],'answer':answer,'label':next(o['label'] for o in r['options'] if o['id']==answer)})
                    return Decisions.ask(self,g,*args,**kwargs)
                return super().ask(g,*args,**kwargs)
    cat=Catalog.load();decisions=Bookmarks();decisions.answers=copy.deepcopy(answers or [])
    game=HumanGame(cat,'OBJ07',seed,decisions);result=game.run()
    manifest={'schema_version':1,'rules_version':RULES_VERSION,'engine_hash':ENGINE_HASH,'adapter_hash':ADAPTER_HASH,
              'objective':cat.objective_id('OBJ07'),'seed':seed,'content_hash':cat.hash,
              'catalog':{'cards':cat.cards,'objectives':cat.objectives}}
    bookmarks=[b for b in decisions.bookmarks if b['kind']!='last_stitch' or decisions.answers[b['index']]['answer'] in b['stitch_options']]
    return game,result,{'manifest':manifest,'answers':decisions.answers,'revisions':[],'feedback':''},bookmarks


def final_position():
    g=Table('OBJ07');g.turn=g.round=7
    # Declared controlled position: move the deck to discard through real zone
    # changes, without setting goal counters or fabricating a final result.
    for p in list(g.pieces_in('DECK')):g.move(p,'DISCARD')
    assert g.infinity_exhausted_round==7 and g.infinity_deadline()==10
    g.memory=2
    return g


def test_offer_comes_from_a_visible_group_and_memory_starts_in_hand():
    class Observe(Game):
        def choose(self,candidates,purpose='value',optional=False,context=None):
            if purpose=='first_memory':
                self.offered=[p.uid for p in candidates]
                self.group=list(self.zones['DECK'][:3])
                assert candidates and {p.uid for p in candidates}<={*self.group}
            return super().choose(candidates,purpose,optional,context)
    g=Observe(Catalog.load(),'OBJ07','tactical_ai',133004)
    assert g.fm_in('HAND') and len(g.zones['HAND'])==5 and not g.pieces_in('IN_PLAY')
    assert g.first_memory in g.offered and len(g.offered)<=3
    assert g.infinity_deadline() is None and not g.infinity_stitch_used


def test_all_nontoy_groups_are_skipped_and_missing_toys_fail_finitely():
    cat=Catalog.load();cards=copy.deepcopy(cat.cards)
    for c in cards:
        if c['card_type']=='TOY':c['quantity_in_deck']=0
    from tuck_in_terrors_sim.engine import EngineError
    with pytest.raises(EngineError,match='requires a Toy'):
        Game(Catalog(cards,cat.objectives),'OBJ07')


def test_human_memory_choice_reveals_the_authorized_group_not_the_rest_of_deck():
    from test_play import state as human_state
    g,recorder=human_state(lambda request:request['options'][0]['id'])
    g.number=7;g.objective=g.catalog.objective_by_id[g.catalog.objective_id('OBJ07')]
    group=[next(p for p in g.pieces_in('DECK') if p.card_id==cid) for cid in ['TCTOY001','TCSPL001','TCTOY002']]
    ids=[p.uid for p in group];g.zones['DECK']=ids+[uid for uid in g.zones['DECK'] if uid not in ids]
    chosen=g.choose([group[0],group[2]],'first_memory')
    assert chosen==group[0] and [p['uid'] for p in recorder.requests[-1]['revealed']]==ids
    assert len(recorder.requests[-1]['options'])==2


def test_first_exhaustion_arms_once_and_refilling_does_not_restart_it():
    g=final_position();p=g.pieces_in('DISCARD')[0]
    g.move(p,'DECK_TOP');g.turn=g.round=9;g.draw(1)
    assert g.infinity_exhausted_round==7 and g.infinity_deadline()==10
    state=g.snapshot()['infinity_endgame']
    assert state=={'exhausted_round':7,'deadline_round':10,'last_stitch_used':False}


def test_deadline_is_a_valid_printed_loss_and_is_counted_as_a_loss():
    g=final_position();g.turn=g.round=9;g.end_turn();assert not g.outcome
    g.turn=g.round=10;g.end_turn();r=g.result()
    assert r['valid'] and r['win_status']=='LOSS_UNRAVELLED'
    s=summarize([r]);assert s['losses']==1 and s['invalid_games']==0 and s['wins']==0


def test_refilled_deck_still_has_the_same_ending():
    g=final_position();g.move(g.pieces_in('DISCARD')[0],'DECK_TOP')
    g.turn=g.round=10;g.end_turn();assert g.outcome=='LOSS_UNRAVELLED'


def test_earned_extra_turns_finish_before_the_deadline_closes():
    g=final_position();g.turn=g.round=10;g.extra_turns=1;g.end_turn();assert not g.outcome
    g.extra_turns-=1;g.begin_turn(extra=True);assert g.round==10
    g.end_turn();assert g.outcome=='LOSS_UNRAVELLED'


def test_primary_win_takes_priority_on_the_final_round():
    g=final_position();g.turn=g.round=10
    # Return declared available permanents using real zone movements.
    for cid in ['TCTOY001','TCTOY002','TCTOY007','TCRIT001','TCRIT007']:
        p=next(p for p in g.pieces_in('DISCARD') if p.card_id==cid);g.move(p,'IN_PLAY')
    g.end_turn();assert g.outcome=='PRIMARY_WIN'


@pytest.mark.parametrize('cid',['TCTOY007','TCRIT007'])
def test_last_stitch_pays_memory_returns_to_hand_and_is_used_once(cid):
    g=final_position();p=next(p for p in g.pieces_in('DISCARD') if p.card_id==cid)
    before=(g.progress['reanimations_total'],g.progress['fm_reanimated'],g.storm,g.free_toy_used)
    action=Action('last_stitch',p.uid);assert action in g.legal_actions();g.apply(action)
    assert p.zone=='HAND' and g.memory==0 and g.infinity_stitch_used
    assert (g.progress['reanimations_total'],g.progress['fm_reanimated'],g.storm,g.free_toy_used)==before
    g.memory=20;assert not any(a.kind=='last_stitch' for a in g.legal_actions())
    assert g.snapshot()['infinity_endgame']['last_stitch_used']


@pytest.mark.parametrize('block',['not_empty_yet','not_enough_memory','spell','exiled','used','other_scenario'])
def test_last_stitch_rejects_unavailable_targets_without_mutation(block):
    g=final_position();p=next(p for p in g.pieces_in('DISCARD') if p.card_id=='TCTOY007')
    if block=='not_empty_yet':g.infinity_exhausted_round=None
    if block=='not_enough_memory':g.memory=1
    if block=='spell':p=next(p for p in g.pieces_in('DISCARD') if p.card_id=='TCSPL001')
    if block=='exiled':g.move(p,'EXILE')
    if block=='used':g.infinity_stitch_used=True
    if block=='other_scenario':g.number=4
    before=g.snapshot();action=Action('last_stitch',p.uid)
    assert action not in g.legal_actions()
    with pytest.raises(ValueError,match='not legal'):g.apply(action)
    assert g.snapshot()==before


def test_last_stitch_does_not_play_the_recovered_card_for_free():
    g=final_position();p=next(p for p in g.pieces_in('DISCARD') if p.card_id=='TCTOY007')
    g.apply(Action('last_stitch',p.uid));g.mana=0;g.free_toy_used=True
    assert not any(a.card==p.uid for a in g.legal_actions())
    g.free_toy_used=False;g.apply(next(a for a in g.legal_actions() if a.card==p.uid and a.kind=='free_toy'))
    assert p.zone=='IN_PLAY' and g.free_toy_used and g.progress['reanimations_total']==0


def test_late_creep_exiles_a_toy_not_a_ritual_and_gives_no_sacrifice_credit():
    g=Table('OBJ07');g.turn=g.round=6;toy=put(g,'TCTOY007','IN_PLAY');ritual=put(g,'TCRIT007','IN_PLAY')
    deck=len(g.zones['DECK']);g.creep()
    assert toy.zone=='EXILE' and ritual.zone=='IN_PLAY' and len(g.zones['DECK'])==deck-2
    assert g.progress['sacrifices']==0


def test_protection_and_skipped_creep_keep_their_printed_meaning():
    g=Table('OBJ07');g.turn=g.round=6;bear=put(g,'TCTOY006','IN_PLAY')
    g.creep();assert bear.zone=='IN_PLAY' and g.memory==1
    g.creep_skips=1;deck=len(g.zones['DECK']);g.creep()
    assert bear.zone=='IN_PLAY' and len(g.zones['DECK'])==deck and g.memory==1


def test_low_software_budget_is_still_a_diagnostic_not_unravelling():
    r=Game(Catalog.load(),'OBJ07','scoring_ai',133004,max_turns=1).run()
    assert not r['valid'] and r['win_status']=='BUDGET_TURNS'


@pytest.mark.parametrize('seed,primary,outcome',[(133000,True,'PRIMARY_WIN'),(133003,False,'ALTERNATIVE_WIN'),(133011,False,'LOSS_UNRAVELLED')])
def test_current_normal_night_exports_and_restores_its_actual_ending(tmp_path,seed,primary,outcome):
    from tuck_in_terrors_sim.play import PlayStore
    _,r,export,_=scripted_infinity(seed,primary=primary)
    store=PlayStore(tmp_path/'play.sqlite3');view=store.restore(export)
    assert view['valid'] and view['outcome']==outcome and view['state_hash']==r['state_hash']
    assert store.restore(store.export(view['id']))['state_hash']==r['state_hash']
    if outcome=='LOSS_UNRAVELLED':assert 'unravelled' in view['ending']


def test_last_stitch_undo_and_cold_resume_restore_the_unused_recovery(tmp_path):
    from tuck_in_terrors_sim.play import PlayStore
    _,r,export,bookmarks=scripted_infinity(133000,primary=True)
    b=next(b for b in bookmarks if b['kind']=='last_stitch');index=b['index']
    store=PlayStore(tmp_path/'play.sqlite3');before=store.restore({**export,'answers':export['answers'][:index]})
    assert PlayStore(store.path).get(before['id'])['request']==before['request']
    chosen=export['answers'][index];after=store.answer(before['id'],chosen['request'],chosen['answer'])
    assert after['endgame']['last_stitch_used'] and after['memory']==before['memory']-2
    back=store.undo(before['id'],after['request']['token'])
    assert back['request']==before['request'] and not back['endgame']['last_stitch_used']
    assert back['memory']==before['memory']


def test_in_memory_http_labels_unravelling_as_an_actual_game_ending(tmp_path):
    from types import SimpleNamespace
    from tuck_in_terrors_sim.play import PlayStore
    from tuck_in_terrors_sim.experiments import ExperimentStore
    from test_play import http
    cat=Catalog.load();store=PlayStore(tmp_path/'db',cat);_,_,export,_=scripted_infinity(133011)
    end=store.restore(export)
    server=SimpleNamespace(server_port=8765,store=ExperimentStore(store.path),catalog=cat,play_store=store)
    status,body=http(server,'/api/play/'+end['id'])
    assert status==200 and body['valid'] and body['outcome']=='LOSS_UNRAVELLED'
    assert 'unravelled' in body['ending'] and body['endgame']['deadline_round']==19


@pytest.mark.parametrize('key,value',[('empty_deck_final_rounds',0),('empty_deck_final_rounds',True),('last_stitch_memory_cost',0),('last_stitch_memory_cost',False)])
def test_endgame_parameters_are_positive_integers(key,value):
    cat=Catalog.load();objectives=copy.deepcopy(cat.objectives)
    next(o for o in objectives if o['objective_id'].startswith('OBJ07'))['setup_instructions']['params'][key]=value
    with pytest.raises(ValueError,match=key):Catalog(cat.cards,objectives)
