import unittest
from nmigen import *
from nmigen.back.pysim import Simulator, Delay
import sys
sys.path.append("src")  # ou chemin absolu

from MainModule import MainModule



class TestLDR(unittest.TestCase):
    def test_LDR_simple(self):
        test_ldr = [
            0x2202,   # LD R1, +2
            0x6641,   # LDR R3,R1, #1
            0xF025,   # TRAP
            0x0003,   # BASE
            0x9ABC    # valeur à charger à BASE + 1
        ]
        dut = MainModule(test_ldr)

        sim = Simulator(dut)
        sim.add_clock(1e-6)

        def process():
            while(True):
                halt = yield dut.decodeIR.HALT
                if halt :
                    break
                yield
            
            value=yield dut.registres.regR[3]

            self.assertEqual(value, 0x9ABC, "LDR load value at R3")
            print("test_LDR_SIMPLE [OK]")

        sim.add_sync_process(process)
        with sim.write_vcd("testLDR.vcd"):
            sim.run()
        
    
    
        

if __name__ == "__main__":
    unittest.main()