from nmigen import *
from nmigen.back.pysim import *

class RegPC(Elaboratable):
    def __init__(self):
        self.condition=Signal()
        self.JumpInstr=Signal()
        self.Exec=Signal()
        
        self.sr1=Signal(unsigned(16))
        self.IR=Signal(unsigned(16))
        self.PC=Signal(unsigned(16))
        
        
        
        
        
    
    def elaborate(self,platform):
        
        m=Module()
        
        clock=ClockDomain(name="execute",clk_edge="neg")
        
        m.domains+=clock
        
        m.d.comb+=ClockSignal("execute").eq(self.Exec)
        
        
        
        
        
        with m.If(self.JumpInstr &  (  self.IR[15] | self.IR[14]  | self.condition )  ):
            #JMP ou JSRR utiliser PC <-BaseR
            with m.If(  self.IR[14]   &  ~(self.IR[11]) ):
                m.d.execute+=self.PC.eq(self.sr1)
            
            #JSR off 11 : PC <- PC+offset11
            with m.Elif( self.IR[14] & self.IR[11]  ):
                m.d.execute+=self.PC.eq(self.PC+1+ (self.IR[0:11].as_unsigned()))
            
            #BR off 9 : PC <- PC+offset9
            with m.Else():
                m.d.execute+=self.PC.eq(self.PC+1 +(self.IR[0:9].as_unsigned()) ) 
                
            
            
        with m.Else():
            m.d.execute+=self.PC.eq(self.PC +1)
        
        return m
            
            
            
            
            
            
        
        
        
        
        
    