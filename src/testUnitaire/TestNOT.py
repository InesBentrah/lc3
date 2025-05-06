import unittest
from nmigen import *
from nmigen.back.pysim import Simulator, Delay
import sys
sys.path.append("src")  # ou chemin absolu

from MainModule import MainModule



class TestNot(unittest.TestCase):
    def test_NOT_simple(self):
        inst=[
            0x126a,
            0x927f,
            0x1261,
            0xf025 
        ]
    
        
        dut = MainModule(inst)

        sim = Simulator(dut)
        sim.add_clock(1e-6)

        def process():
            while(True):
                halt = yield dut.decodeIR.HALT
                if halt :
                    break
                yield
            
            value=yield dut.registres.regR[1].as_signed()

            self.assertEqual(value, -10, "nombre negatif")
            print("nombre negatif [OK]")

        sim.add_sync_process(process)
        sim.run()

if __name__ == "__main__":
    unittest.main()