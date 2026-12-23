from my_computer.gates.xor_gate import xor_gate

def xor8(t1, t2):
    return (
        xor_gate(t1[0],t2[0]),
        xor_gate(t1[1],t2[1]),
        xor_gate(t1[2],t2[2]),
        xor_gate(t1[3],t2[3]),
        xor_gate(t1[4],t2[4]),
        xor_gate(t1[5],t2[5]),
        xor_gate(t1[6],t2[6]),
        xor_gate(t1[7],t2[7]),
    )