from nmigen import *
from nmigen.back.pysim import *

class Registres(Elaboratable) : 
    # Tout les registres seront sur 16 bits
    def __init__(self) :
        
        self.writeReg=Signal()
        self.sr1=Signal(unsigned(3))
        self.sr2=Signal(unsigned(3))
        self.dr_sr=Signal(unsigned(3))
        self.regR = [ Signal(16) for _ in range(8) ] # Registres R0 à R7
        
        #self.pc = Signal(16) # Registre PC
        #self.ir = Signal(16) # Registre IR
        self.psr = Signal(16) # Registre PSR
        self.usp = Signal(16) # Registre USP
        self.ssp = Signal(16) # Registre SSP
        #self.fetch_instruction = Signal() # Permettera de valider le changement d'instruction
        self.next_IR = Signal(16)
    
    def elaborate(self, platform) -> Module : 
        m = Module()
        
        with m.If(writeReg)
        """
        m.d.sync += [ self.pc.eq(0), self.ir.eq(0), self.psr.eq(0), self.usp.eq(0), self.ssp.eq(0) ]
        m.d.comb += [ self.regR[i].eq(0) for i in range(6) ]
        
        
        with m.If(self.fetch_instruction) : 
            m.d.sync += self.ir.eq(self.next_IR)

        
        """

        

        return m
