from nmigen import *
from nmigen.back.pysim import *

from registres import Registres
from Ram import Ram

class UniteChargement(Elaboratable) : 
    def __init__(self, registres, memoire) :
        # Attribution des registres à l'unité de chargement
        self.registres = registres
        # Déclaration de la mémoire
        self.memoire = memoire
        # Déclaration d'un port de lecture
        self.lecture = self.memoire.rdport
        # Déclaration d'un port d'écriture
        self.ecriture = self.memoire.wrport

    def elaborate(self, platform) :
        unit = Module()
        # Déclaration de la mémoire et des regsitres comme sous-modules
        # On déclare aussi la rame dans le Module
        unit.submodules.ram = self.memoire
        # On ajoute les registres à l'unité de chargement
        unit.submodules.registres = self.registres
        
        unit.submodules.r = self.lecture
        unit.submodules.w = self.ecriture

        # Si on doit récupérer une instruction
        with unit.If(self.registres.fetch_instruction) : 
            unit.d.sync += [
                    # On place l'instruction que l'on va lire
                    self.memoire.r_adr.eq(self.registres.pc),

                    # On place l'instrcution dans le registre d'instruction
                    self.registres.ir.eq(self.memoire.dat_r),
                    
                    # On incrémente le compteur d'instruction
                    self.registres.pc.eq(self.registres.pc + 1)
            ]

        # Si on doit écrire dans un registre
        with unit.If(self.registres.write) :
            unit.d.sync += [
                    # Écriture de l'instruction
                    self.memoire.data[self.memoire.w_adr].eq(self.memoire.data_w)
            ]

        return unit

if __name__ == "__main__" : 
    instructions = [0b1100100000001010, 0b1010101010101010, 0b1111000011110000]
    registres = Registres()

    memoire = Ram(instructions)
    uniteChargement = UniteChargement(registres, memoire)

    sim = Simulator(uniteChargement)
    
    def proc():
        # Test de la lecture des instructions en mémoire
        yield registres.fetch_instruction.eq(1)
        yield Tick()
        print(f"Cycle 1 - PC: {yield registres.pc}, IR: {yield registres.ir:016b}")
        
        yield registres.fetch_instruction.eq(1)
        yield Tick()
        print(f"Cycle 2 - PC: {yield registres.pc}, IR: {yield registres.ir:016b}")
        
        # Test de l'écriture en mémoire
        yield registres.write.eq(1)
        yield memoire.w_adr.eq(1)  # On écrit à l'adresse 1
        yield memoire.data_w.eq(0b0000111100001111)  # Valeur test
        yield Tick()
        yield registres.write.eq(0)
        
        # Vérification de l'écriture 
        print(f"Écriture test - Adresse: 1, Valeur: {yield memoire.data[1]:016b}")

    sim.add_clock(1e-6)
    sim.add_sync_process(proc)

    with sim.write_vcd('tests/UniteChargement.vcd', 'tests/UniteChargement.gtkw', traces=[registres.pc, registres.ir, registres.fetch_instruction, registres.write]): 
        sim.run()
