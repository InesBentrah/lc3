from nmigen import *
from nmigen.build import Platform
            
class ThingBlock(Elaboratable):
    def __init__(self):
        pass
            
    def elaborate(self, platform: Platform) -> Module:
        m = Module()
        y=Signal()
        x=Signal()
        #Ajout d'instruction dans la domaine combinatoire 
        m.d.comb+=x.eq(1)
            
        #Ajout d'instruction dans la domaine synchrone
        m.d.sync+=y.eq(1)
        return m