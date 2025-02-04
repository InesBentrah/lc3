from nmigen import *
from nmigen.sim import *
from decodeIR import DecodeIR 
import re

class MainModule(Elaboratable):
    def __init__(self):
        self.pc=Signal(unsigned(16))
        self.fetch=Signal()
        self.execute=Signal()
        self.regClock=Signal()
        self.decodeIR=DecodeIR()
        self.RegIR=Signal(unsigned(16))
        self.STOP=Signal()


    def elaborate(self,platform):

        m=Module()
        #Création d'une horloge sur front descendant
        sync=ClockDomain("sync",clk_edge="neg")
        m.domains+=sync
        # l'horloge sera divise en deux horloge  
        # une pour recuperer l'instruction depuis le memoire et l'autre permet execution de la commande
        m.d.sync+=self.regClock.eq(~self.regClock)
        m.d.comb+=self.fetch.eq(~self.regClock & ClockSignal("sync"))
        m.d.comb+=self.execute.eq(self.regClock & ClockSignal("sync"))
       


        return m


if __name__ == "__main__":

    tabInstr=[]
       
    with open("test.mem","r") as f:
        for ligne in f:
            tabInstr.extend(ligne.split())

    print(tabInstr)


    dut =MainModule()
    sim= Simulator(dut)

    sim.add_clock(1e-6)

    def proc():
        while  not (yield dut.STOP) and (yield dut.pc) <len(tabInstr):
            if (yield dut.fetch):
                yield dut.RegIR.eq(int(tabInstr[ (yield dut.pc)],16))
                yield dut.pc.eq( (yield dut.pc) +1)
            elif ( yield dut.execute):
                print("execution ...")
                
                
            yield Tick()
        
    sim.add_sync_process(proc)
    with sim.write_vcd("test.vcd","test.gtkw"):
        sim.run()




        









