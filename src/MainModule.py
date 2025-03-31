from nmigen import *
from nmigen.back.pysim import *

from DecodeIR import DecodeIR
from BiClock import BiClock
from RamCtrl import RamCtrl
from nzp import nzp
from Ram import Ram
from GetAddr import GetAddr
from ALU import Alu
from registres import Registres
from writeVal import WriteVal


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
        self.registres=Registres()
        self.writeReg=Signal()    
        self.writeVal=WriteVal()
        self.nzp = nzp()
        self.GetAddr = GetAddr()

    def elaborate(self, platform):
        m = Module()
        m.submodules.decode=decode=self.decodeIR
        m.submodules.biclock=biclock=self.biclock
        m.submodules.ramctrl=ramctrl=self.ramctrl
        m.submodules.ram=ram=self.ram
        m.submodules.alu=alu=self.alu
        m.submodules.registres=registres=self.registres
        m.submodules.writeval=writeval=self.writeVal
        m.submodules.nzp = nzp = self.nzp
        m.submodules.GetAddr = GetAddr = self.GetAddr
        
        m.d.comb+=ramctrl.fetch.eq(biclock.fetch)
        m.d.comb+=ramctrl.exec.eq(biclock.execute)
        m.d.comb+=ramctrl.load.eq(decode.load)
        m.d.comb+=ramctrl.store.eq(decode.store)
        m.d.comb+=ram.load.eq(ramctrl.memload)
        m.d.comb+=ram.save.eq(ramctrl.memstore)
        m.d.comb+=self.writeReg.eq(biclock.execute & decode.writeReg)
        
        with m.If(biclock.fetch):
            m.d.sync+=self.PC.eq(self.PC+1)
            
        m.d.sync+=self.regIR.eq(self.ram.dat_r)       
        
        m.d.comb+=decode.instr.eq(self.regIR) 
        m.d.comb+=ram.PC.eq(self.PC)
        #utiliser directement les attribut de decodeIR
        m.d.comb+=registres.sr2.eq(self.regIR[0:3])
        m.d.comb+=registres.sr1.eq(self.regIR[6:9])
        m.d.comb+=registres.dr_sr.eq(self.regIR[9:12])
        m.d.comb+=alu.IR.eq(self.regIR)      
        m.d.comb+=alu.sr1.eq(registres.memoutsr1)
        m.d.comb+=alu.sr2.eq(registres.memoutsr2) 
        m.d.comb+=writeval.ALUrest.eq(alu.res)
        m.d.comb+=registres.dataIn.eq(writeval.RegIn)
        m.d.comb+=registres.writeReg.eq(self.writeReg)
        m.d.comb+=nzp.res.eq(alu.res)
        m.d.comb+=nzp.IR.eq(self.regIR)
        m.d.comb+=GetAddr.IR.eq(self.regIR)
        m.d.comb+=GetAddr.PC.eq(self.PC)
        m.d.comb+=GetAddr.BaseR.eq(registres.memoutsr1)
        m.d.comb+=GetAddr.fetch.eq(decode.load | decode.store)

        return m

if __name__ == "__main__":
    instructions = [0x1025, 0x12a6, 0x1040] # correspond ADD R0,R0,5
	                                                    #ADD R1,R2,6
	                                                    #ADD R0,R1,R0
    dut = MainModule(instructions)
    sim = Simulator(dut)

    # Ajouter un signal d'horloge pour la simulation
    sim.add_clock(1e-6)

    # Définir le processus de simulation
    def proc():
        for i in range(10):  # On exécute 10 cycles pour voir l'évolution du PC
            #print(f"Cycle : regIR = {yield dut.regIR}") 
            print(f"PC: {(yield dut.PC)}, Fetch: {(yield dut.biclock.fetch)}, Execute: {(yield dut.biclock.execute)}")
            yield Tick()

    # Ajouter le processus à la simulation
    sim.add_sync_process(proc)

    # Sauvegarder la simulation dans un fichier VCD
    with sim.write_vcd("tests/testMain.vcd"):
        sim.run()
