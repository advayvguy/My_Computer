#rom - program -> 8 instructions, each a tuple of 16 bits
#address -> 3 wires, out -> 16 wires
from my_computer.memory.chips import Mux8Way8, Mux4Way8
from my_computer.memory.wire import Wire


class Rom8:
    def __init__(self, program, address, out):
        #one fixed wire for every bit of the program
        self.cells = tuple(tuple(Wire(bit) for bit in instruction) for instruction in program)

        left = tuple(cell[0:8] for cell in self.cells)
        right = tuple(cell[8:16] for cell in self.cells)

        self.mux1 = Mux8Way8(left, address, out[0:8])
        self.mux2 = Mux8Way8(right, address, out[8:16])

class Rom64:
    def __init__(self, program, address, out):
        self.int_out = tuple(tuple(Wire() for j in range(16)) for i in range(8))
        inner_address = address[3:6]
        outer_address = address[0:3]
        self.rom8s = tuple(Rom8(program[8*i:8*i + 8], inner_address, self.int_out[i]) for i in range(8))

        left = tuple(group[0:8] for group in self.int_out)
        right = tuple(group[8:16] for group in self.int_out)

        self.mux1 = Mux8Way8(left, outer_address, out[0:8])
        self.mux2 = Mux8Way8(right, outer_address, out[8:16])

class Rom256:
    def __init__(self, program, address, out):
        if (len(program) > 256):
            raise ValueError("program is longer than 256 instructions")

        #adding empty instructions
        empty = (0,) * 16
        program = tuple(program) + (empty,) * (256 - len(program)) #fill in the instructions

        self.int_out = tuple(tuple(Wire() for j in range(16)) for i in range(4))
        inner_address = address[2:8]
        outer_address = address[0:2]
        self.rom8s = tuple(Rom64(program[64*i:64*i + 64], inner_address, self.int_out[i]) for i in range(4))

        left = tuple(group[0:8] for group in self.int_out)
        right = tuple(group[8:16] for group in self.int_out)

        self.mux1 = Mux4Way8(left, outer_address, out[0:8])
        self.mux2 = Mux4Way8(right, outer_address, out[8:16])