from nmigen import *
from nmigen.back.pysim import *

'''
    GetAddr est une classe simulant un circuit logique permettant d'obtenir l'adresse en entrée de la RAM.
'''
class getaddr(Elaboratable) : 
    '''
        Constructeur de GetAddr.

        IR : Signal sur 16 bits contenant l'instruction traitée
        PC : Signal sur 16 bits qui contiendra l'adresse de l'instruction en cours de traitement
        BaseR : Signal sur 16 bits qui stocke une adresse 
        fetch : Signal precisant si l'on a avait une instruction de déchargement (donc utilisation de BaseR)
        addr : Signal sur 16 bits qui contiendra l'adresse calculée
    '''
    def __init__(self) : 
        self.IR = Signal(unsigned(16))
        self.PC = Signal(unsigned(16))
        self.BaseR = Signal(unsigned(16))
        self.fetch = Signal()
        self.addr = Signal(unsigned(16))
    
    def elaborate(self, platform) : 
        '''
            Fonction qui met en place la logique de getaddr
        '''
        a = Module()
        a.domains.sync = ClockDomain("sync", clk_edge = "neg")

        # Variables qui contiendront les offset de IR
        off9 = Signal(16, reset = 0)
        off6 = Signal(16, reset = 0)

        # Signal qui indiquera une instruction de chargement (Load ou Store)
        load_store = self.IR[14:16]

        # Évaluation des variables
        a.d.comb += off9.eq(self.IR[0:9].as_signed())
        a.d.comb += off6.eq(self.IR[0:6].as_signed())

        # Multiplexeur qui placera la bonne valeur de addr
        a.d.comb += self.addr.eq(
            Mux(self.fetch, self.BaseR + off6, 
                Mux(load_store == 0b00, self.PC + off9, self.BaseR)
            )
        )

        return a


if __name__ == "__main__":
    dut = getaddr()

    sim = Simulator(dut)
    
    def proc():
        # Test PC-relative (use_base = 0, IR[14:13] = 00)
        yield dut.PC.eq(0x3000)
        yield dut.IR.eq(0b0000000011)  # Offset = 3
        yield dut.fetch.eq(0)
        yield
        assert (yield dut.addr) == 0x3003
        print("Test PC-relative: OK")

        # Test Base+Offset (use_base = 1)
        yield dut.BaseR.eq(0x5000)
        yield dut.IR.eq(0b000001)  # Offset = 1
        yield dut.fetch.eq(1)
        yield
        assert (yield dut.addr) == 0x5001
        print("Test Base+Offset: OK")

        # Test Direct (use_base = 0, IR[14:13] = 10)
        yield dut.BaseR.eq(0x6000)
        yield dut.IR.eq(0b1000000000000000)  # IR[14:13] = 10
        yield dut.fetch.eq(0)
        yield
        assert (yield dut.addr) == 0x6000
        print("Test Direct: OK")

    sim.add_clock(1e-6)
    sim.add_sync_process(proc)

    with sim.write_vcd('tests/getaddr.vcd', 'tests/getaddr.gtkw', traces=[dut.PC, dut.IR, dut.BaseR, dut.fetch, dut.addr]) : 
        sim.run()

