"""Automated tests for ECU periodic CAN status messages."""
import time

import can
import pytest

from src.can_test_client import open_receiver, receive_matching
from src.ecu_simulator import EcuSimulator

EXPECTED_ID = 0x100
EXPECTED_PERIOD_S = 0.100
PERIOD_TOLERANCE_S = 0.010


def test_tc001_ecu_status_message_is_received(ecu_and_receiver):
    _, receiver = ecu_and_receiver
    msg = receive_matching(receiver, EXPECTED_ID, timeout_s=0.5)
    assert msg is not None, f"Expected CAN ID 0x{EXPECTED_ID:X} was not received"


def test_tc002_status_message_has_expected_payload_length(ecu_and_receiver):
    _, receiver = ecu_and_receiver
    msg = receive_matching(receiver, EXPECTED_ID, timeout_s=0.5)
    assert msg is not None, "No status message received"
    assert msg.dlc == 8, f"Expected DLC 8, received {msg.dlc}"


def test_tc003_status_message_period_is_100ms(ecu_and_receiver):
    _, receiver = ecu_and_receiver
    timestamps = []
    deadline = time.monotonic() + 1.0
    while len(timestamps) < 5 and time.monotonic() < deadline:
        msg = receiver.recv(timeout=0.2)
        if msg is not None and msg.arbitration_id == EXPECTED_ID:
            timestamps.append(msg.timestamp)

    assert len(timestamps) >= 5, "Not enough status messages received to measure cycle time"
    periods = [b - a for a, b in zip(timestamps, timestamps[1:])]
    for period in periods:
        assert abs(period - EXPECTED_PERIOD_S) <= PERIOD_TOLERANCE_S, (
            f"Expected {EXPECTED_PERIOD_S * 1000:.0f} ms ± "
            f"{PERIOD_TOLERANCE_S * 1000:.0f} ms, got {period * 1000:.2f} ms"
        )


def test_tc004_missing_message_is_detected(can_channel):
    receiver = open_receiver(can_channel)
    try:
        msg = receive_matching(receiver, EXPECTED_ID, timeout_s=0.2)
        assert msg is None, "Unexpected status message received while ECU simulator was stopped"
    finally:
        receiver.shutdown()


def test_tc005_unexpected_can_id_is_not_accepted(can_channel):
    ecu = EcuSimulator(channel=can_channel, send_wrong_id=True)
    receiver = open_receiver(can_channel)
    ecu.start()
    try:
        msg = receive_matching(receiver, EXPECTED_ID, timeout_s=0.35)
        assert msg is None, "Unexpectedly received expected CAN ID from wrong-ID simulator"
    finally:
        ecu.stop()
        receiver.shutdown()
