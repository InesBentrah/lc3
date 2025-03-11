from nmigen import *
from nmigen.back.pysim import *

from DecodeIR import DecodeIR


class BiClock(Elaboratable):
    def __init__(self):
        
        # Signal pour récupérer l'instruction à partir de la RAM
        self.fetch = Signal()
        # Signal pour exécuter l'instruction
        self.execute = Signal()
        # Horloge pour la gestion des instructions
        self.regClock = Signal()
    
        

    def elaborate(self, platform):
        m = Module()

        # Création d'une horloge sur front descendant
        sync = ClockDomain("sync", clk_edge="neg")
        m.domains += sync

        # Diviser l'horloge en deux phases (fetch et execute)
        m.d.sync += self.regClock.eq(~self.regClock)

        # Première horloge : envoie le signal pour récupérer la prochaine instruction
        m.d.comb += self.fetch.eq(~self.regClock & ClockSignal("sync"))
        # Deuxième horloge : envoie le signal pour exécuter l'instruction
        m.d.comb += self.execute.eq(self.regClock & ClockSignal("sync"))
        
        
        return m
