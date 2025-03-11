from nmigen import *
from nmigen.back.pysim import *

from DecodeIR import DecodeIR


class MainModule(Elaboratable):
    def __init__(self):
        
        self.regIR=Signal(unsigned(16))
        # Signal pour récupérer l'instruction à partir de la RAM
        self.fetch = Signal()
        # Signal pour exécuter l'instruction
        self.execute = Signal()
        # Horloge pour la gestion des instructions
        self.regClock = Signal()
        # Compteur de programme (PC)
        self.PC = Signal(unsigned(16), reset=0)
        # Signal pour arrêter le programme
        self.STOP = Signal(reset=0)
        
        self.decodeIR=DecodeIR()
        
        

    def elaborate(self, platform):
        m = Module()
        m.submodules.decode=decode=self.decodeIR

        # Création d'une horloge sur front descendant
        sync = ClockDomain("sync", clk_edge="neg")
        m.domains += sync

        # Diviser l'horloge en deux phases (fetch et execute)
        m.d.sync += self.regClock.eq(~self.regClock)

        # Première horloge : envoie le signal pour récupérer la prochaine instruction
        m.d.comb += self.fetch.eq(~self.regClock & ClockSignal("sync"))
        # Deuxième horloge : envoie le signal pour exécuter l'instruction
        m.d.comb += self.execute.eq(self.regClock & ClockSignal("sync"))
        
        

        # Mise à jour du PC à chaque cycle de fetch
        with m.If(self.fetch):
            m.d.sync += self.PC.eq(self.PC + 1)
            m.d.comb+=decode.instr.eq(self.regIR)
            

        return m


if __name__ == "__main__":
    dut = MainModule()
    sim = Simulator(dut)

    # Ajouter un signal d'horloge pour la simulation
    sim.add_clock(1e-6)
    
    
    instructions = [0b1100100000001010, 0b1010101010101010, 0b1111000011110000]


    # Définir le processus de simulation
    def proc():
        for inst in instructions:  # On exécute 10 cycles pour voir l'évolution du PC
            print(f"Cycle : regIR = {yield dut.regIR}") 
            print(f"PC: {(yield dut.PC)}, Fetch: {(yield dut.fetch)}, Execute: {(yield dut.execute)}")
            yield dut.regIR.eq(inst)
            yield Tick()

    # Ajouter le processus à la simulation
    sim.add_sync_process(proc)

    # Sauvegarder la simulation dans un fichier VCD
    with sim.write_vcd("tests/testMain.vcd"):
        sim.run()



        









