from nmigen import *
from nmigen.back.pysim import *

from DecodeIR import DecodeIR

'''
    TriClock est une classe qui simule un circuit logique de gestion de l'horloge d'un processeur, afin de de créer des cycles pour chaques opération.
'''

class TriClock(Elaboratable):
    def __init__(self):
        '''
            Constructeur de BiClock.
            fetch : Signal qui nous signalera que l'on doit à partir de la RAM
            execute : Signal qui nous signalera l'execution d'une instruction
            decode : Signal qui nous signalera le decode d'une instruction
            regClock: Signal qui nous signalera la gestion des instructions
        '''
        self.fetch = Signal()
        self.execute = Signal()
        self.AGEX=Signal()
        self.regClock = Signal(unsigned(2))
    
        

    def elaborate(self, platform):
        '''
            Mise en place de la logique de BiClock
        '''
        m = Module()
        sync=ClockDomain(name="sync",clk_edge="neg")
        m.domains+=sync

        # Diviser l'horloge en deux phases (fetch et execute)
        with m.If(self.regClock==2):
            m.d.sync+=self.regClock.eq(0)
        with m.Else():
            m.d.sync += self.regClock.eq(self.regClock+1)
        # Première horloge : envoie le signal pour récupérer la prochaine instruction
        m.d.comb += self.fetch.eq(~(self.regClock[0]) & ~(self.regClock[1]) & ClockSignal("sync"))
        m.d.comb += self.AGEX.eq(self.regClock[0] & ~(self.regClock[1]) & ClockSignal("sync"))
        
        # Deuxième horloge : envoie le signal pour exécuter l'instruction
        m.d.comb += self.execute.eq(~(self.regClock[0]) & self.regClock[1] & ClockSignal("sync"))
        
        
        return m
