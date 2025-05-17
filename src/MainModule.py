from nmigen import *
from nmigen.back.pysim import *
from rich import *
from rich.panel import Panel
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

'''
    Classe MainModule : classe permettant de gérer les 
    interactions entre les différents modules.
    regPC : registre contenant l'instruction courante.
    decodeIR : module permettant de décoder l'instruction et de générer des signaux pour informer le(s) module(s) responsable(s) de son exécution.
    trickClock : module permettant de contrôler les différentes étapes de l'exécution :
        FETCH : étape de récupération d’une nouvelle instruction.
        AGEX : étape permettant aux instructions utilisant un adressage intermédiaire de récupérer leur adresse intermédiaire.
        EXECUTE : étape d’exécution de l’instruction.
    ramctrl : module permettant de signaler à la RAM les opérations de lecture et d’écriture.
    ram : module gérant l’écriture et la lecture en mémoire.
    alu : module permettant d’effectuer les instructions arithmétiques (ADD, NOT, AND).
    registres : module gérant les 8 registres généraux du LC-3 (R0 à R7).
    writeReg : signal relié au module decodeIR indiquant si l’instruction courante écrit dans un registre.
    writeVal : module fournissant les données à écrire dans un registre ou en mémoire.
    nzp : module permettant de tester si l’une des conditions NZP (Negative, Zero, Positive) est vérifiée.
    regPC : module permettant de gérer la valeur du Program Counter, utile pour les instructions de saut.
    GetAddr : module indiquant l’adresse mémoire à lire ou à écrire.
'''
class MainModule(Elaboratable):
    def __init__(self,data):
        
        self.regIR=Signal(unsigned(16))
        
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

if __name__ == "__main__":
    console = Console()

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    PROJECT_ROOT = os.path.dirname(BASE_DIR)
    ASSEMBLEUR_DIR = os.path.join(PROJECT_ROOT, "assembleur")

    def choisir_fichier_asm(dossier=ASSEMBLEUR_DIR):
        fichiers = [f for f in os.listdir(dossier) if f.endswith(".asm")]
        if not fichiers:
            console.print(f"[red]✘ Aucun fichier .asm trouvé dans le dossier '{dossier}'[/]")
            exit(1)

        console.print("[bold green]Fichiers disponibles :[/]")
        for i, fichier in enumerate(fichiers, start=1):
            console.print(f"  {i}. {fichier}")

        while True:
            try:
                choix = int(Prompt.ask("[bold]Entrez le numéro du fichier à charger[/]", default="1", console=console))
                if 1 <= choix <= len(fichiers):
                    return os.path.join(dossier, fichiers[choix - 1])
                else:
                    console.print("[red]✘ Numéro invalide. Essayez encore.[/]")
            except ValueError:
                console.print("[red]✘ Entrée invalide. Entrez un nombre.[/]")

    asm_file = choisir_fichier_asm()
    inst, lignes, addr_to_line = instructionsToTab(asm_file)
    dut = MainModule(inst)
    sim = Simulator(dut)

    # Ajouter un signal d'horloge pour la simulation
    sim.add_clock(1e-6)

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

                if not cycles_ou_instr :
                    print(f"{fetch} / {execute} / {AGEX}")
                print(f"[bold]Drapeaux NZP :[/] {n}{z}{p}\n")
                table = Table(title="Évolution de la mémoire côté registres")
                table.add_column("Registres", justify="right", style="magenta")
                table.add_column("Valeur en hexadécimal", justify="right")
                table.add_column("Valeur en décimal", justify="right", style="cyan")
                for j, reg in enumerate(dut.registres.regR):  # On itere sur les registres
                    reg_val = yield reg  # Valeur du registre
                    table.add_row(f"[bold]R{j}[/]", f"{hex(reg_val)}", f"{reg_val}")
                
                console.print(table)
                print("\n")

                if ligne_src.strip().upper() == ".END" :
                    break
            i += 1
            yield Tick()

    # Ajouter le processus à la simulation
    sim.add_sync_process(proc)

    VCD_PATH = os.path.join(PROJECT_ROOT, "src/tests", "testMain.vcd")

    # Sauvegarder la simulation dans un fichier VCD
    with sim.write_vcd(VCD_PATH):
        sim.run()
