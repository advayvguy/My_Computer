from my_computer.memory.chips import DMux4Way, Mux4Way8
from my_computer.memory.wire import Wire
from my_computer.memory.ram64 import Ram64

class Ram256:
    def __init__(self, load, data, address, clk, out, clr_bar=None): #address is 6 bit here
        d = tuple(Wire() for i in range(4))
        m = tuple(tuple(Wire() for j in range(8)) for i in range(4))

        outer_address = address[0:2]
        inner_address = address[2:8]

        #dmux - i, address, outputs
        #mux - self, options, address, out
        self.dmux = DMux4Way(load, outer_address, d)
        self.mux = Mux4Way8(m, outer_address, out)
    
        #we make the register connections
        #self, load, data, address, clk, out, clr_bar=None
        self.ram64s = tuple(Ram64(d[i], data, inner_address, clk, m[i], clr_bar) for i in range(4))