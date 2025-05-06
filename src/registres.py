from nmigen import *
from nmigen.back.pysim import *
from nmigen.lib.coding import *

'''
    Registres est une classe permttant de simuler un circuit logique contenant les registres nécessaires au micro_processeeur LC-3 et des Signaux supplémentaires afin de permettre des opérations sur ceux ci.
'''

class Registres(Elaboratable) : 
    def __init__(self) :
        '''
           Constructeur de Registres.

           writeReg : 
           sr1 : 
           sr2 : 
           dr_sr :
           dataIn : 
           regR : Tableau contenant toutes les valeurs des registres de R0 à R7
           psr : 
           usp : 
           ssp : 
           next_IR : 
           memoutsr1 : 
           memoutsr2 : 
           memoutdr_sr : 
        '''
        self.writeReg=Signal()
        self.sr1=Signal(unsigned(3))
        self.sr2=Signal(unsigned(3))
        self.dr_sr=Signal(unsigned(3))
        self.dataIn=Signal(signed(16))
        self.regR = [ Signal(signed(16)) for _ in range(8) ] # Registres R0 à R7
        
        #self.pc = Signal(16) # Registre PC
        #self.ir = Signal(16) # Registre IR
        self.psr = Signal(16) # Registre PSR
        self.usp = Signal(16) # Registre USP
        self.ssp = Signal(16) # Registre SSP
        #self.fetch_instruction = Signal() # Permettera de valider le changement d'instruction
        self.next_IR = Signal(16)
        
        self.memoutsr1=Signal(unsigned(16))
        self.memoutsr2=Signal(unsigned(16))
        self.memoutdr_sr=Signal(unsigned(16))
    
    def elaborate(self, platform) -> Module : 
        m = Module()
        
        #PARTIE ECRITURE DANS UN REGISTRE

        for i in range(8) :
            m.domains += ClockDomain(f"r{i}", clk_edge="neg")
            
        decoder=Decoder(8)
        m.submodules.decoder=decoder
        m.d.comb+=decoder.n.eq(~self.writeReg)
        m.d.comb+=decoder.i.eq(self.dr_sr)
            
        for j in range(8) :
            if(i == 0) :
                m.d.comb += ClockSignal(f"r{j}").eq(self.writeReg&decoder.o[0])
            else :
                m.d.comb += ClockSignal(f"r{j}").eq(decoder.o[j])
        
        m.d.r0+=self.regR[0].eq(self.dataIn)
        m.d.r1+=self.regR[1].eq(self.dataIn)
        m.d.r2+=self.regR[2].eq(self.dataIn)
        m.d.r3+=self.regR[3].eq(self.dataIn)
        m.d.r4+=self.regR[4].eq(self.dataIn)
        m.d.r5+=self.regR[5].eq(self.dataIn)
        m.d.r6+=self.regR[6].eq(self.dataIn)
        m.d.r7+=self.regR[7].eq(self.dataIn)
        
        #PARTIE LECTURE
        
        m.d.comb+=self.memoutsr1.eq(
            Mux(self.sr1[2], 
                Mux(self.sr1[1],Mux(self.sr1[0],self.regR[7],self.regR[6]),Mux(self.sr1[0],self.regR[5],self.regR[4]) ) ,
                Mux(self.sr1[1],Mux(self.sr1[0],self.regR[3],self.regR[2]),Mux(self.sr1[0],self.regR[1],self.regR[0]))
            ))
        
        
        m.d.comb+=self.memoutsr2.eq(
            Mux(self.sr2[2], 
                Mux(self.sr2[1],Mux(self.sr2[0],self.regR[7],self.regR[6]),Mux(self.sr2[0],self.regR[5],self.regR[4]) ) ,
                Mux(self.sr2[1],Mux(self.sr2[0],self.regR[3],self.regR[2]),Mux(self.sr2[0],self.regR[1],self.regR[0]))
            ))
        
        
        m.d.comb+=self.memoutdr_sr.eq(
            Mux(self.dr_sr[2], 
                Mux(self.dr_sr[1],Mux(self.dr_sr[0],self.regR[7],self.regR[6]),Mux(self.dr_sr[0],self.regR[5],self.regR[4]) ) ,
                Mux(self.dr_sr[1],Mux(self.dr_sr[0],self.regR[3],self.regR[2]),Mux(self.dr_sr[0],self.regR[1],self.regR[0]))
            ))

        return m
