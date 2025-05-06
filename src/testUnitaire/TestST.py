import unittest
from nmigen import *
from nmigen.back.pysim import Simulator, Delay
import sys
sys.path.append("src")  # ou chemin absolu

from MainModule import MainModule



class TestST(unittest.TestCase):
    def test_ST_simple(self):
        test_st = [
            0x2202,   # LD R1, +2
            0x3202,   # ST R1, +2
            0xF025,   # HALT
            0x5678,   # valeur à charger
            0x0000    # emplacement mémoire (sera écrasé)
            ]
        dut = MainModule(test_st)

        sim = Simulator(dut)
        sim.add_clock(1e-6)

        def process():
            while(True):
                halt = yield dut.decodeIR.HALT
                if halt :
                    break
                yield
            
            value=yield dut.ram.data[4].as_unsigned()

            self.assertEqual(value, 0x5678, "st store 5678 at mem[4]")
            print("test_ST_SIMPLE [OK]")

        sim.add_sync_process(process)
        sim.run()
        
    
    
        

if __name__ == "__main__":
    unittest.main()