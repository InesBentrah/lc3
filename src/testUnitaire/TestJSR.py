import unittest
from nmigen import *
from nmigen.back.pysim import Simulator, Delay
import sys
sys.path.append("src")  # ou chemin absolu

from MainModule import MainModule



class TestADD(unittest.TestCase):
    def test_JSR(self):
        test_ld = [
            0x4803, #JSR label
            0x12a1, #ADD R1,R2,1
            0x927f, #NOT R1,R1
            0x1261, #ADD R1,R1,1
            0x16e3, #ADD R3,R3,3
            0xF025,# HALT
            0x0032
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
            
            value=yield dut.registres.regR[3]
            value2=yield dut.registres.regR[7]

            self.assertEqual(value, 3, "JSR label ")
            self.assertEqual(value2, 1, "JSR label ")
        print("JSR [OK]")

        sim.add_sync_process(process)
        sim.run()
            
    def test_JSR2(self):
        test_ld = [
            0x4805, # JSR go
            0x16e3, # ADD R3,R3,3
            0xf025, # HALT
            0x12a1, # ADD R1,R2,1
            0x927f, # NOT R1,R1
            0x1261, # ADD R1,R1,1
            0x4ffa, # JSR label : go (saut en arrière)
            0x0032 
        ]
        dut = MainModule(test_ld)

        sim = Simulator(dut)
        sim.add_clock(1e-6)

        def process():
            while True:
                halt = yield dut.decodeIR.HALT
                if halt:
                    break
                yield

            value = yield dut.registres.regR[3]
            value2 = yield dut.registres.regR[7]

            self.assertEqual(value, 3, "JSR saut avant vers go")
            self.assertEqual(value2, 7, "JSR retour arrière vers label")
            print("JSR saut en arrière [OK]")

        sim.add_sync_process(process)
        sim.run()


if __name__ == "__main__":
    unittest.main()