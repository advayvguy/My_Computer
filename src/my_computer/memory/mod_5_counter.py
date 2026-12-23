#beauty of a single thread :))) -> no race conditions

from my_computer.memory.jkff import JKFF
from my_computer.memory.clock import Clock
from my_computer.memory.wire import Wire
from my_computer.memory.gates import Nand

j1 = Wire(1)
j2 = Wire(1)
j3 = Wire(1)
k1 = Wire(1)
k2 = Wire(1)
k3 = Wire(1)
clk_wire = Wire()

q0 = Wire()
q1 = Wire()
q2 = Wire()

qb0 = Wire()
qb1 = Wire()
qb2 = Wire()

clk = Clock([clk_wire])

bottom = Wire()

Nand(q0, q2, bottom)

jk1 = JKFF(j1, k1, clk_wire, q0, qb0, clr_bar=bottom)
jk2 = JKFF(j2, k2, qb0, q1, qb1, clr_bar=bottom)
jk3 = JKFF(j3, k3, qb1, q2, qb2, clr_bar=bottom)

#display
def show(clock):
    if clock.current_state == 1:
        print(q0.get() + 2*q1.get() + 4*q2.get())


if __name__ == "__main__":
    clk.run(show)