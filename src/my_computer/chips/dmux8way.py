from my_computer.chips.dmux import dmux
from my_computer.chips.dmux4way import dmux4way

def dmux8way(i, sel0, sel1, sel2):
    output_a = dmux(i, sel2)[0]
    output_b = dmux(i, sel2)[1]

    return (dmux4way(output_a, sel0, sel1) + dmux4way(output_b, sel0, sel1))