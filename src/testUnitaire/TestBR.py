import unittest
from nmigen import *
from nmigen.back.pysim import Simulator, Delay
import sys
sys.path.append("src")  # ou chemin absolu

from MainModule import MainModule



class TestADD(unittest.TestCase):
    def test_JSR(self):
        test_ld = [
            0X200b, #LD R0,nbr1
            0x0201, #BRp positf

            0x102f, #ADD R0,R0,15
            0x1031, # positf: ADD R0,R0,-15
            0x0805, # BRn negatif
            0x1261,# ADD R1,R1,1
            0x14a5,# ADD R2,R2,5
            0x1da2,# ADD R6,R6,2
            0x0e00,#finish :BR finish2
            0xf025,#finish2:HALT 
            0x5020,#negatif:AND R0,R0,0
            0x05fc,#BRz finish
            0x0001 #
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
            
            value=yield dut.registres.regR[0]

            self.assertEqual(value, 0, "BR")
            print("BR [OK]")

        sim.add_sync_process(process)
        sim.run()
            
    


if __name__ == "__main__":
    unittest.main()