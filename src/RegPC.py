from nmigen import *
from nmigen.back.pysim import *

class RegPC(Elaboratable):
    def __init__(self, IR, regR7):
        self.condition=Signal()
        self.JumpInstr=Signal()
        self.Exec=Signal()
        
        self.sr1=Signal(unsigned(16))
        self.IR=IR
        self.PC=Signal(unsigned(16))
        #self.regR7 = regR7
    
    def elaborate(self,platform):
        
        m=Module()
        
        clock=ClockDomain(name="execute",clk_edge="neg")
        
        m.domains+=clock
        
        m.d.comb+=ClockSignal("execute").eq(self.Exec)
        
        ret_addr = Signal(16)
        m.d.comb += ret_addr.eq(self.PC + 1)

        with m.If(self.JumpInstr &  (  self.IR[15] | self.IR[14]  | self.condition )  ):
            
            #JMP, RET ou JSRR utiliser PC <-BaseR
            with m.If(  self.IR[14]   &  ~(self.IR[11]) ):
                #with m.If(self.IR[15]) :
                    #m.d.execute += self.regR7.eq(ret_addr) # JSRR
                m.d.execute+=self.PC.eq(self.sr1) # JMP et RET
            
            #JSR off 11 : PC <- PC+offset11
            with m.Elif( self.IR[14] & self.IR[11]  ):
                # sauvegarde PC+1 dans R7
                #m.d.execute += self.regR7.eq(ret_addr)
                # signe étendu sur 16 bits
                offset11 = Signal(signed(16))
                m.d.comb += offset11.eq(self.IR[0:11].as_signed())
                m.d.execute += self.PC.eq(self.PC + 1 + offset11)    

            #BR off 9 : PC <- PC+offset9
            with m.Else():
                m.d.execute+=self.PC.eq(self.PC+1 +(self.IR[0:9].as_signed()) ) 
                
            
            
        with m.Else():
            m.d.execute+=self.PC.eq(self.PC +1)
        
        return m
    

            
            
        
        
        
        
        
    