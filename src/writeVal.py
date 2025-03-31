from nmigen import *
from nmigen.back.pysim import *

'''
    WriteVal est une classe siùulant un circuit llogique permettant d'associer le resultat du calcul fait par l'ALU (Alu.py) à la valeur que l'on attribura au registre de destination
'''

class WriteVal(Elaboratable) : 
    def __init__(self) :
        '''
            Constructeur de WriteVal.

            load : Signal permettant d'indiquer que l'on charge une donnée
            IR : Signal sur 16 bits contenant l'instruction traitée
            ALUrest : Résultat d'une instruction arithmétique
            MemOut : 
            PC : Signal sur 16 bits contenat l'adresse de l'instruction en cours de traitement
            RegIn : Signal sur 16 bits qui contiendra le résultat de l'opération à placer directement dans le registre associé
        '''
        self.load=Signal()
        self.IR=Signal(unsigned(16))
        self.ALUrest=Signal(unsigned(16))
        self.MemOut=Signal(unsigned(16))
        self.PC=Signal(unsigned(16))
        self.RegIn=Signal(unsigned(16))
    
    def elaborate(self, platform) -> Module : 
        '''
            Fonction qui met en place la logique de WriteVal
        '''
        #pour le  moment c'est juste sortie de alu 
        
        m=Module()
        
        
        #JSR opcode 0100
        
        with m.If( (~self.IR[15]) & self.IR[14] & (~self.IR[13]) & (~self.IR[12]) ):
            m.d.comb+=self.RegIn.eq(self.PC +1 )
        with m.Elif(self.IR[15] & self.IR[14] & self.IR[13] & (~self.IR[12])):
            m.d.comb+=self.RegIn.eq(self.PC + self.IR[0:9].as_unsigned() +1)
                
        with m.Elif(self.load):
            m.d.comb+=self.RegIn.eq(self.MemOut)
            
        with m.Else():
            m.d.comb+=self.RegIn.eq(self.ALUrest)
            
            
            
        
        
        return m
        
        
        
