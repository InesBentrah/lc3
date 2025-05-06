from nmigen import *
from nmigen.back.pysim import Simulator, Tick

'''
    DecodeIR est une simulation du circuit logique DecodeIR.
    Cette classe aura pour bût de fractionner une instruction afin d'isoler les données nécessaires au traitement de celle-ci.
'''

class DecodeIR(Elaboratable):
    def __init__(self, IR):
        '''
            Constructeur de DecodeIR.
            instr : Signal de 16 Bbits qui contiendra l'instruction
            opcode : Signal de 4 bits qui contiendra l'opcode permettant d'identifier l'opération de l'instruction
            Sreg : Signal de 3 bits qui contiendra le registre source de l'instruction
            Dreg : Signal de 3 bits qui contiendra le registre destination de l'instruction
            immediat : Signal de 5 bits qui contiendra l'immédiat de l'instruction
            
            load : Signal qui permettra de signaler une instruction de dechargement
            store : Signal qui permettra de signaler une instruction de chargement
            alu : Signal qui permettra de signaler une instruction arithmétique
            jump : Signal qui permettra de signaler une instruction de saut
            writeReg : Signal qui permettra de signaler une instrction qui écrira dans un registre
            STI_LDI : Signal qui permettra de signaler une instruction qui utilise une adressage indirecte
        '''
        self.instr = IR
        self.opcode = Signal(unsigned(4))
        self.Sreg = Signal(unsigned(3))
        self.Dreg = Signal(unsigned(3))
        self.immediat = Signal(signed(6))
        
        
        self.load=Signal()
        self.store=Signal()
        self.alu=Signal()
        self.jump=Signal()
        self.writeReg=Signal()
        self.STI_LDI=Signal()
        self.HALT=Signal()
        self.write_reg7=Signal()

    def elaborate(self, platform) :
        '''
            Cette fonction définit la logique de DecodeIR.
        '''
        # On crée un module qui contiendra le découpage du binaire de l'instruction
        instruction = Module()


        # Mise en place du découpage de l'instruction
        instruction.d.comb += self.opcode.eq(self.instr[12:16]) # Opcode se trouve aux position 12 à 15
        instruction.d.comb +=self.Sreg.eq(self.instr[9:12]) # Registre siurce se trouve aux position 9 à 11
        instruction.d.comb +=self.Dreg.eq(self.instr[6:9])# Registre destination se trouve aux positions 6 à 8
        instruction.d.comb +=self.immediat.eq(self.instr[0:6].as_signed()) # Immediat se trouve aux positions 0 à 5 
            
        instruction.d.comb +=self.store.eq(self.instr[13] & self.instr[12])
        instruction.d.comb +=self.load.eq(self.instr[13] & (~self.instr[12]))
        instruction.d.comb +=self.alu.eq( (~self.instr[13]) & self.instr[12])
        instruction.d.comb +=self.jump.eq(~(self.instr[13] | self.instr[12]))
        instruction.d.comb +=self.writeReg.eq(self.alu | self.load | (self.jump & ~self.instr[15] & self.instr[14]))
        
        instruction.d.comb+=self.STI_LDI.eq( (self.load | self.store) & (self.instr[15] & ~(self.instr[14])))
        instruction.d.comb+=self.HALT.eq(self.instr == 0xF025)
        
        with instruction.If(self.jump & ~(self.instr[15]) & self.instr[14] ):
            instruction.d.comb+=self.write_reg7.eq(1) 
        
        
        
        return instruction
    
    
    def typeInstruction(self) :
        '''
            Cette fonction permettra de renvoyer la chaîne de caractères correspondant au type d'instruction.
        '''
        if (yield self.load) == 1 :
            print("DECHARGEMENT")
        elif (yield self.store) == 1 :
            print("CHARGEMENT")
        elif (yield self.alu) == 1 :
            print("ARITH")
        elif (yield self.jump) == 1 :
            print("SAUT")
        else : 
            return "ERROR"  

def testValide(dut, instruction, opcode, sreg, dreg, immediat, typeinstruction) : 
    yield dut.instr.eq(instruction)
    yield

    print(f"Instruction: {instruction:016b}")
    print(f"Opcode: {yield dut.opcode:04b}")
    print(f"Sreg: {yield dut.Sreg:03b}")
    print(f"Dreg: {yield dut.Dreg:03b}")
    print(f"Immediat: {yield dut.immediat:06b}")

    yield from dut.typeInstruction()

    assert (yield dut.opcode) == opcode, f"Test failed for instruction {instruction:016b}, expected opcode {opcode}, got {yield dut.opcode}"
    assert (yield dut.Sreg) == sreg, f"Test failed for instruction {instruction:016b}, expected Sreg {sreg}, got {yield dut.Sreg}"
    assert (yield dut.Dreg) == dreg, f"Test failed for instruction {instruction:016b}, expected Dreg {dreg}, got {yield dut.Dreg}"
    assert (yield dut.immediat) == immediat, f"Test failed for instruction {instruction:016b}, expected immediat {immediat}, got {yield dut.immediat}"

if __name__ == "__main__" : 
    dut = DecodeIR()

    sim = Simulator(dut)
    def proc():
    # Test de différentes instructions avec les résultats attendus
        print("\n")
        yield from testValide(dut, 0b1100100000001010, 0b1100, 0b100, 0b000, 0b001010, "SAUT")
        
        print("\n")
        yield from testValide(dut, 0b1010101000000101, 0b1010, 0b101, 0b000, 0b000101, "CHARGEMENT")
        print("\n")
        yield from testValide(dut, 0b1111000000000011, 0b1111, 0b000, 0b000, 0b000011, "DECHARGEMENT")
        print("\n")
        yield from testValide(dut, 0b0000000000000000, 0b0000, 0b000, 0b000, 0b000000, "SAUT")

    sim.add_clock(1e-6)
    sim.add_sync_process(proc)

    with sim.write_vcd('tests/DecodeIR.vcd', 'tests/DecodeIR.gtkw') :
        sim.run()
        

