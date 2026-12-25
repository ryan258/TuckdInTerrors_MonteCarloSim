"""Loop's visible-hand opening and ordinary complete-route demonstrations.

The scripted public-menu driver is a fixture, not a human or an optimal player.
It ranks offered public options only; it supplies no deck/RNG forecast.
"""
import copy
import json
import pytest
from fixture_catalogs import legacy_loop_catalog
from tuck_in_terrors_sim.catalog import Catalog,RULES_VERSION
from tuck_in_terrors_sim.engine import Game,Action,EngineError
from tuck_in_terrors_sim.play import HumanGame,Decisions,NeedDecision,PlayStore,ENGINE_HASH,ADAPTER_HASH
from test_card_examples import Table,put


class ObserveOpening(Game):
    def choose(self,candidates,purpose='value',optional=False,context=None):
        if purpose=='first_memory':
            self.offered=[p.uid for p in candidates]
            self.hand_at_choice=[p.uid for p in self.pieces_in('HAND')]
            self.hand_cards=[p.card_id for p in self.pieces_in('HAND')]
            assert {p.uid for p in candidates}=={p.uid for p in self.pieces_in('HAND','TOY')}
        return super().choose(candidates,purpose,optional,context)


@pytest.mark.parametrize('seed',[0,8,12,98000])
def test_opening_choices_are_from_the_visible_hand_and_setup_recovers_memory(seed):
    g=ObserveOpening(Catalog.load(),'OBJ04','scoring_ai',seed)
    assert g.first_memory in g.offered and set(g.offered)<=set(g.hand_at_choice)
    assert [p.card_id for p in g.pieces_in('IN_PLAY')]==['TCRIT004']
    assert len(g.zones['HAND'])==6 and g.memory==1 and g.fm_in('HAND')
    assert g.progress['returned']=={g.pieces[g.first_memory].card_id}
    assert g.progress['game_loops']=={} and not g.outcome
    assert g.objective['nightfall_turn']==6
    g.assert_invariants()


def test_all_spell_hand_is_kept_and_only_the_first_toy_is_found():
    class SpellOpening(ObserveOpening):
        def _setup(self):
            calls=0
            def arrange(deck):
                nonlocal calls
                calls+=1
                if calls!=1:return
                remaining=list(deck);prefix=[]
                for cid in ['TCSPL001','TCSPL002','TCSPL004','TCSPL006','TCSPL007','TCSPL009','TCTOY002']:
                    uid=next(uid for uid in remaining if self.pieces[uid].card_id==cid)
                    prefix.append(uid);remaining.remove(uid)
                deck[:]=prefix+remaining
            self.rng.shuffle=arrange
            super()._setup()
    g=SpellOpening(Catalog.load(),'OBJ04','scoring_ai',0)
    assert len(g.offered)==1 and g.pieces[g.first_memory].card_id=='TCTOY002'
    assert set(g.hand_cards)=={'TCSPL001','TCSPL002','TCSPL004','TCSPL006','TCSPL007','TCTOY002'}
    assert {p.card_id for p in g.pieces_in('HAND')}==set(g.hand_cards)
    assert g.memory==1 and len(g.zones['HAND'])==6
    g.assert_invariants()


def test_no_available_toy_fails_finitely_instead_of_redrawing_forever():
    source=Catalog.load();cards=copy.deepcopy(source.cards)
    for card in cards:
        if card['card_type']=='TOY':card['quantity_in_deck']=0
    with pytest.raises(EngineError,match='available Toy'):Game(Catalog(cards,source.objectives),'OBJ04',seed=0)


def test_original_opening_remains_an_explicit_supported_legacy_catalog():
    cat=legacy_loop_catalog();g=Game(cat,'OBJ04','tactical_ai',0)
    assert cat.hash=='4a8e4f9bf3f0ef01537ce0ad06ba0845de35263ae43ed151271903e7e1a10f96'
    assert [p.card_id for p in g.pieces_in('IN_PLAY')]==['TCRIT001']
    assert any(p.card_id=='TCTOY005' for p in g.pieces_in('HAND'))
    result=g.run();assert result['win_status']=='PRIMARY_WIN' and result['night_round']==3


