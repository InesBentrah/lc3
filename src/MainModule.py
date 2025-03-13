from nmigen import *
from nmigen.back.pysim import *

from DecodeIR import DecodeIR
from BiClock import BiClock
from RamCtrl import RamCtrl

from Ram import Ram

from ALU import Alu


class MainModule(Elaboratable):
    def __init__(self,data):
        
        self.regIR=Signal(unsigned(16))
        
        # Compteur de programme (PC)
        self.PC = Signal(unsigned(16), reset=0)
        # Signal pour arrêter le programme
        self.STOP = Signal(reset=0)
        
        self.decodeIR=DecodeIR()
        self.biclock=BiClock()
        self.ramctrl=RamCtrl()
        self.ram=Ram(data)
        
        self.alu=Alu()
        

    def elaborate(self, platform):
        m = Module()
        m.submodules.decode=decode=self.decodeIR
        
        m.submodules.biclock=biclock=self.biclock
        
        m.submodules.ramctrl=ramctrl=self.ramctrl
        
        m.submodules.ram=ram=self.ram
        m.submodules.alu=alu=self.alu
        
        m.d.comb+=ramctrl.fetch.eq(biclock.fetch)
        m.d.comb+=ramctrl.exec.eq(biclock.execute)
        
        m.d.comb+=ramctrl.load.eq(decode.load)
        m.d.comb+=ramctrl.store.eq(decode.store)
        
        
        m.d.comb+=ram.load.eq(ramctrl.memload)
        m.d.comb+=ram.save.eq(ramctrl.memstore)
        
        
       
        #m.d.comb+=ram.data.combo_clk.eq(bitclock.fetch)
        
        with m.If(biclock.fetch):
            m.d.combo+=self.regIR.eq(ram.dat_r)
            
        m.d.comb+=decode.instr.eq(self.regIR)
        m.d.comb+=alu.IR.eq(self.regIR)
        
        
        
        
        
    
        
        


        return m


if __name__ == "__main__":
    instructions = [0b1100100000001010, 0b1010101010101010, 0b1111000011110000]
    dut = MainModule(instructions)
    sim = Simulator(dut)

    # Ajouter un signal d'horloge pour la simulation
    sim.add_clock(1e-6)
    
    
    


    # Définir le processus de simulation
    def proc():
        for inst in instructions:  # On exécute 10 cycles pour voir l'évolution du PC
            #print(f"Cycle : regIR = {yield dut.regIR}") 
            print(f"PC: {(yield dut.PC)}, Fetch: {(yield dut.biclock.fetch)}, Execute: {(yield dut.biclock.execute)}")
            yield dut.regIR.eq(inst)
            yield Tick()

    # Ajouter le processus à la simulation
    sim.add_sync_process(proc)

    # Sauvegarder la simulation dans un fichier VCD
    with sim.write_vcd("tests/testMain.vcd"):
        sim.run()



        









