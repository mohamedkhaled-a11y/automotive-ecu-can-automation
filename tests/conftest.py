import uuid

import pytest

from src.can_test_client import open_receiver
from src.ecu_simulator import EcuSimulator


@pytest.fixture
def can_channel():
    return f"ecu-test-{uuid.uuid4()}"


@pytest.fixture
def ecu_and_receiver(can_channel):
    ecu = EcuSimulator(channel=can_channel)
    receiver = open_receiver(can_channel)
    ecu.start()
    yield ecu, receiver
    ecu.stop()
    receiver.shutdown()