def test_alternative_counts_distinct_hand_returns_not_reanimations():
    g=Table('OBJ04');toys=[put(g,cid,'DISCARD') for cid in ['TCTOY007','TCTOY008','TCTOY009']]
    for p in toys:g.move(p,'IN_PLAY')
    g.check_win();assert not g.outcome and len(g.progress['reanimated'])==3
    for i,p in enumerate(toys):
        g.move(p,'DISCARD');g.move(p,'HAND');g.check_win()
        if i<2:assert not g.outcome
    assert g.outcome=='ALTERNATIVE_WIN' and len(g.progress['returned'])==3


class PublicMenuDecisions(Decisions):
    def __init__(self,skip_first_turn=False,skip_turn=None):
        super().__init__([]);self.skip_turn=1 if skip_first_turn else skip_turn

    def ask(self,g,*args,**kwargs):
        try:return super().ask(g,*args,**kwargs)
        except NeedDecision as pending:
            r=pending.view['request'];options=r['options'];kind=r['kind']
            if r['limits']:answer=str(r['limits']['max'])
            elif kind=='action':
                if self.skip_turn is not None and g.turn==self.skip_turn:
                    answer=next(o['id'] for o in options if o['action']['kind']=='pass')
                else:
                    def score(o):
                        a=o['action'];a=Action(a['kind'],a['card'],a['effect'],a['free'],tuple(tuple(v) for v in a['payment']))
                        return g.action_score(a)
                    answer=max(options,key=score)['id']
            elif kind=='yes_no':answer='yes'
            elif kind in ('card','look'):
                offered=[o for o in options if o.get('card') and not o['card'].get('hidden')]
                low=any(s in r['prompt'].lower() for s in ['to sacrifice','to discard','to exile'])
                answer=(min if low else max)(offered,key=lambda o:g.card_value(g.pieces[int(o['id'])]))['id'] if offered else options[0]['id']
            elif kind=='browse':answer='keep'
            else:answer=options[0]['id']
            self.answers.append({'request':r['token'],'answer':answer,'label':next((o['label'] for o in options if o['id']==answer),answer)})
            return super().ask(g,*args,**kwargs)


def save_manifest(cat,objective,seed):
    return {'schema_version':1,'rules_version':RULES_VERSION,'engine_hash':ENGINE_HASH,'adapter_hash':ADAPTER_HASH,
            'objective':cat.objective_id(objective),'seed':seed,'content_hash':cat.hash,
            'catalog':{'cards':cat.cards,'objectives':cat.objectives}}


def scripted_night(seed,skip_first_turn=False,skip_turn=None):
    cat=Catalog.load();decisions=PublicMenuDecisions(skip_first_turn,skip_turn)
    game=HumanGame(cat,'OBJ04',seed,decisions);result=game.run()
    manifest=save_manifest(cat,'OBJ04',seed)
    return game,result,{'manifest':manifest,'answers':decisions.answers,'revisions':[],'feedback':''}


@pytest.mark.parametrize('seed,outcome',[(98005,'ALTERNATIVE_WIN'),(98003,'PRIMARY_WIN')])
def test_both_routes_complete_from_normal_setup_through_saved_human_choices(tmp_path,seed,outcome):
    game,result,export=scripted_night(seed)
    assert result['valid'] and result['win_status']==outcome
    store=PlayStore(tmp_path/'play.sqlite3');view=store.restore(export)
    assert view['outcome']==outcome and view['state_hash']==result['state_hash']
    if outcome=='ALTERNATIVE_WIN':assert len(view['progress']['returned'])==3
    else:assert max(view['progress']['game_loops'].values())>=3


def test_one_early_missed_turn_can_still_recover_before_nightfall():
    _,normal,_=scripted_night(98007)
    _,delayed,_=scripted_night(98007,skip_turn=2)
    assert normal['win_status']==delayed['win_status']=='PRIMARY_WIN'
    assert normal['night_round']==3 and delayed['night_round']==4


