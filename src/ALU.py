from nmigen import *
from nmigen.back.pysim import *

'''
    ALU est une classe simulant un circuit logique ayant pour but d'effectuer des opérations logiques et arithmétiques.
'''
class Alu(Elaboratable):
    def __init__(self, IR):
        '''
            Constructeur de l'ALU.

            IR : Signal sur 16 bits qui contiendra l'instruction en cours de traitement
            cst : Signal sur 16 bits qui contiendra l'immediat (les 5 derniers bits de IR)
            sr1 : Signal sur 16 bits qui contiendra la première opérande
            sr2 : Signal sur 16 bits qui contiendra la deuxième opérande
            op : Signal sur 2 bits qui contiendra l'encodage de l'opération effectué (les 2 premiers bits de IR)
            useCst : SIgnal sur 1 bit qui indiquera la presence d'un immédiat (le 6ème bit de IR)
            res : Signal sur 16 bits qui contiendra le resultat de l'opération effectué
        '''
        self.IR=IR
        self.cst=Signal(signed(16))
        self.sr1=Signal(signed(16))
        self.sr2=Signal(signed(16))
        self.op=Signal(2)
        self.useCst=Signal() 
        self.res=Signal(signed(16))
        
    def elaborate(self, platform):
        '''
            Mise en place de la logique de ALU.
        '''

        # Création d'un module
        m=Module()

        # Ajout de variable dans le circuit combinatoire
        # Initialisation des variables cst, useCst et op
        imm5_ext = Signal(signed(16))
        m.d.comb += imm5_ext.eq(Cat(self.IR[0:5], Repl(self.IR[4], 11)).as_signed())

        m.d.comb += self.cst.eq(imm5_ext),
        m.d.comb += self.useCst.eq(self.IR[5])
        m.d.comb += self.op.eq(self.IR[14:16])
        
        # Boucle de gestion de l'opération
        with m.Switch(self.op) :
            # Si op vaut 00 (donc 0 en décimal), nous sommes face à un ADD
            with m.Case(0):
                # Opération effectué selon si l'on a deux registres ou, un registre et un immédiat
                with m.If(self.useCst):
                    m.d.comb+=self.res.eq(self.cst + self.sr1)
                with m.Else():
                    m.d.comb+=self.res.eq(self.sr2 + self.sr1)

            # Si op vaut 01 (donc 1 en décimal), nous sommes face à un AND        
            with m.Case(1):
                # Opération effectué selon si l'on a deux registres ou, un regsitre et un immédiat
                with m.If(self.useCst):
                    m.d.comb+=self.res.eq(self.cst & self.sr1)

                with m.Else():
                    m.d.comb+=self.res.eq(self.sr2 & self.sr1)
            # Si op vaut 10 (donc 2 en décimal), nous sommes face à un NOT 
            with m.Case(2):
                m.d.comb+=self.res.eq(~self.sr1)
                     
        return m  
    
