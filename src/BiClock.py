from nmigen import *
from nmigen.back.pysim import *

from DecodeIR import DecodeIR

'''
    BiClock est une classe qui simule un circuit logique de gestion de l'horloge d'un processeur, afin de de créer des cycles pour chaques opération.
'''

class BiClock(Elaboratable):
    def __init__(self):
        '''
            Constructeur de BiClock.
            fetch : Signal qui nous signalera que l'on doit à partir de la RAM
            execute : Signal qui nous signalera l'execution d'une instruction
            regClock: Signal qui nous signalera la gestion des instructions
        '''
        self.fetch = Signal()
        self.execute = Signal()
        self.regClock = Signal()
    
        

    def elaborate(self, platform):
        '''
            Mise en place de la logique de BiClock
        '''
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
