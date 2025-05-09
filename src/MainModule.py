from nmigen import *
from nmigen.back.pysim import *
from rich import *
from rich.panel import Panel
from curses import *
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt, InvalidResponse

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
        m.d.comb+=registres.sr1.eq(decode.Dreg)
        m.d.comb+=registres.dr_sr.eq(
            Mux(decode.write_reg7, Const(7, 3), decode.Sreg)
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
        m.d.comb+=registres.dataIn.eq(writeval.RegIn)
        m.d.comb+=registres.writeReg.eq(self.writeReg)

        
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
    inst, lignes, addr_to_line = instructionsToTab('../test.asm')
    dut = MainModule(inst)
    sim = Simulator(dut)

    # Ajouter un signal d'horloge pour la simulation
    sim.add_clock(1e-6)

    console = Console()

    def demander_choix():
        while True:
            try:
                return Prompt.ask(
                    "[bold]Voulez-vous un parcours par cycles ou par instructions ?[/]",
                    choices=["cycles", "instructions"],
                    default="cycles",
                    console=console
                )
            except InvalidResponse:
                console.print("[red]✘ Entrée invalide ! Tapez 'cycles' ou 'instructions'.[/]")

    # Parcourir par cycles (False) ou par instructions (True)
    cycles_ou_instr = (demander_choix() == "instructions")

    # Définir le processus de simulation
    def proc():
        i = 0
        while True :
            if not cycles_ou_instr or i % 3 == 0:
                PC = yield dut.regPC.PC
                ligne_src = addr_to_line.get(PC, ".END")

                print(Panel(f"\nProchaine instruction : {ligne_src}\n", title=f"PC : {PC}", subtitle=f"Appuie sur Entrée pour passer à l'instruction suivante..."))
                input(f" ")
                
                fetch_val = yield dut.triclock.fetch
                execute_val = yield dut.triclock.execute
                AGEX_val = yield dut.triclock.AGEX
                negatif = yield dut.nzp.nzp[2]
                zero = yield dut.nzp.nzp[1]
                positif = yield dut.nzp.nzp[0]

                n = "[blink][on red]N[/][/]" if negatif else "N"
                z = "[blink][on orange3]Z[/][/]" if zero else "Z"
                p = "[blink][on green]P[/][/]" if positif else "P"

                fetch = "[blink][bold green]Fetch[/][/]" if fetch_val else "Fetch"             
                execute = "[blink][bold green]Execute[/][/]" if execute_val else "Execute"             
                AGEX = "[blink][bold green]AGEX[/][/]" if AGEX_val else "AGEX"             

                print(f"{fetch} / {execute} / {AGEX}")
                print(f"[bold]Drapeaux NZP :[/] {n}{z}{p}\n")
                table = Table(title="Évolution de la mémoire côté registres")
                table.add_column("Registres", justify="right", style="magenta")
                table.add_column("Valeur en hexadécimal", justify="right")
                table.add_column("Valeur en décimal", justify="right", style="cyan")
                for j, reg in enumerate(dut.registres.regR):  # On itere sur les registres
                    reg_val = yield reg  # Valeur du registre
                    table.add_row(f"[bold]R{j}[/]", f"{hex(reg_val)}", f"{reg_val}")
                    #print(f"R{j}: {hex(reg_val)}")
                
                console.print(table)
                print("\n")

                if ligne_src.strip().upper() == ".END" :
                    break
            i += 1
            yield Tick()

    # Ajouter le processus à la simulation
    sim.add_sync_process(proc)

    # Sauvegarder la simulation dans un fichier VCD
    with sim.write_vcd("tests/testMain.vcd"):
        sim.run()
