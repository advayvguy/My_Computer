import importlib

import pytest
from memory_helpers import Recorder, settle

from my_computer.memory import mod_5_counter


@pytest.fixture
def counter():
    """The counter is built when its file is imported, so reload it fresh."""
    module = importlib.reload(mod_5_counter)
    settle()
    return module


def count(counter):
    return (counter.q0.get() + 2 * counter.q1.get() + 4 * counter.q2.get())


def test_starts_at_0(counter):
    assert count(counter) == 0


def test_counts_0_to_4_and_repeats(counter):
    for cycle in range(1, 101):
        counter.clk.tick()
        assert count(counter) == cycle % 5
        counter.clk.tick()
        assert count(counter) == cycle % 5, "changed on the falling edge"


def test_bar_outputs_are_always_opposite(counter):
    for _ in range(20):
        counter.clk.tick()
        assert counter.qb0.get() == 1 - counter.q0.get()
        assert counter.qb1.get() == 1 - counter.q1.get()
        assert counter.qb2.get() == 1 - counter.q2.get()


def test_clear_is_released_again_after_each_reset(counter):
    recorder = Recorder(counter.bottom)
    for _ in range(20):                 # 10 cycles, so 2 resets
        counter.clk.tick()
        assert counter.bottom.get() == 1
    assert recorder.values.count(0) == 2


def test_show_prints_once_per_cycle(counter, capsys):
    ticks = []

    def on_tick(clock):
        counter.show(clock)
        ticks.append(1)
        if len(ticks) == 14:
            clock.stop()

    counter.clk.frequency = 1000
    counter.clk.run(on_tick)
    printed = capsys.readouterr().out.split()
    assert printed == ["1", "2", "3", "4", "0", "1", "2"]
