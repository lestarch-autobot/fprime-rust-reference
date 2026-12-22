""" rust_reference_integration_test.py:

Integration tests of the reference deployment's Rust components (RustCounter, RustMonitor, RollingStats) and of the
C++ Relay between them, through the GDS.
"""

import pytest

DEPLOYMENT = "ReferenceDeployment"
COUNTER = f"{DEPLOYMENT}.rustCounter"
MONITOR = f"{DEPLOYMENT}.rustMonitor"
STATS = f"{DEPLOYMENT}.rollingStats"
RELAY = f"{DEPLOYMENT}.relay"

DEFAULT_THRESHOLD = 100
UNLIMITED = 4294967295
# rustMonitor handles its queue once per second, from rate group 1
COMMAND_DELAY = 5
TELEMETRY_DELAY = 10


def command(api, name, args=()):
    """ Send a command and wait for it to complete with response OK """
    api.send_and_assert_command(name, [str(arg) for arg in args], max_delay=COMMAND_DELAY)


def assert_refused(api, name, args=()):
    """ Send a command and check it completes with a response other than OK """
    opcode = api.translate_command_name(name)
    start = api.get_event_test_history().size()
    api.send_command(name, [str(arg) for arg in args])
    api.assert_event("CdhCore.cmdDisp.OpCodeError", [opcode, None], start=start, timeout=COMMAND_DELAY)


@pytest.fixture(autouse=True)
def known_state(fprime_test_api):
    """ Start every test from a zero counter, default threshold and limit, and no statistics """
    api = fprime_test_api
    command(api, f"{COUNTER}.THRESHOLD_PRM_SET", [DEFAULT_THRESHOLD])
    command(api, f"{COUNTER}.RESET")
    # rustMonitor handles counts and commands in order: this completes after the count of the RESET was handled
    command(api, f"{MONITOR}.SET_LIMIT", [UNLIMITED])
    command(api, f"{STATS}.RESET")
    api.clear_histories()


def test_is_streaming(fprime_test_api):
    """ Test that the Rust components serviced by the rate groups stream telemetry """
    for channel in (f"{COUNTER}.TickCount", f"{MONITOR}.RunCount"):
        first, second = (result.get_val() for result in fprime_test_api.assert_telemetry_sequence(
            [fprime_test_api.get_telemetry_pred(channel)] * 2,
            timeout=TELEMETRY_DELAY))
        assert second > first, f"{channel} does not advance"


def test_counter_commands(fprime_test_api):
    """ Test that the active Rust component handles commands, and emits events and telemetry """
    command(fprime_test_api, f"{COUNTER}.BUMP", [7])
    fprime_test_api.assert_event(f"{COUNTER}.Bumped", [7], timeout=COMMAND_DELAY)
    command(fprime_test_api, f"{COUNTER}.BUMP", [5])
    fprime_test_api.assert_event(f"{COUNTER}.Bumped", [12], timeout=COMMAND_DELAY)
    fprime_test_api.assert_telemetry(f"{COUNTER}.Counter", 12, timeout=TELEMETRY_DELAY)
    command(fprime_test_api, f"{COUNTER}.RESET")
    fprime_test_api.assert_event(f"{COUNTER}.ResetIssued", timeout=COMMAND_DELAY)


def test_counter_parameter(fprime_test_api):
    """ Test that the Rust handler reads its parameter from the ground """
    command(fprime_test_api, f"{COUNTER}.THRESHOLD_PRM_SET", [5])
    command(fprime_test_api, f"{COUNTER}.BUMP", [9])
    fprime_test_api.assert_event(f"{COUNTER}.Saturated", [5, 5], timeout=COMMAND_DELAY)
    fprime_test_api.assert_telemetry(f"{COUNTER}.ThresholdValid", "VALID", timeout=TELEMETRY_DELAY)


def test_counts_cross_languages_and_libraries(fprime_test_api):
    """ Test the Rust to C++ to Rust to Rust chain: rustCounter, relay, rustMonitor, rollingStats """
    command(fprime_test_api, f"{COUNTER}.BUMP", [2])
    command(fprime_test_api, f"{COUNTER}.BUMP", [4])
    # Completes after both counts were handled
    command(fprime_test_api, f"{MONITOR}.SET_LIMIT", [UNLIMITED])
    command(fprime_test_api, f"{STATS}.REPORT")
    fprime_test_api.assert_event(f"{STATS}.Report", [2, 2, 6, 4.0], timeout=COMMAND_DELAY)
    fprime_test_api.assert_telemetry(f"{MONITOR}.LastCount", 6, timeout=TELEMETRY_DELAY)
    fprime_test_api.assert_telemetry(f"{MONITOR}.MeanCount", 4.0, timeout=TELEMETRY_DELAY)
    fprime_test_api.assert_telemetry(f"{STATS}.Maximum", 6, timeout=TELEMETRY_DELAY)
    fprime_test_api.assert_telemetry(f"{RELAY}.Relayed", timeout=TELEMETRY_DELAY)


def test_monitor_limit(fprime_test_api):
    """ Test that the queued Rust component reports a count above the commanded limit """
    command(fprime_test_api, f"{MONITOR}.SET_LIMIT", [4])
    fprime_test_api.assert_event(f"{MONITOR}.LimitSet", [4], timeout=COMMAND_DELAY)
    command(fprime_test_api, f"{COUNTER}.BUMP", [10])
    fprime_test_api.assert_event(f"{MONITOR}.LimitExceeded", [10, 4], timeout=COMMAND_DELAY)


def test_refused_commands(fprime_test_api):
    """ Test that a refusal by a Rust handler reaches the ground as a failed command """
    assert_refused(fprime_test_api, f"{MONITOR}.SET_LIMIT", [0])
    fprime_test_api.assert_event(f"{MONITOR}.InvalidLimit", [0], timeout=COMMAND_DELAY)
    assert_refused(fprime_test_api, f"{STATS}.REPORT")
    fprime_test_api.assert_event(f"{STATS}.NoSamples", timeout=COMMAND_DELAY)
