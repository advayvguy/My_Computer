from my_computer.memory.event_queue import event_queue

class Wire:
    def __init__(self, value=0):
        self.value = value
        self.component_list = []

    def set(self, value):
        if (value == self.value):
            return
        self.value = value
        for component in self.component_list:
            event_queue.add(component)

    def get(self):
        return self.value

    def connect(self, component):
        self.component_list.append(component)