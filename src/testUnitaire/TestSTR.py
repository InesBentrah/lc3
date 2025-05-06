import unittest
from nmigen import *
from nmigen.back.pysim import Simulator, Delay
import sys
sys.path.append("src")  # ou chemin absolu

from MainModule import MainModule



class TestLDR(unittest.TestCase):
    def test_STR_simple(self):
        test_ld_str = [
            0x2203,  # LD R1, value (charge une valeur dans R1)
            0x2403,  # LD R2, PTR (charge une adresse dans R2)
            0x7280,  # STR R1, R2, #0 (stocke R1 dans mem[R2])
            0xF025,  # HALT (fin du programme)
        
            0x5678,  # value (valeur à charger dans R1)
            0x0010   # PTR (adresse à charger dans R2)
            ]
    
        dut = MainModule(test_ld_str)  # Ton module qui charge les instructions

        sim = Simulator(dut)
        sim.add_clock(1e-6)

        def process():
            # Attendre que l'exécution termine (TRAP)
            while True:
                halt = yield dut.decodeIR.HALT
                if halt:
                    break
                yield

            # Vérification de la mémoire à l'adresse donnée par R2
            value_at_mem_0010 = yield dut.ram.data[0x0010].as_unsigned()  # On vérifie l'adresse contenue dans R2
            self.assertEqual(value_at_mem_0010, 0x5678, "STR should store R1 at mem[R2 + 0]")

            print("test_LD_STR [OK]")

        sim.add_sync_process(process)
    
        sim.run()

        
    
    
        

if __name__ == "__main__":
    unittest.main()