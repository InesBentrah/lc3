from nmigen import *
from nmigen.back.pysim import *

'''
    NZP est une classe simulant un circuit logique permettant de définir les drapeaux négatif, zer ou positif.
'''

class nzp(Elaboratable) :
    '''
    Constructeur de nzp.

    res : Signal sur 16 bits contenant le résultat du calcul courant
    IR : Signal sur 16 bits qui contient l'instruction courante
    nzp : Signal sur 3 bits contenant les drapeaux évalués
    condition : Signal qui indiquera si au moins un flag est vrai
    '''
    def __init__(self) : 
        self.res = Signal(unsigned(16))
        self.IR = Signal(unsigned(16))
        self.nzp = Signal(unsigned(3))
        self.writeReg=Signal()
        self.condition = Signal()

    def elaborate(self, platform) : 
        m = Module()
        m.domains+= ClockDomain("writereg", clk_edge = "neg")
        m.d.comb+=ClockSignal("writereg").eq(self.writeReg)
        
        with m.If(self.res == 0) : 
            m.d.writereg += self.nzp.eq(0b010)
        with m.Elif(self.res[15] == 1) : 
            m.d.writereg += self.nzp.eq(0b100)
        with m.Else() : 
            m.d.writereg += self.nzp.eq(0b001)

        m.d.comb += self.condition.eq( 
                                      (self.nzp[0] & self.IR[9]) | 
                                      (self.nzp[1] & self.IR[10]) |
                                      (self.nzp[2] & self.IR[11]) )

        return m

if __name__ == "__main__":
    dut = nzp()

    sim = Simulator(dut)

    def proc():
        # Test res = 0 (Z doit être 1)
        yield dut.res.eq(0)
        yield
        assert (yield dut.nzp) == 0b010
        print("Test Zero: OK")

        # Test res < 0 (N doit être 1)
        yield dut.res.eq(-1)  # -1 = 0xFFFF (bit 15 = 1)
        yield
        assert (yield dut.nzp) == 0b100
        print("Test Négatif: OK")

        # Test res > 0 (P doit être 1)
        yield dut.res.eq(5)
        yield
        assert (yield dut.nzp) == 0b001
        print("Test Positif: OK")

    sim.add_clock(1e-6)
    sim.add_sync_process(proc)

    with sim.write_vcd('tests/nzp.vcd', 'tests/nzp.gtkw', traces=[dut.res, dut.nzp, dut.condition, dut.IR]) :
        sim.run()

