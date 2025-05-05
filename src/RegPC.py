from nmigen import *

class RegPC(Elaboratable):
    def __init__(self, IR, nzp):
        self.condition   = Signal()      # NZP
        self.nzp = nzp
        self.JumpInstr   = Signal()      # saut
        self.Exec        = Signal()      # phase Execute

        self.sr1         = Signal(16)    # BaseR
        self.IR          = IR            # instruction courante
        self.PC          = Signal(16)

        self.regR7       = Signal(16)    # PC+1 pour R7
        self.write_reg7  = Signal()      # écriture R7
        self.next_PC     = Signal(16)    # PC suivant

    def elaborate(self, platform):
        m = Module()

        clk_exec = ClockDomain("execute", clk_edge="neg")
        m.domains += clk_exec
        m.d.comb += ClockSignal("execute").eq(self.Exec)

        with m.If(self.JumpInstr &  (  self.IR[15] | self.IR[14]  | self.condition )  ):
            
            #JMP, RET ou JSRR utiliser PC <-BaseR
            with m.If(  self.IR[14]   &  ~(self.IR[11]) ):
                m.d.execute+=self.PC.eq(self.sr1) # JMP et RET
            
            #JSR off 11 : PC <- PC+offset11
            with m.Elif( self.IR[14] & self.IR[11]  ):
                offset11 = Signal(signed(16))
                m.d.comb += offset11.eq(self.IR[0:11].as_signed())
                m.d.execute += self.PC.eq(self.PC + 1 + offset11)    

            #BR off 9 : PC <- PC+offset9
            with m.Else():
                m.d.execute+=self.PC.eq(self.PC+1 +(self.IR[0:9].as_signed()) ) 
        with m.Else():
            m.d.execute+=self.PC.eq(self.PC +1)


        return m
