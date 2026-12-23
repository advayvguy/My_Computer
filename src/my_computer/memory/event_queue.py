from collections import deque

class EventQueue:
    def __init__(self):
        self.waiting = deque()

    def add(self, component):
        self.waiting.append(component)

    def settle(self, max_steps=500_000):
        steps = 0
        while self.waiting:
            if steps >= max_steps:
                self.waiting.clear()
                raise RuntimeError("Circuit did not settle")
            component = self.waiting.popleft()
            component.update()
            steps += 1

event_queue = EventQueue()