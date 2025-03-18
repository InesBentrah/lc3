from nmigen import *
from nmigen.back.pysim import *
from nmigen.hdl.mem import *

depth_memory=256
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
            PC : Signal sur 16 bits contenant l'adresse de l'instruction courante
        '''
        self.data=Memory(width=width_memory,depth=depth_memory,init=data)
        self.r_adr=Signal(16)
        self.dat_r = Signal(16)

        self.data_w=Signal(16)
        self.w_adr=Signal(16)
        self.we=Signal()

        self.load=Signal()
        self.save=Signal()
        self.PC=Signal(unsigned(16))
        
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
        clock=ClockDomain(name="clock",clk_edge="neg")
        m.domains+=clock
        
        m.d.comb+=ClockSignal("clock").eq(self.load)

        # Initialisation des variables de la classe
        m.d.comb+=self.r_adr.eq(self.PC)
        m.d.comb+=rdport.addr.eq(self.r_adr)
        m.d.comb+=self.dat_r.eq(rdport.data)
          
        memst=ClockDomain(name="memst",clk_edge="pos")
        m.domains+=memst
        m.d.comb+=ClockSignal("memst").eq(self.save)
        m.d.comb+=wrport.addr.eq(self.w_adr)
        m.d.comb+=wrport.data.eq(self.data_w)
        m.d.comb+=wrport.en.eq(self.save)
    
        return m
    
def rom_read_ut( rom, address ):
  # Set address, and wait a tick.
  
  yield rom.r_adr.eq( address )
  yield Tick()
  
  # Done. Check the result after combinatorial logic settles.
  yield Settle()
  actual = yield rom.dat_r
  addr=yield rom.r_adr

  print(f"Lecture @ {address} precedent: {hex(actual)} adr: { addr}")


def ram_write_ut( rom, address,data):
  # Set address, and wait a tick.
  
  yield rom.w_adr.eq(address)
  yield rom.data_w.eq(data)
  yield rom.we.eq(1)

  yield Tick()
  yield Settle()

  yield rom.we.eq(0)

  yield Tick()
  yield Settle()


  actual = yield rom.wrport.data
    
if __name__=="__main__":

    dut= Ram([0x1111,0x2222])
    sim=Simulator(dut)
    sim.add_clock(1e-6)
    def proc():
        yield from rom_read_ut(dut,1)
        yield Tick()
        yield Settle()
        data= yield dut.rdport.data

        print(f"data_lue_au adresse 1 : {hex(data)}")

        yield from ram_write_ut(dut,3,0x3333)
        yield Tick()
        yield Settle()

        yield from rom_read_ut(dut,3)
        yield Tick()
        yield Settle()
        data= yield dut.rdport.data

        print(f"data_lue_au adresse : {hex(data)}")
        yield Tick()
        data= yield dut.rdport.data
        print(f"data_lue_au adresse : {hex(data)}")


     # Ajouter le processus à la simulation
    sim.add_sync_process(proc)

    # Sauvegarder la simulation dans un fichier VCD
    with sim.write_vcd("tests/testRAM.vcd"):
        sim.run()


