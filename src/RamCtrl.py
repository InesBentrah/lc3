from nmigen import *
from nmigen.back.pysim import *

'''
    RamCtrl est une classe simulant un circuit logique ayant pour rôle d'établir les différents signaux de gestion des opération sur la RAM (Ram.py).
'''
class RamCtrl(Elaboratable):
    def __init__(self):
        '''
            Constructeur de la RamCtrl.

            fetch : Signal qui indiquera que l'on est en train de chercher la prochaine instruction
            exec : Signal qui indiquera que l'on est en train d'executer le traitement de l'instruction
            load : Signal qui indiquera que l'on est en train de charger la prochaine instruction
            store : SIgnal qui indique que l'on est en train de stocker une donnée
            memload : Signal qui indique que l'on charge une information de la RAM
            memstore : SIgnal qui indique que l'on stocke une information dans la RAM
        '''
        self.fetch=Signal()
        self.exec=Signal()
        self.load=Signal()
        self.store=Signal()
    
        self.memload=Signal()
        self.memstore=Signal()
        self.STI_LDI=Signal()
        self.AGEX=Signal()
    
    def elaborate(self, platform):
        '''
            Fonction qui permet de mettre en place la logique de RamCtrl
        '''
        m=Module()
    
        # Initialisation des variables memload et memstore
        m.d.comb+=self.memload.eq(self.fetch | ( self.load & self.exec) | (self.STI_LDI&self.AGEX))
        m.d.comb+=self.memstore.eq(self.store & self.exec)
        
        return m
    
