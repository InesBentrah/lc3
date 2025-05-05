from nmigen import *
from nmigen.back.pysim import *
from nmigen.hdl.mem import *

depth_memory=286
width_memory=16

'''
    RAM est une classe simulant une mémoire à écriture et lecture.
'''

class Ram(Elaboratable):
    def __init__(self, data):
        '''
            Constructeur de la RAM.
            data : Objet Memory qui contiendra la liste de toutes les instructions
            r_adr : Signal sur 16 bits qui contiendra l'instruction lue
            dat_r : Signal sur 4 bits qui contiendra l'adresse de l'instruction lue
            w_adr : Signal sur 16 bits qui contiendra l'instruction à écrire
            we : Signal qui indiquera 
            load : Signal qui indiquera un chargement               
            save : Signal qui indiquera si l'on sauvegarde une valeur dans un regsitre
        '''
        self.data=Memory(width=width_memory,depth=depth_memory,init=data)
        self.r_adr=Signal(16)
        self.dat_r = Signal(16)

        self.data_w=Signal(16)
        self.w_adr=Signal(16)
        self.we=Signal()

        self.load=Signal()
        self.save=Signal()
        self.fetch=Signal()
        
    def elaborate(self,platform):
        '''
          Fonction qui définira la logique de la RAM.  
        '''
        m=Module()
        
        # Ajout des ports de lectures et écriture dans leurs domaines respectifs
        rdport=self.data.read_port(domain="clock")
        wrport=self.data.write_port(domain="memst")
        
        # Définition des sous-modules
        m.submodules.rdport =rdport
        m.submodules.wrport=wrport
        
        # Déclaration de l'horloge
        clock=ClockDomain(name="clock",clk_edge="pos")
        m.domains+=clock
        
        m.d.comb+=ClockSignal("clock").eq(self.load)
        

        # Initialisation des variables de la classe
        m.d.comb+=rdport.addr.eq(self.r_adr)
        m.d.comb+=self.dat_r.eq(rdport.data)
        
        # Sur un front descendant, le chargement des données intermédiaires est déclenché, 
        # tandis que leur utilisation peut se faire sur le front montant suivant.
    
        memst=ClockDomain(name="memst",clk_edge="pos")
        m.domains+=memst
        m.d.comb+=ClockSignal("memst").eq(self.save)
        m.d.comb+=wrport.addr.eq(self.w_adr)
        m.d.comb+=wrport.data.eq(self.data_w)
        m.d.comb+=wrport.en.eq(self.save)
    
        return m
    



