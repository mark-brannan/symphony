"""Runs src/dip_gate.h, built for the host: which A1 readings are sent."""

import ctypes
import pathlib
import subprocess

import pytest

HERE = pathlib.Path(__file__).resolve().parent
STEP_MS = 50


@pytest.fixture(scope="module")
def gate_lib(tmp_path_factory):
    so = tmp_path_factory.mktemp("gate") / "libgate.so"
    subprocess.run(
        ["g++", "-std=c++17", "-shared", "-fPIC", "-Wall", "-Werror",
         f"-I{HERE.parent.parent / 'src'}", str(HERE / "dip_shim.cpp"), "-o", str(so)],
        check=True,
    )
    lib = ctypes.CDLL(str(so))
    lib.gate_new.restype = ctypes.c_void_p
    lib.gate_free.argtypes = [ctypes.c_void_p]
    lib.gate_update.argtypes = [ctypes.c_void_p, ctypes.c_float, ctypes.c_uint32]
    return lib


# The second start puts the millisecond counter's wrap inside the test.
@pytest.fixture(params=[0, 2**32 - 3000])
def feed(gate_lib, request):
    gate = gate_lib.gate_new()
    now = request.param

    def run(volts, seconds):
        """Hold a voltage; return how many readings were sent."""
        nonlocal now
        sent = 0
        for _ in range(round(seconds * 1000 / STEP_MS)):
            sent += gate_lib.gate_update(gate, volts, now & 0xFFFFFFFF)
            now += STEP_MS
        return sent

    yield run
    gate_lib.gate_free(gate)


def test_steady_voltage_goes_out_twice_a_second(feed):
    assert feed(12.6, 10) == 20


def test_every_reading_of_a_crank_goes_out(feed):
    feed(12.6, 5)
    assert feed(10.5, 3) == 60


def test_the_two_seconds_after_a_crank_go_out_then_it_slows(feed):
    feed(12.6, 5)
    feed(10.5, 1)
    assert feed(12.6, 2) == 40
    assert feed(12.6, 10) <= 22


def test_a_second_try_within_two_seconds_stays_fast(feed):
    feed(12.6, 5)
    feed(10.5, 1)
    assert feed(12.6, 1.5) == 30
    assert feed(10.5, 1) == 20
    assert feed(12.6, 2) == 40


def test_a_second_try_after_two_seconds_is_caught_at_once(feed):
    feed(12.6, 5)
    feed(10.5, 1)
    feed(12.6, 2.5)
    assert feed(10.5, 1) == 20


def test_a_small_sag_stays_slow(feed):
    feed(12.6, 5)
    assert feed(12.2, 5) == 10


def test_a_lasting_drop_slows_after_thirty_seconds(feed):
    feed(12.6, 5)
    assert feed(11.0, 30) == 600
    assert feed(11.0, 10) <= 22


def test_a_later_start_is_caught_again(feed):
    feed(12.6, 5)
    feed(10.5, 1)
    feed(12.6, 10)
    assert feed(10.5, 1) == 20