@pytest.mark.parametrize('seed',[0,98000])
def test_current_opening_in_http_keeps_its_instruction_and_can_resume(tmp_path,seed):
    from types import SimpleNamespace
    from tuck_in_terrors_sim.experiments import ExperimentStore
    from test_play import http
    cat=Catalog.load();experiments=ExperimentStore(tmp_path/'db.sqlite3')
    server=SimpleNamespace(server_port=8765,store=experiments,catalog=cat,play_store=PlayStore(experiments.path,cat))
    status,view=http(server,'/api/play',{'objective':'OBJ04','seed':seed});assert status==201
    assert 'visible hand' in view['memory_setup']
    if view['phase']=='SETUP':
        request=view['request'];assert request['kind']=='card'
        hand={p['uid'] for p in view['zones']['HAND']}
        assert {int(o['id']) for o in request['options']}<=hand
        status,view=http(server,f"/api/play/{view['id']}/answer",{'token':request['token'],'answer':request['options'][0]['id']});assert status==200
    # The first main-phase request follows the normal first-turn draw: setup six + one.
    assert view['turn']==1 and len(view['zones']['HAND'])==7 and view['memory']==1
    reopened=PlayStore(experiments.path,cat).get(view['id'])
    assert json.loads(json.dumps(reopened['request']))==view['request'] and reopened['zones']==view['zones']


def test_visible_recovery_badges_follow_design_and_physical_card():
    from test_play import state,put as human_put
    g,_=state(lambda q:'no');cow=human_put(g,'TCTOY001','DISCARD');other=human_put(g,'TCTOY001','HAND')
    g.move(cow,'HAND');g.move(cow,'IN_PLAY');g.move(cow,'HAND');g.move(cow,'IN_PLAY')
    a,b=g.visible_card(cow),g.visible_card(other)
    assert a['hand_recovery_counted'] and b['hand_recovery_counted']
    assert a['loop_returns']==1 and b['loop_returns']==0
    g._raw_move(cow,'EXILE');cow.face_down=True
    hidden=g.visible_card(cow);assert 'hand_recovery_counted' not in hidden and 'loop_returns' not in hidden


def return_finish_position():
    from test_simulation_revision import fixture,put as place
    g=fixture('OBJ04');g.first_memory=None;g.progress['returned'].clear();g.awaiting_reentry.clear()
    a=place(g,'TCTOY001','DISCARD');b=place(g,'TCTOY002','DISCARD')
    g.move(a,'HAND');g.move(b,'HAND')
    fresh=place(g,'TCTOY007','DISCARD');place(g,'TCRIT001','DISCARD')
    wisp=place(g,'TCSPL004','HAND');g.mana=2;g.creep_happened=True
    return g,a,fresh,wisp


def test_tactical_takes_an_immediate_fresh_hand_return_win_through_wisp():
    g,old,fresh,wisp=return_finish_position()
    action=g.decide(g.legal_actions());assert action.card==wisp.uid
    g.apply(action)
    assert g.outcome=='ALTERNATIVE_WIN' and fresh.card_id in g.progress['returned']


def test_tactical_keeps_a_known_immediate_primary_replay_before_alternative():
    g,toy,fresh,wisp=return_finish_position()
    g.move(toy,'IN_PLAY')
    for _ in range(2):g.move(toy,'DISCARD');g.move(toy,'IN_PLAY')
    g.move(toy,'DISCARD')
    assert g.progress['game_loops'][toy.uid]==2 and toy.uid in g.awaiting_reentry
    g.apply(g.decide(g.legal_actions()))
    assert g.outcome=='PRIMARY_WIN' and len(g.progress['returned'])==2


def test_tactical_return_cue_does_not_forecast_a_free_play_before_creep():
    g,toy,fresh,wisp=return_finish_position();g._raw_move(fresh,'DECK');g.creep_happened=False;g.free_toy_used=True
    g.move(toy,'IN_PLAY')
    for _ in range(2):g.move(toy,'DISCARD');g.move(toy,'IN_PLAY')
    g.move(toy,'DISCARD');actions=g.legal_actions();a=next(a for a in actions if a.kind=='play' and a.card==wisp.uid)
    assert g.tactical_score(a,actions)==g.tactical_score_v2(a,actions)
