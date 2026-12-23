import pytest

from my_computer.memory.event_queue import EventQueue, event_queue
from my_computer.memory.gates import Nand
from my_computer.memory.wire import Wire


class Step:
    """Writes its name to a log, then adds more components to the queue."""

    def __init__(self, name, log, queue=None, then=()):
        self.name = name
        self.log = log
        self.queue = queue
        self.then = then

    def update(self):
        self.log.append(self.name)
        for component in self.then:
            self.queue.add(component)


class Forever:
    def __init__(self, queue):
        self.queue = queue

    def update(self):
        self.queue.add(self)


def test_settling_an_empty_queue_is_fine():
    EventQueue().settle()


def test_first_in_first_out():
    queue, log = EventQueue(), []
    for name in "abcd":
        queue.add(Step(name, log))
    queue.settle()
    assert log == ["a", "b", "c", "d"]


def test_queue_is_empty_after_settling():
    queue = EventQueue()
    queue.add(Step("a", []))
    queue.settle()
    assert len(queue.waiting) == 0


def test_components_added_while_settling_go_to_the_back():
    queue, log = EventQueue(), []
    late = Step("late", log)
    queue.add(Step("a", log, queue, then=[late]))
    queue.add(Step("b", log))
    queue.settle()
    assert log == ["a", "b", "late"]


def test_the_same_component_can_wait_twice():
    queue, log = EventQueue(), []
    step = Step("a", log)
    queue.add(step)
    queue.add(step)
    queue.settle()
    assert log == ["a", "a"]


def test_exactly_max_steps_is_allowed():
    queue, log = EventQueue(), []
    for _ in range(5):
        queue.add(Step("a", log))
    queue.settle(max_steps=5)
    assert len(log) == 5


def test_never_settling_raises_and_empties_the_queue():
    queue = EventQueue()
    queue.add(Forever(queue))
    with pytest.raises(RuntimeError):
        queue.settle(max_steps=100)
    assert len(queue.waiting) == 0


def test_default_limit_also_stops_an_endless_loop():
    queue = EventQueue()
    queue.add(Forever(queue))
    with pytest.raises(RuntimeError):
        queue.settle()


def test_a_nand_feeding_itself_never_settles():
    loop = Wire()
    Nand(loop, Wire(1), loop)
    with pytest.raises(RuntimeError):
        event_queue.settle(max_steps=1000)


def test_queues_do_not_share_items():
    first, second = EventQueue(), EventQueue()
    first.add(Step("a", []))
    assert len(second.waiting) == 0
