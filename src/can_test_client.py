"""Helpers used by the automated CAN communication tests."""
import can


def open_receiver(channel: str) -> can.BusABC:
    """Open a second endpoint on the same virtual CAN channel."""
    return can.Bus(interface="virtual", channel=channel)


def receive_matching(bus: can.BusABC, arbitration_id: int, timeout_s: float):
    """Receive the first frame with the requested CAN ID before timeout."""
    deadline_message = None
    import time

    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        msg = bus.recv(timeout=max(0, deadline - time.monotonic()))
        if msg is None:
            break
        if msg.arbitration_id == arbitration_id:
            deadline_message = msg
            break
    return deadline_message
