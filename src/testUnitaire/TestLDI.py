import unittest
from nmigen import *
from nmigen.back.pysim import Simulator, Delay
import sys
sys.path.append("src")  # ou chemin absolu

from MainModule import MainModule



class TestLDI(unittest.TestCase):
    def test_LDI_simple(self):
        ldi_simple = [
            0xA401,     # LDI R2, PTR (offset = +1)
            0xF025,     # TRAP
            0x0003,     # PTR -> contient ADDR (soit index 4)
            0x5678      # ADDR -> contient la valeur à charger
            ]
        dut = MainModule(ldi_simple)

        sim = Simulator(dut)
        sim.add_clock(1e-6)

        def process():
            while(True):
                halt = yield dut.decodeIR.HALT
                if halt :
                    break
                yield
            
            value=yield dut.registres.regR[2]
            #print(value)

            self.assertEqual(value, 0x5678, "SDI should load value at R2 ")
            print("test_LDI_SIMPLE [OK]")

        sim.add_sync_process(process)
        sim.run()
        
    
    def test_sti_succesive(self):
        ldi_successive = [
            0xA403,  # LDI R2, PTR1 (offset +2)
            0xA603,  # LDI R3, PTR2 (offset +3)
            0xA803,  # LDI R4, PTR3 (offset +4)
            0xF025,  # TRAP
            0x0007,  # PTR1 → ADDR1 (offset 7)
            0x0008,  # PTR2 → ADDR2
            0x0009,  # PTR3 → ADDR3
            0x1234,  # ADDR1
            0x5678,  # ADDR2
            0x9ABC   # ADDR3
            ]

        dut = MainModule(ldi_successive)

        sim = Simulator(dut)
        sim.add_clock(1e-6)

        def process():
            while(True):
                halt = yield dut.decodeIR.HALT
                if halt :
                    break
                yield
            
            value1=yield dut.registres.regR[2].as_unsigned()
            value2=yield dut.registres.regR[3].as_unsigned()
            value3=yield dut.registres.regR[4].as_unsigned()
            #print(value)

            self.assertEqual(value1, 0x1234, "STI should store R2 at mem[0x100]")
            self.assertEqual(value2, 0x5678, "STI should store R2 at mem[0x101]")
            self.assertEqual(value3, 0x9abc, "STI should store R2 at mem[0x102]")
            print("test_LDI_SUCCESIVE [OK]")

        sim.add_sync_process(process)
        
        sim.run()
        
        

if __name__ == "__main__":
    unittest.main()