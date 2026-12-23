import pytest

from my_computer.memory.event_queue import event_queue


@pytest.fixture(autouse=True)
def clean_event_queue():
    """Every test starts with an empty queue and must leave it empty."""
    event_queue.waiting.clear()
    yield
    leftover = len(event_queue.waiting)
    event_queue.waiting.clear()
    assert leftover == 0, f"{leftover} updates were left in the event queue"
