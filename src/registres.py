from nmigen import *

class Registres(Elaboratable):
    def __init__(self):
        # Contrôle écriture
        self.writeReg = Signal()
        self.dr_sr    = Signal(3)    # destination register index
        self.dataIn   = Signal(16)   # donnée à écrire

        # Ports de lecture
        self.sr1       = Signal(3)
        self.sr2       = Signal(3)
        self.memoutsr1 = Signal(16)
        self.memoutsr2 = Signal(16)
        self.memoutdr_sr = Signal(16)

        # Registres R0 à R7
        self.regR = Array([Signal(16, reset=0) for _ in range(8)])

        # Autres registres système (optionnel)
        self.psr = Signal(16)
        self.usp = Signal(16)
        self.ssp = Signal(16)
        self.next_IR = Signal(16)

    def elaborate(self, platform) -> Module:
        m = Module()

        # Écriture synchrone : seulement le registre sélectionné
        with m.If(self.writeReg):
            m.d.sync += self.regR[self.dr_sr].eq(self.dataIn)

        # Lecture combinatoire via indexation dynamique
        m.d.comb += [
            self.memoutsr1.eq(self.regR[self.sr1]),
            self.memoutsr2.eq(self.regR[self.sr2]),
            self.memoutdr_sr.eq(self.regR[self.dr_sr]),
        ]

        return m
