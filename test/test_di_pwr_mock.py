'''
Remote power button (di-pwr) tests that run without hardware.

A fake serial port emulates the K42x DIO card's shell transport:
every host byte is answered with ACK while a command frame is being
received, idle ACKs are answered with the next reply byte (or NACK when
nothing is pending), and GET/SET/RESET_DI_PWR follow the DIO firmware
(digital_io.c di_set_pwr_config / di_get_pwr_config / di_reset_pwr_config).

pip install pytest
python -m pytest -v test/test_di_pwr_mock.py
'''

import importlib.util
import os
import sys
from collections import deque

import pytest
from fastcrc import crc8

# Use the installed package if present, otherwise load ./src as "OnLogicM031Manager"
try:
    from OnLogicM031Manager import DioHandler
    from OnLogicM031Manager.command_set import Kinds, StatusTypes
except ImportError:
    _src = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src')
    _spec = importlib.util.spec_from_file_location(
        'OnLogicM031Manager', os.path.join(_src, '__init__.py'), submodule_search_locations=[_src])
    _pkg = importlib.util.module_from_spec(_spec)
    sys.modules['OnLogicM031Manager'] = _pkg
    _spec.loader.exec_module(_pkg)
    from OnLogicM031Manager import DioHandler
    from OnLogicM031Manager.command_set import Kinds, StatusTypes

SOF, ACK, NACK = 0x01, 0x0D, 0x07
DISABLED = 0xFF


class FakeDioPort:
    """Minimal stand-in for serial.Serial that behaves like the DIO card MCU."""

    def __init__(self):
        self.out = deque()          # bytes waiting for the host to read
        self.rx = []                # command frame being received
        self.reply = deque()        # reply frame waiting to be clocked out by host ACKs
        self.pin = DISABLED         # firmware user_config.pwr_trigger_pin
        self.state = DISABLED       # firmware user_config.pwr_trigger_state
        self.frames_seen = []       # raw command frames, for assertions
        self.force_status = None    # override set/reset status byte to test MCU rejection

    # --- serial.Serial API used by the library ----------------------------
    def write(self, data: bytes) -> None:
        for b in data:
            self._on_byte(b)

    def read(self, n: int = 1) -> bytes:
        return bytes(self.out.popleft() for _ in range(min(n, len(self.out))))

    def inWaiting(self) -> int:
        return len(self.out)

    def reset_input_buffer(self) -> None:
        self.out.clear()

    def reset_output_buffer(self) -> None:
        pass

    def close(self) -> None:
        pass

    # --- MCU side ------------------------------------------------------------
    def _on_byte(self, b: int) -> None:
        # Idle: ACK clocks out the next reply byte, or NACK if nothing is pending
        if not self.rx and b == ACK:
            self.out.append(self.reply.popleft() if self.reply else NACK)
            return
        # Start of a command frame, or a byte inside one: acknowledge it
        if self.rx or b == SOF:
            self.rx.append(b)
            self.out.append(ACK)
            if len(self.rx) >= 4 and len(self.rx) == 4 + self.rx[2]:
                frame, self.rx = bytes(self.rx), []
                self.frames_seen.append(frame)
                self._handle(frame)
            return
        self.out.append(NACK)

    def _handle(self, frame: bytes) -> None:
        length, kind, payload = frame[2], frame[3], frame[4:]
        assert frame[1] == crc8.smbus(frame[2:]), 'host sent a bad CRC'
        assert len(payload) == length

        if kind == Kinds.GET_DI_PWR:
            data = [self.pin, self.state]
        elif kind == Kinds.SET_DI_PWR:
            pin, state = payload
            if pin >= 8 or state > 1:
                data = [0xFF]                       # firmware rejects bad args
            else:
                self.pin, self.state = pin, state
                data = [0x00]
        elif kind == Kinds.RESET_DI_PWR:
            self.pin = self.state = DISABLED
            data = [0x00]
        else:
            raise AssertionError(f'unexpected kind 0x{kind:02X}')

        if self.force_status is not None and kind != Kinds.GET_DI_PWR:
            data = [self.force_status]

        body = bytes([len(data), kind, *data])
        self.reply.extend(bytes([SOF, crc8.smbus(body)]) + body)


@pytest.fixture
def dio():
    """DioHandler wired to the fake port, skipping the real claim()."""
    handler = DioHandler(serial_connection_label='FAKE')
    handler.port = FakeDioPort()
    handler.is_setup = True
    yield handler
    handler.release()


def test_command_codes():
    # Must match lpmcu-tool types.rs and the DIO firmware enum
    assert (Kinds.GET_DI_PWR, Kinds.SET_DI_PWR, Kinds.RESET_DI_PWR) == (0x54, 0x55, 0x56)


def test_default_is_disabled(dio):
    assert dio.get_di_pwr() is None


def test_set_then_get(dio):
    assert dio.set_di_pwr(3, 0) == StatusTypes.SUCCESS
    assert dio.get_di_pwr() == (3, 0)
    # The wire frame carries [pin, state] as payload
    set_frame = dio.port.frames_seen[-2]
    assert set_frame[2:] == bytes([2, Kinds.SET_DI_PWR, 3, 0])


def test_set_replaces_previous_binding(dio):
    dio.set_di_pwr(0, 1)
    dio.set_di_pwr(7, 0)
    assert dio.get_di_pwr() == (7, 0)


def test_reset(dio):
    dio.set_di_pwr(5, 1)
    assert dio.reset_di_pwr() == StatusTypes.SUCCESS
    assert dio.get_di_pwr() is None


def test_input_validation(dio):
    with pytest.raises(ValueError):
        dio.set_di_pwr(8, 0)
    with pytest.raises(ValueError):
        dio.set_di_pwr(0, 2)
    with pytest.raises(TypeError):
        dio.set_di_pwr('0', 0)
    # Nothing must reach the MCU when validation fails
    assert dio.port.frames_seen == []


def test_mcu_rejection(dio):
    dio.port.force_status = 0xFF
    assert dio.set_di_pwr(1, 1) == StatusTypes.MCU_REJECTED_COMMAND
    assert dio.reset_di_pwr() == StatusTypes.MCU_REJECTED_COMMAND


def test_bad_get_payload(dio):
    # Firmware should never report pin 9; the API must flag it, not return it
    dio.port.pin, dio.port.state = 9, 0
    assert dio.get_di_pwr() == StatusTypes.RECV_UNEXPECTED_PAYLOAD_ERROR
