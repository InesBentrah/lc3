from nmigen import *
from nmigen.back.pysim import *




class WriteVal(Elaboratable) : 
    # Tout les registres seront sur 16 bits
    def __init__(self) :
        self.load=Signal()
        self.IR=Signal(unsigned(16))
        self.ALUrest=Signal(unsigned(16))
        self.MemOut=Signal(unsigned(16))
        self.PC=Signal(unsigned(16))
        
        self.RegIn=Signal(unsigned(16))
        
    
    def elaborate(self, platform) -> Module : 
        
        
        #pour le  moment c'est juste sortie de alu 
        
        m=Module()
        
        m.d.comb+=self.RegIn.eq(self.ALUrest)
        
        return m
        
        
        