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
        
        
        #JSR opcode 0100
        
        with m.If( (~self.IR[15]) & self.IR[14] & (~self.IR[13]) & (~self.IR[12]) ):
            m.d.comb+=self.RegIn.eq(self.PC +1 )
        with m.Elif(self.IR[15] & self.IR[14] & self.IR[13] & (~self.IR[12])):
            m.d.comb+=self.RegIn.eq(self.PC + self.IR[0:9].as_unsigned() +1)
                
        with m.Elif(self.load):
            m.d.comb+=self.RegIn.eq(self.MemOut)
            
        with m.Else():
            m.d.comb+=self.RegIn.eq(self.ALUrest)
            
            
            
        
        
        return m
        
        
        