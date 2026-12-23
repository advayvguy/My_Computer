from my_computer.memory.event_queue import event_queue
import time

class Clock:
    def __init__(self, wires, frequency=2):
        self.wires = wires
        self.current_state = 0
        self.frequency = frequency
        self.working = False
        for wire in self.wires:
            wire.set(0)

    def tick(self):
        event_queue.settle()
        self.current_state = 1 - self.current_state
        for wire in self.wires:
            wire.set(self.current_state)
        event_queue.settle()

    def run(self, on_tick=None):
        half_period = 1 / (2*self.frequency)
        self.working = True

        try:
            while self.working:
                began = time.perf_counter() #stopwatch
                self.tick()
                if on_tick is not None:
                    on_tick(self)
                remaining = half_period - (time.perf_counter() - began)
                if remaining > 0:
                    time.sleep(remaining)
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        self.working = False