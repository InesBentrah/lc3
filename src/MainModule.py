from nmigen import *
from nmigen.back.pysim import *

from DecodeIR import DecodeIR
from TriClock import TriClock
from RamCtrl import RamCtrl
from nzp import nzp
from Ram import Ram
from GetAddr import GetAddr
from ALU import Alu
from registres import Registres
from writeVal import WriteVal
from RegPC import RegPC
from instructionsToBinary import *

class MainModule(Elaboratable):
    def __init__(self,data):
        
        self.regIR=Signal(unsigned(16))
        # Signal pour arrêter le programme
        self.STOP = Signal(reset=0)
        
        self.decodeIR=DecodeIR(self.regIR)
        self.triclock=TriClock()
        self.ramctrl=RamCtrl()
        self.ram=Ram(data)
        self.alu=Alu(self.regIR)
        self.registres=Registres()
        self.writeReg=Signal()
        self.writeVal=WriteVal(self.regIR)
        self.nzp = nzp(self.regIR)
        self.regPC=RegPC(self.regIR, self.nzp.nzp)
        self.GetAddr = GetAddr(self.regIR, self.regPC.PC)

    def elaborate(self, platform):
        m = Module()
        
        #declarer tous les sous circuits
        m.submodules.decode=decode=self.decodeIR
        m.submodules.triclock=triclock=self.triclock
        m.submodules.ramctrl=ramctrl=self.ramctrl
        m.submodules.ram=ram=self.ram
        m.submodules.alu=alu=self.alu
        m.submodules.registres=registres=self.registres
        m.submodules.writeval=writeval=self.writeVal
        m.submodules.regPC=regPC=self.regPC
        m.submodules.nzp = nzp = self.nzp
        m.submodules.GetAddr = GetAddr = self.GetAddr
        
        
        
        # connecter ramctrl avec triclock
        m.d.comb+=ramctrl.fetch.eq(triclock.fetch)
        m.d.comb+=ramctrl.exec.eq(triclock.execute)
        m.d.comb+=ramctrl.load.eq(decode.load)
        m.d.comb+=ramctrl.store.eq(decode.store)
        m.d.comb+=ramctrl.AGEX.eq(triclock.AGEX)
        m.d.comb+=ramctrl.STI_LDI.eq(decode.STI_LDI)
        
        m.d.comb+=ram.load.eq(ramctrl.memload)
        m.d.comb+=ram.save.eq(ramctrl.memstore)
        m.d.comb+=ram.r_adr.eq(GetAddr.addr)
        m.d.comb+=ram.w_adr.eq(GetAddr.addr)
        m.d.comb+=ram.data_w.eq(registres.memoutdr_sr) 
        m.d.comb+=ram.fetch.eq(triclock.fetch)
        
        #indiquer quand on a besoin ecrire dans une registre parmi R0 .. R7
        m.d.comb+=self.writeReg.eq(triclock.execute & decode.writeReg)
        
        #Registre pour enregistrer l'instruction en cours 
        regIRClock=ClockDomain(name="fetch",clk_edge="neg")
        m.domains+=regIRClock
        m.d.comb+=ClockSignal("fetch").eq(triclock.fetch)
        m.d.fetch+=self.regIR.eq(self.ram.dat_r)
        
        
        m.d.comb+=registres.sr2.eq(self.regIR[0:3])
        m.d.comb+=registres.sr1.eq(self.regIR[9:12])
        m.d.comb+=registres.dr_sr.eq(
            Mux(regPC.write_reg7, Const(7, 3), self.regIR[9:12])
        )
        
        # connecter les alu avec les entree demandée 
                
        m.d.comb+=alu.sr1.eq(registres.memoutsr1)
        m.d.comb+=alu.sr2.eq(registres.memoutsr2)
        
        m.d.comb+=writeval.ALUrest.eq(alu.res)
        m.d.comb+=writeval.load.eq(ramctrl.load)
        m.d.comb+=writeval.MemOut.eq(ram.dat_r)
        m.d.comb+=writeval.PC.eq(regPC.PC)
        
        #connecter les registre avec writeVal pour faire une ecriture  
        # donnée fourni par writeval dans une registre
        m.d.comb+=registres.dataIn.eq(
            Mux(regPC.write_reg7, regPC.regR7, writeval.RegIn)
        )
        m.d.comb += registres.writeReg.eq(self.writeReg | regPC.write_reg7)
        
        
        #connecter regPC avec le circuit triclock , registres , decodeIR , NZP, et RAM
        m.d.comb+=regPC.Exec.eq(triclock.execute)
        m.d.comb+=regPC.JumpInstr.eq(self.decodeIR.jump)
        m.d.comb+=regPC.sr1.eq(registres.memoutsr1)
        m.d.comb+=regPC.condition.eq(nzp.condition)   

        m.d.comb+=nzp.res.eq(writeval.RegIn)
        m.d.comb+=nzp.writeReg.eq(self.writeReg)
        
        m.d.comb+=GetAddr.BaseR.eq(registres.memoutsr1)
        m.d.comb+=GetAddr.fetch.eq(triclock.fetch)
        m.d.comb+=GetAddr.STI_LDI.eq(self.decodeIR.STI_LDI)
        m.d.comb+=GetAddr.memout.eq(self.ram.dat_r)
        m.d.comb+=GetAddr.AGEX.eq(self.triclock.AGEX)
        
    
        

        return m

