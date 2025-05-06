import unittest
from nmigen import *
from nmigen.back.pysim import Simulator, Delay
import sys
sys.path.append("src")  # ou chemin absolu

from MainModule import MainModule



class TestLD(unittest.TestCase):
    def test_LD_simple(self):
        test_ld = [
            0x2201,   # LD R1, +1
            0xF025,   # HALT
            0x1234    # .FILL
            ]
        dut = MainModule(test_ld)

        sim = Simulator(dut)
        sim.add_clock(1e-6)

        def process():
            while(True):
                halt = yield dut.decodeIR.HALT
                if halt :
                    break
                yield
            
            value=yield dut.registres.regR[1]

            self.assertEqual(value, 0x1234, "LD load value at R2")
            print("test_LD_SIMPLE [OK]")

        sim.add_sync_process(process)
        sim.run()
        
    
    
        

if __name__ == "__main__":
    unittest.main()