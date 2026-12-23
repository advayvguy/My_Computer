from memory_helpers import Recorder, settle

from my_computer.memory.event_queue import event_queue
from my_computer.memory.wire import Wire


def test_starts_at_0_unless_told_otherwise():
    assert Wire().get() == 0
    assert Wire(0).get() == 0
    assert Wire(1).get() == 1


def test_set_then_get():
    wire = Wire()
    for value in (1, 0, 1, 1, 0, 0):
        wire.set(value)
        assert wire.get() == value


def test_wires_are_independent():
    first, second = Wire(), Wire()
    first.set(1)
    assert (first.get(), second.get()) == (1, 0)


def test_each_wire_has_its_own_component_list():
    first, second = Wire(), Wire()
    Recorder(first)
    assert len(first.component_list) == 1
    assert second.component_list == []


def test_a_change_queues_every_component_in_order():
    wire = Wire()
    recorders = [Recorder(wire) for _ in range(3)]
    wire.set(1)
    assert list(event_queue.waiting) == recorders
    settle()


def test_the_same_value_queues_nothing():
    for start in (0, 1):
        wire = Wire(start)
        Recorder(wire)
        wire.set(start)
        assert len(event_queue.waiting) == 0


def test_set_only_queues_and_does_not_update():
    wire = Wire()
    recorder = Recorder(wire)
    wire.set(1)
    assert recorder.values == []
    settle()
    assert recorder.values == [1]


def test_connecting_does_not_queue_anything():
    Recorder(Wire(1))
    assert len(event_queue.waiting) == 0
