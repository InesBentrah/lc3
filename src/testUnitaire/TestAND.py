import unittest
from nmigen import *
from nmigen.back.pysim import Simulator, Delay
import sys
sys.path.append("src")  # ou chemin absolu

from MainModule import MainModule


class TestADD(unittest.TestCase):
    def test_ADD_simple(self):
        test_add = [
            0x126f, #ADD R1,R1,15
            0x5461, #AND R2,R1,1
            0x5662, #AND R3,R1,2
            0x5863, #AND R4,R1,3
            0x5a64, #AND R5,R1,4
            0x5c65, #AND R6,R1,5
            0X5e66, #AND R7,R1,6
            0xf025 
            
            
            ]
        dut = MainModule(test_add)

        sim = Simulator(dut)
        sim.add_clock(1e-6)

        def process():
            while(True):
                halt = yield dut.decodeIR.HALT
                if halt :
                    break
                yield
            
            value1=yield dut.registres.regR[1]
            value2=yield dut.registres.regR[2]
            value3=yield dut.registres.regR[3]
            value4=yield dut.registres.regR[4]
            value5=yield dut.registres.regR[5]
            value6=yield dut.registres.regR[6]
            value7=yield dut.registres.regR[7]

            self.assertEqual(value1, 15, "AND R1")
            self.assertEqual(value2, 1, "AND R2")
            self.assertEqual(value3, 2, "AND R3")
            self.assertEqual(value4, 3, "AND R4")
            self.assertEqual(value5, 4, "AND R5")
            self.assertEqual(value6, 5, "AND R6")
            self.assertEqual(value7, 6, "AND R7")
            print("test_AND_SIMPLE [OK]")

        sim.add_sync_process(process)
        sim.run()

if __name__ == "__main__":
    unittest.main()