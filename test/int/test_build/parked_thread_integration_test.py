""" parked_thread_integration_test.py:

Integration test of what a panic in a Rust component leaves behind. It needs the deployment of the unit-test build, which
runs on after a FATAL event, and ends with a component that no longer responds. `pytest test/int` does not collect it.
"""

import time

from fprime_gds.common.utils.event_severity import EventSeverity

COUNTER = "ReferenceDeployment.rustCounter"
MONITOR = "ReferenceDeployment.rustMonitor"


def test_panic_only_stops_its_thread(fprime_test_api):
    """ Test that after a panic Rust neither ends the process nor stops any component but the one that panicked """
    api = fprime_test_api
    api.await_telemetry(f"{COUNTER}.TickCount", timeout=10)
    api.clear_histories()
    api.send_command(f"{COUNTER}.PANIC")
    api.assert_event("CdhCore.fatalAdapter.AF_ASSERT_0", severity=EventSeverity.FATAL, timeout=10)

    # Longer than anything that ends the process needs, and than telemetry sent before the panic
    time.sleep(3)
    api.clear_histories()
    api.send_and_assert_command("CdhCore.cmdDisp.CMD_NO_OP", timeout=10)
    api.send_and_assert_command(f"{MONITOR}.SET_LIMIT", [7], timeout=10)
    api.assert_telemetry("CdhCore.cmdDisp.CommandsDispatched", timeout=10)

    # The panicked thread stays where it is
    api.send_command(f"{COUNTER}.RESET")
    assert api.await_event(f"{COUNTER}.ResetIssued", timeout=3) is None
    api.assert_telemetry_count(0, f"{COUNTER}.TickCount")
