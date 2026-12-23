from my_computer.memory.bit import Bit

#just 8 bits in parallel 

class Register8:
    def __init__(self, load, data, clk, q, q_bar, clr_bar=None): #data and q are tuples
        #we need to set q 
        self.bit_list = tuple(Bit(load, data[i], clk, q[i], q_bar[i], clr_bar) for i in range(8))