"""Deterministic ECU simulator using python-can's in-process virtual bus."""
from __future__ import annotations

import threading
import time
from typing import Optional

import can


class EcuSimulator:
    """Transmit a periodic status frame on a python-can virtual channel."""

    def __init__(
        self,
        channel: str,
        arbitration_id: int = 0x100,
        period_s: float = 0.1,
        payload: bytes = bytes([0x01, 0x02, 0x03, 0x04, 0, 0, 0, 0]),
        send_wrong_id: bool = False,
    ) -> None:
        if not 0 < period_s:
            raise ValueError("period_s must be positive")
        if len(payload) > 8:
            raise ValueError("Classic CAN payload cannot exceed 8 bytes")
        self.channel = channel
        self.arbitration_id = arbitration_id
        self.period_s = period_s
        self.payload = payload
        self.send_wrong_id = send_wrong_id
        self._bus: Optional[can.BusABC] = None
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None

    def start(self) -> None:
        self._bus = can.Bus(interface="virtual", channel=self.channel)
        self._stop.clear()
        self._thread = threading.Thread(target=self._transmit_loop, daemon=True)
        self._thread.start()

    def _transmit_loop(self) -> None:
        assert self._bus is not None
        next_tx = time.monotonic()
        counter = 0
        while not self._stop.is_set():
            can_id = 0x555 if self.send_wrong_id else self.arbitration_id
            data = bytearray(self.payload)
            if data:
                data[0] = counter & 0xFF
            frame = can.Message(
                arbitration_id=can_id,
                data=bytes(data),
                is_extended_id=False,
            )
            try:
                self._bus.send(frame)
            except can.CanError:
                break
            counter += 1
            next_tx += self.period_s
            self._stop.wait(max(0, next_tx - time.monotonic()))

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=1.0)
        if self._bus is not None:
            self._bus.shutdown()
            self._bus = None
