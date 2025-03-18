from nmigen import *
from nmigen.back.pysim import *

from registres import Registres
from Ram import Ram

'''
    UniteChargement est une classe qui simule un circuit logique faisant le lien entre la RAM et les registres.
'''

class UniteChargement(Elaboratable) : 
    def __init__(self, registres, memoire) :
        '''
            Constructeur de l'Unite de chargement.

            registres : Instance de la classe Registres (Registres.py)
            memoire : Instance de la classe Ram (Ram.py)
            fetch : Signal qui indiquera le chargement d'une donnée
            PC : 
        '''
        # Attribution des registres à l'unité de chargement
        self.registres = registres
        # Déclaration de la mémoire
        self.memoire = memoire
        
        
        self.fetch=Signal()
        self.PC=Signal()
        
        
        """_summary_
        
        # Déclaration d'un "ppointeur" de lecture
        self.lecture = self.memoire.rdport
        # Déclaration d'un "pointeur" d'écriture
        self.write = self.memoire.wrport
        
        
        """
        

    def elaborate(self, platform) :
        '''
            Fonction qui permet de mettre en place la logique de l'Unité de chargement.
        '''
        unit = Module()
        # On déclare aussi la rame dans le Module
        unit.submodules.ram = self.memoire
        # On ajoute les registres à l'unité de chargement
        unit.submodules.registres = self.registres
        
        
        # On déclare l'instruction actuelle (qui est sur 16 bits)
        #unit.submodules.lecture = self.lecture

        with unit.If(self.registres.fetch_instruction) : 
            unit.d.sync += [
                    # On place l'instruction que l'on va lire dans instruction_actuelle
                    self.lecture.addr.eq(self.registres.pc),
                    
                    # On place l'instrcution dans le registre de lecture
                    self.registres.ir.eq(self.lecture.data),
                    #self.registres.ir.eq(self.memoire.dat_r)

                    # On incrémente le pointeur de lecture
                    self.registres.pc.eq(self.registres.pc + 1)

                    # self.memoire.adr.eq(self.registres.pc)
            ]

        return unit

if __name__ == "__main__" : 
    instructions = [0b1100100000001010, 0b1010101010101010, 0b1111000011110000]
    registres = Registres()

    memoire = Ram(instructions)
    uniteChargement = UniteChargement(registres, memoire)

    sim = Simulator(uniteChargement)
    
    def proc() : 
        yield registres.fetch_instruction.eq(1)
        yield Delay(1e-6)
        print(f"Cycle 1 - PC: {yield registres.pc}, IR: {yield registres.ir:016b}")

        yield registres.fetch_instruction.eq(1)
        yield Delay(1e-6)
        print(f"Cycle 2 - PC: {yield registres.pc}, IR: {yield registres.ir:016b}")

    sim.add_clock(1e-6)
    sim.add_sync_process(proc)

    with sim.write_vcd('tests/UniteChargement.vcd', 'tests/UniteChargement.gtkw', traces=[registres.pc, registres.ir, registres.fetch_instruction]) : 
        sim.run()
