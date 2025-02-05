from nmigen import *

class Decode(Elaboratable):
    ## fonction init -> mise en place du constructeur qui contiendra 
    def __init__(self):
        # Les 16 bits de l'instruction
        self.instr = Signal(unsigned(16))
        # Les 5 bits de l'opcode
        self.opcode = Signal(unsigned(5))
        # Les 5 bits du registre source
        self.Sreg = Signal(unsigned(5))
        # Les 5 bits du registre destination
        self.Dreg = Signal(unsigned(5))
        # Les 5 bits de l'immediat
        self.immediat = Signal(unsigned(5))

    ## construct -> Renvoie du découpage de l'instruction afin de mettre en place les éléments dans l'objet Decode
    def construct(self) :
        # On crée un module qui contiendra le découpage du binaire de l'instruction
        instruction = Module()

        # Mise en place du découpage de l'instruction
        instruction.d.comb += [
            self.opcode.eq(self.instr[11:16]), # Opcode se trouve aux position 11 à 15
            self.Sreg.eq(self.instr[6:11]), # Registre siurce se trouve aux position 6 à 10
            self.Dreg.eq(self.instr[1:6]), # Registre destination se trouve aux positions 1 à 5
            self.immediat.eq(self.instr[:5]) # Immediat se trouve aux positions 0 à 4
        ]

        return instruction
    
    ## typeInstruction -> Selon l'opcode renvoie le type d'instruction correspondante
    def typeInstruction(self) :
        match self.opcode[13:14] :
            case [1, 0] : return "DECHARGEMENT" # Changer pour appel de la fonction correspondante
            case [1, 1] : return "CHARGEMENT" # Changer pour appel de la fonction correspondante
            case [0, 1] : return "ARITH" # Changer pour appel de la fonction correspondante
            case [0, 0] : return "SAUT" # Changer pour appel de la fonction correspondante