if __name__ == "__main__":  # correspond
    
    #fonction pour calculer la longueur d'une chaine de caractère 
    instructions1 = [0xe20a, # LEA R1, str : R1<-PC+10
                    0x1060, #ADD R0, R1, 0 : R0<-R1+0
                    0X6400, #LDR R2, R0, 0 : R2<-mem[R0+0]
                    0x0403, #BRz endw  : si negatif alors saute jusqu'à label endw
                    0x1021, #ADD R0, R0, 1 : R0<-R0+1
                    0x6400, #LDR R2, R0, 0 : R2<- mem[R0+0]
                    0x0bfd, #BRnp loop   : si negatif ou positif alors on continue la boucle
                    0x927f, #NOT R1, R1 
                    0X1261, #ADD R1, R1, 1 
                    0x1001, #ADD R0, R0, R1 : R0<-R0-R1
                    0X0fff, #BR finish 
                    0X0041, # str:    .STRINGZ "Akdhkhdkhdhk"
                    0x006b,
                    0x0064,
                    0X0068,
                    0x006b,
                    0X0068,
                    0X0064,
                    0X006b,
                    0x0068,
                    0x0064, 
                    0x0068, 
                    0x006b,
                    0X0000  ] 
    
    #test pour instruction LD et ST
    instructions2=[0x2008, #LD R0,8  : R0<-mem[PC+8]
                   0X200f, #LD R0,nbr1 : R0<-mem[PC+15]
                   0x200f, #LD R0,nbr2 : R0<-mem[PC+15]
                   0x200f, #LD R0,nbr3  : R0<-mem[PC+15]
                   0x300c, #ST R0,nbr1 : mem[PC+12]<-R0
                   0x1262, #ADD R1,R1,2 : R1 <-R1+2
                   0x320b,#ST R1,nbr2 : mem[PC+11]<-R1
                   0x14a3, #ADD R2,R2,3 : R2<-R2+3
                   0x340a, #ST R2,nbr3 : mem[PC+10]<-R2
                   0x0061, #string:   .STRINGZ "abcdefg"
                   0x0062,
                   0x0063,
                   0x0064,
                   0x0065,
                   0x0066,
                   0x0067,
                   0x0000,
                   0x000a, #nbr1 :	.FILL 10
                   0x0014, #nbr2 : .FILL 20
                   0x0061, #nbr3 : .STRINGZ "a"
                   0x0000]
    
    instructions3=[0x2203, #LD R2,3  : R2 <-mem[PC+3]
                   0x2403, #LDR R1,R0,3 :R1 <-mem[R0+3]
                   0x7442,  # STR R2,R1,2 :  mem[R1+2]<-R2
                   0x6642, ## LDR R3,R1,2 : R3<-mem[R1+2]
                   0x000a, #Adresse de base
                   0x1234 ] #Valeur à stocker
    
    instructions4=[0x1263, 0x1261, 0x4802, 0x1023, 0xf025, 0x1241, 0xc1c0]
	                                                  
                                                   
    instructions4=[0xa200, #LDI R0,0       R0<-mem[mem[PC+0]]
                   0x0002, #L'adresse de la donnée est stockée ici
                   0xabcd]  #La valeur à charger est ici
    
    inst, lignes = instructionsToTab('../test.asm')

    dut = MainModule(inst)
    sim = Simulator(dut)

    # Ajouter un signal d'horloge pour la simulation
    sim.add_clock(1e-6)

    def printColor(str, x) : 
        if x == 0 :
            return f'\033[93m{str}\033[0m'
        else :
            return f'\033[91m{str}\033[0m' if str == 0 else f'\033[92m{str}\033[0m'

    # Définir le processus de simulation
    def proc():
        i = 0
        while True : 
            if i % 3 == 0 : 
                input(f"Appuie sur Entrée pour le cycle {i}...")
                PC = yield dut.regPC.PC
                print(f"PC : {PC} / IR : {lignes[PC]}")
                
                fetch = yield dut.triclock.fetch
                execute = yield dut.triclock.execute
                AGEX = yield dut.triclock.AGEX

                print(f"Fetch : {printColor(fetch, 1)} / Execute : {printColor(execute, 1)} / AGEX : {printColor(AGEX, 1)}")

                for j, reg in enumerate(dut.registres.regR):  # On itere sur les registres
                    reg_val = yield reg  # Valeur du registre
                    print(f"R{j}: {hex(reg_val)}")
                print("\n")

                if lignes[PC] == ".END" :
                    break
            i += 1
            yield Tick()
            

    # Ajouter le processus à la simulation
    sim.add_sync_process(proc)

    # Sauvegarder la simulation dans un fichier VCD
    with sim.write_vcd("tests/testMain.vcd"):
        sim.run()
