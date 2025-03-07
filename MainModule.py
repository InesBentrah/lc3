from nmigen import *
from nmigen.back.pysim import *


class MainModule(Elaboratable):
    def __init__(self):
        # Signal pour récupérer l'instruction à partir de la RAM
        self.fetch = Signal()
        # Signal pour exécuter l'instruction
        self.execute = Signal()
        # Horloge pour la gestion des instructions
        self.regClock = Signal()
        # Registre d'instruction (valeur 16 bits)
        self.RegIR = Signal(unsigned(16))
        # Compteur de programme (PC)
        self.PC = Signal(unsigned(16), reset=0)
        # Signal pour arrêter le programme
        self.STOP = Signal(reset=0)

    def elaborate(self, platform):
        m = Module()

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
            m.d.sync+= self.RegIR.eq(1)
            m.d.sync += self.PC.eq(self.PC + 1)
            

        return m


if __name__ == "__main__":
    dut = MainModule()
    sim = Simulator(dut)

    # Ajouter un signal d'horloge pour la simulation
    sim.add_clock(1e-6)

    # Définir le processus de simulation
    def proc():
        for _ in range(10):  # On exécute 10 cycles pour voir l'évolution du PC
            print(f"PC: {(yield dut.PC)}, Fetch: {(yield dut.fetch)}, Execute: {(yield dut.execute)}")
            yield Tick()

    # Ajouter le processus à la simulation
    sim.add_sync_process(proc)

    # Sauvegarder la simulation dans un fichier VCD
    with sim.write_vcd("tests/testMain.vcd"):
        sim.run()



        









