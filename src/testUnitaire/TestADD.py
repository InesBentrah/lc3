import unittest
from nmigen import *
from nmigen.back.pysim import Simulator, Delay
import sys
sys.path.append("src")  # ou chemin absolu

from MainModule import MainModule



class TestADD(unittest.TestCase):
    def test_ADD_simple(self):
        test_ld = [
            0x1261, #ADD R1,R1,1
            0x14a2, #ADD R2,R2,2
            0x16e3, #ADD R3,R3,3
            0x1924, #ADD R4,R4,4
            0x1b65, #ADD R5,R5,5
            0x1da6, #ADD R6,R6,6
            0X1fe7, #ADD R7,R7,7
            0xf025 
            
            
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
            
            value1=yield dut.registres.regR[1]
            value2=yield dut.registres.regR[2]
            value3=yield dut.registres.regR[3]
            value4=yield dut.registres.regR[4]
            value5=yield dut.registres.regR[5]
            value6=yield dut.registres.regR[6]
            value7=yield dut.registres.regR[7]

            self.assertEqual(value1, 1, "ADD R1")
            self.assertEqual(value2, 2, "ADD R2")
            self.assertEqual(value3, 3, "ADD R3")
            self.assertEqual(value4, 4, "ADD R4")
            self.assertEqual(value5, 5, "ADD R5")
            self.assertEqual(value6, 6, "ADD R6")
            self.assertEqual(value7, 7, "ADD R7")
            print("test_ADD_SIMPLE [OK]")

        sim.add_sync_process(process)
        sim.run()
        
    def test_ADD_negatif(self):
        test_ld = [
            0x1261, # ADD R1,R1,1
            0x14b0, #  ADD R2,R2,-16
            0x1242, #ADD R1,R1,R2
            0xf025 
            
            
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
            
            value1=yield dut.registres.regR[1]
            

            self.assertEqual(value1, -15, "ADD R1")
           
            print("test_ADD_NEGATIF [OK]")

        sim.add_sync_process(process)
        sim.run()

if __name__ == "__main__":
    unittest.main()