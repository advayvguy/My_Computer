class Display:
    def __init__(self, wire, label=""):
        self.wire = wire
        self.label = label
        wire.connect(self)
        self.update()

    def update(self):
        print(self.label, int(self.wire.get()))