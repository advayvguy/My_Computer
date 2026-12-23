from my_computer.memory.chips import DMux8Way, Mux8Way8
from my_computer.memory.wire import Wire
from my_computer.memory.ram8 import Ram8

class Ram64:
    def __init__(self, load, data, address, clk, out, clr_bar=None): #address is 6 bit here
        d = tuple(Wire() for i in range(8))
        m = tuple(tuple(Wire() for j in range(8)) for i in range(8))

        outer_address = address[0:3]
        inner_address = address[3:6]

        #dmux - i, address, outputs
        #mux - self, options, address, out
        self.dmux = DMux8Way(load, outer_address, d)
        self.mux = Mux8Way8(m, outer_address, out)
    
        #we make the register connections
        #self, load, data, address, clk, out, clr_bar=None
        self.ram8s = tuple(Ram8(d[i], data, inner_address, clk, m[i], clr_bar) for i in range(8))