from my_computer.gates.and_gate import and_gate
from my_computer.gates.nand_gate import nand_gate
from my_computer.gates.nor_gate import nor_gate
from my_computer.gates.not_gate import not_gate
from my_computer.gates.or_gate import or_gate
from my_computer.gates.xor_gate import xor_gate
from my_computer.gates.nand3_gate import nand3_gate

class Gate:
    def __init__(self, function, inputs, out):
        self.function = function
        self.inputs = inputs
        self.out = out
        for wire in inputs:
            wire.connect(self)
        self.update()

    def update(self):
        values = [wire.get() for wire in self.inputs]
        self.out.set(int(self.function(*values))) #unpacks the list


class Nand(Gate):
    def __init__(self, a, b, out):
        super().__init__(nand_gate, [a, b], out)


class Not(Gate):
    def __init__(self, a, out):
        super().__init__(not_gate, [a], out)


class And(Gate):
    def __init__(self, a, b, out):
        super().__init__(and_gate, [a, b], out)


class Or(Gate):
    def __init__(self, a, b, out):
        super().__init__(or_gate, [a, b], out)


class Nor(Gate):
    def __init__(self, a, b, out):
        super().__init__(nor_gate, [a, b], out)


class Xor(Gate):
    def __init__(self, a, b, out):
        super().__init__(xor_gate, [a, b], out)

class Nand3(Gate):
    def __init__(self, a, b, c, out):
        super().__init__(nand3_gate, [a, b, c], out)