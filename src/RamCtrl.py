from nmigen import *
from nmigen.back.pysim import *

class RamCtrl(Elaboratable):
    
    
    def __init__(self):
        self.fetch=Signal()
        self.exec=Signal()
        self.load=Signal()
        self.store=Signal()
    
        self.memload=Signal()
        self.memstore=Signal()
    

    def elaborate(self, platform):
        m=Module()
    
        m.d.comb+=self.memload.eq(self.fetch | (self.load & self.exec))
        m.d.comb+=self.memstore.eq(self.exec | (self.store & self.exec))
        
        return m
    
