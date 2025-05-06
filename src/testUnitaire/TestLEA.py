import unittest
from nmigen import *
from nmigen.back.pysim import Simulator, Delay
import sys
sys.path.append("src")  # ou chemin absolu

from MainModule import MainModule



class TestLEA(unittest.TestCase):
    def test_LEA_simple(self):
        
        #LEA R0,str
        #LDR R0,R0,0
        #str:   .STRINGZ "jhjhd"
        inst=[
            0xe002,
            0x6000,
            0xf025,
            0x006a,
            0x0068,
            0x006a,
            0x0068,
            0x0064,
            0x0000 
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
            
            value=yield dut.registres.regR[0].as_unsigned()

            self.assertEqual(value, 0x006a, "LEA")
            print("LEA [OK]")

        sim.add_sync_process(process)
        sim.run()

if __name__ == "__main__":
    unittest.main()