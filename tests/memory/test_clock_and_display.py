import time

import pytest
from memory_helpers import Recorder, make_wires, settle

from my_computer.memory.clock import Clock
from my_computer.memory.display import Display
from my_computer.memory.gates import Not
from my_computer.memory.wire import Wire


def test_clock_starts_low_even_if_the_wire_was_high():
    wire = Wire(1)
    clock = Clock([wire])
    assert (wire.get(), clock.current_state) == (0, 0)


def test_tick_flips_the_signal():
    wire = Wire()
    clock = Clock([wire])
    seen = []
    for _ in range(6):
        clock.tick()
        assert clock.current_state == wire.get()
        seen.append(wire.get())
    assert seen == [1, 0, 1, 0, 1, 0]


def test_tick_drives_every_wire():
    wires = make_wires(3)
    clock = Clock(wires)
    for expected in (1, 0, 1):
        clock.tick()
        assert [wire.get() for wire in wires] == [expected] * 3


def test_every_clock_wire_changes_before_anything_reacts():
    first, second = Wire(), Wire()
    seen = []

    class Watcher:
        def update(self):
            seen.append((first.get(), second.get()))

    first.connect(Watcher())
    second.connect(Watcher())
    Clock([first, second]).tick()
    assert seen == [(1, 1), (1, 1)]


def test_tick_settles_the_circuit():
    wire, out = Wire(), Wire()
    Not(wire, out)
    clock = Clock([wire])
    for expected in (0, 1, 0):
        clock.tick()
        assert out.get() == expected


def test_inputs_settle_before_the_clock_changes():
    clk, data, inverted = Wire(), Wire(), Wire()
    Not(data, inverted)
    seen = []

    class Watcher:
        def update(self):
            seen.append(inverted.get())

    clock = Clock([clk])
    clk.connect(Watcher())
    data.set(1)
    clock.tick()
    assert seen == [0]


def test_run_calls_on_tick_after_every_tick_until_stopped():
    wire = Wire()
    clock = Clock([wire], frequency=1000)
    seen = []

    def on_tick(running_clock):
        assert running_clock is clock
        seen.append(wire.get())
        if len(seen) == 6:
            clock.stop()

    clock.run(on_tick)
    assert seen == [1, 0, 1, 0, 1, 0]
    assert clock.working is False


@pytest.mark.parametrize("frequency", [10, 50])
def test_run_keeps_to_the_frequency(frequency):
    clock = Clock([Wire()], frequency=frequency)
    ticks = []

    def on_tick(_):
        ticks.append(1)
        if len(ticks) == 10:
            clock.stop()

    began = time.perf_counter()
    clock.run(on_tick)
    taken = time.perf_counter() - began
    expected = 10 / (2 * frequency)     # one cycle is two ticks
    assert expected * 0.95 <= taken <= expected + 0.5


def test_ctrl_c_stops_run_cleanly():
    clock = Clock([Wire()], frequency=1000)

    def press_ctrl_c(_):
        raise KeyboardInterrupt

    clock.run(press_ctrl_c)
    assert clock.working is False


def test_run_can_be_started_again():
    clock = Clock([Wire()], frequency=1000)
    count = []

    def on_tick(_):
        count.append(1)
        clock.stop()

    clock.run(on_tick)
    clock.run(on_tick)
    assert len(count) == 2


def test_display_prints_at_the_start_and_on_each_change(capsys):
    wire = Wire()
    Display(wire, "q")
    for value in (1, 1, 0):
        wire.set(value)
        settle()
    assert capsys.readouterr().out.splitlines() == ["q 0", "q 1", "q 0"]


def test_display_prints_true_and_false_as_1_and_0(capsys):
    Display(Wire(True), "a")
    Display(Wire(False), "b")
    assert capsys.readouterr().out.splitlines() == ["a 1", "b 0"]


def test_display_does_not_change_the_wire():
    wire = Wire(1)
    recorder = Recorder(wire)
    Display(wire)
    settle()
    assert wire.get() == 1 and recorder.values == []
