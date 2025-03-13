from nmigen import *
from nmigen.back.pysim import *


class Alu(Elaboratable):
    def __init__(self):
        
        self.IR=Signal(unsigned(16))
        self.cst=Signal(unsigned(16))
        self.sr1=Signal(unsigned(16))
        self.sr2=Signal(unsigned(16))
        self.op=Signal(unsigned(2))
        self.useCst=Signal()
        
        
        self.res=Signal(unsigned(16))
        
    def elaborate(self,platform):
        
        m=Module()
        m.d.comb+=self.cst.eq(self.IR[0:5])
        m.d.comb+=self.useCst.eq(self.IR[5]) 
        m.d.comb+=self.op.eq(self.IR[14:16]) 
        
        with m.Switch(self.op):
            with m.Case(0):
                with m.If(self.useCst):
                    m.d.comb+=self.res.eq(self.cst + self.sr1)
                with m.Else():
                     m.d.comb+=self.res.eq(self.sr2 + self.sr1)
                     
            with m.Case(1):
                with m.If(self.useCst):
                    m.d.comb+=self.res.eq(self.cst & self.sr1)
                with m.Else():
                     m.d.comb+=self.res.eq(self.sr2 & self.sr1)
                     
            with m.Case(2):
                m.d.comb+=self.res.eq(~self.sr1)
                     
                    
        
        return m  
    