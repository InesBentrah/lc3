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

    def elaborate(self, platform):
        m = Module()

        clk_exec = ClockDomain("execute", clk_edge="neg")
        m.domains += clk_exec
        m.d.comb += ClockSignal("execute").eq(self.Exec)

        with m.If(self.JumpInstr &  (  self.IR[15] | self.IR[14]  | self.condition )  ):
            
            #JMP, RET ou JSRR utiliser ou JUMP PC <-BaseR
            with m.If(  self.IR[14]   &  ~(self.IR[11]) ):
                m.d.execute+=self.PC.eq(self.sr1) 
            
            #JSR off 11 : PC <- PC+offset11
            with m.Elif( self.IR[14] & self.IR[11]  ):
                # sauvegarde PC+1 dans R7
                offset11 = Signal(signed(16))
                signe = self.IR[10]
                m.d.comb += offset11.eq(Cat(self.IR[0:11], Repl(signe, 5)))
                m.d.execute += self.PC.eq(self.PC + 1 + offset11)    

            #BR off 9 : PC <- PC+offset9
            with m.Else():
                offset9 = Signal(signed(16))
                signe = self.IR[8]
                m.d.comb += offset9.eq(Cat(self.IR[0:9], Repl(signe, 7)))
                m.d.execute+=self.PC.eq(self.PC + 1 + offset9) 
        with m.Else():
            m.d.execute+=self.PC.eq(self.PC +1)


        return m
