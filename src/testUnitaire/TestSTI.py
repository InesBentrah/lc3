import unittest
from nmigen import *
from nmigen.back.pysim import Simulator, Delay
import sys
sys.path.append("src")  # ou chemin absolu

from MainModule import MainModule



class TestSTI(unittest.TestCase):
    def test_sti_simple(self):
        instruction=[
            0x2405,  #LD R2, VALUE Charger une valeur dans R2
            0Xb402, # STI R2, PTR Stocker R2 dans l’adresse pointée par PTR
            0xa601, # LDI R3, PTR Charger la valeur stockée pour vérifier
            0xF025, # HALT . le programme termine
            0x0005, #PTR     .FILL ADDR     ; Adresse où la valeur doit être stockée
            0x0000, #ADDR    .BLKW 1        ; Emplacement mémoire réservé
            0x5678 #VALUE   .FILL x5678    ; Valeur à stocker
        ]
        dut = MainModule(instruction)

        sim = Simulator(dut)
        sim.add_clock(1e-6)

        def process():
            while(True):
                halt = yield dut.decodeIR.HALT
                if halt :
                    break
                yield
            
            value=yield dut.registres.regR[2].as_unsigned()
            #print(value)

            self.assertEqual(value, 0x5678, "STI should store R2 at indirect address")
            print("test_STI_SIMPLE [OK]")

        sim.add_sync_process(process)
        sim.run()
        
    
    def test_sti_succesive(self):
        hex_values = [
            0x240C, 0x260F, 0xB40E, 0x240A, 
            0x260D, 0xB40C, 0x2408, 0x260B, 
            0xB40A, 0x2406, 0x2609, 0xB408, 
            0xF025, 0x1234, 0x5678, 0x9ABC, 
            0xDEF0, 0x0100, 0x0101, 0x0102, 
            0x0103]

        dut = MainModule(hex_values)

        sim = Simulator(dut)
        sim.add_clock(1e-6)

        def process():
            while(True):
                halt = yield dut.decodeIR.HALT
                if halt :
                    break
                yield
            
            value1=yield dut.ram.data[0x100]
            value2=yield dut.ram.data[0x101]
            value3=yield dut.ram.data[0x102]
            value4=yield dut.ram.data[0x103]
            #print(value)

            self.assertEqual(value1, 0x1234, "STI should store R2 at mem[0x100]")
            self.assertEqual(value2, 0x5678, "STI should store R2 at mem[0x101]")
            self.assertEqual(value3, 0x9abc, "STI should store R2 at mem[0x102]")
            self.assertEqual(value4, 0xdef0, "STI should store R2 at mem[0x103]")
            print("test_STI_SUCCESIVE [OK]")

        sim.add_sync_process(process)
        
        
        sim.run()
        
        

if __name__ == "__main__":
    unittest.main()
