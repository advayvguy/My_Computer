from my_computer.arithmetic.add8 import add8
from my_computer.chips.not8 import not8

def sub8(a, b):
    return add8(a, not8(b), 1)