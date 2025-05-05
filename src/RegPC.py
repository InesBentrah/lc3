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

        cond_jsrr =  self.IR[14] & ~self.IR[15] & ~self.IR[11]
        cond_jsr  =  self.IR[14] & ~self.IR[15] &  self.IR[11]
        is_jmp    =  self.IR[15] & self.IR[14] & ~cond_jsr
        is_ret    =  self.IR[15] & self.IR[14] & self.IR[8] & self.IR[7] & self.IR[6]
        is_br     = ~self.IR[15] & ~self.IR[14] & ~self.IR[13] & ~self.IR[12]

        # PC+1 combinatoire
        m.d.comb += self.regR7.eq(self.PC + 1)

        # write_reg7 (JSR / JSRR)
        m.d.comb += self.write_reg7.eq(self.Exec & self.JumpInstr & (cond_jsrr | cond_jsr))

        with m.If(self.Exec & self.JumpInstr):
            # RET
            with m.If(is_ret):
                m.d.comb += self.next_PC.eq(self.regR7)
            # JMP
            with m.Elif(is_jmp):
                m.d.comb += self.next_PC.eq(self.sr1)
            # JSRR
            with m.Elif(cond_jsrr):
                m.d.comb += self.next_PC.eq(self.sr1)
            # JSR
            with m.Elif(cond_jsr):
                m.d.comb += self.next_PC.eq(self.PC + 1 + self.IR[0:11].as_signed())
            # BR
            with m.Elif(is_br & ((self.IR[9:12] & ~self.nzp) == 0)):
                m.d.comb += self.next_PC.eq(self.PC + 1 + self.IR[0:9].as_signed())
            with m.Else():
                m.d.comb += self.next_PC.eq(self.PC + 1)

        # pas de saut mais Execute => PC+1
        with m.Elif(self.Exec):
            m.d.comb += self.next_PC.eq(self.PC + 1)
        # sinon PC reste
        with m.Else():
            m.d.comb += self.next_PC.eq(self.PC)

        m.d.sync += self.PC.eq(self.next_PC)

        return m
