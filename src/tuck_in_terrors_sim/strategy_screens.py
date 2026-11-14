"""Small study-only repetitive-strategy probes over an arm's actual engine."""
from tuck_in_terrors_sim.engine import Game

PROFILES=('wait','prepare','protect')


class ScreenGame(Game):
    def __init__(self,*args,screen='wait',**kwargs):
        if screen not in PROFILES:raise ValueError('Unknown strategy screen.')
        self.screen=screen
        super().__init__(*args,**kwargs)

    def decide(self,actions):
        if self.screen!='wait':
            free=[a for a in actions if a.kind=='free_toy']
            if free:return max(free,key=lambda a:(self.screen=='protect' and self.pieces[a.card].card_id=='TCTOY006',self.card_value(self.pieces[a.card])))
        return next((a for a in actions if a.kind=='pass'),actions[0])

    def choose(self,candidates,purpose='value',optional=False,context=None):
        if self.screen=='protect':
            if purpose=='sacrifice' and optional:return None
            if purpose in ('first_memory','exile'):
                bear=next((p for p in candidates if p.card_id=='TCTOY006'),None)
                if bear:return bear
        return super().choose(candidates,purpose,optional,context)

    def yes(self,purpose='optional',context=None):
        if self.screen=='protect' and purpose=='YES_NO_PAY_COST':return False
        return super().yes(purpose,context)
