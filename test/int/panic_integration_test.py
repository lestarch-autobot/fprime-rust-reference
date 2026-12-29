""" panic_integration_test.py:

Integration test of a panic in a Rust component. It ends the flight software, so it runs after every other test (see
conftest.py), and the flight software must be started again afterwards.
"""

from pathlib import Path

import pytest

from fprime_gds.common.utils.event_severity import EventSeverity

COUNTER = "ReferenceDeployment.rustCounter"
SOURCE = Path(__file__).parents[2] / "FprimeRustReference/Components/RustCounter/RustCounter.rs"


@pytest.mark.ends_flight_software
def test_panic_is_a_fatal_event(fprime_test_api):
    """ Test that a panic in a Rust command handler reaches the ground as a FATAL event at its Rust source location """
    api = fprime_test_api
    line = next(number for number, text in enumerate(SOURCE.read_text().splitlines(), 1) if "panic!(" in text)
    api.clear_histories()
    api.send_command(f"{COUNTER}.PANIC")
    fatal = api.assert_event("CdhCore.fatalAdapter.AF_ASSERT_0", severity=EventSeverity.FATAL, timeout=10)
    file, reported_line = (argument.val for argument in fatal.get_args())
    assert file.endswith("RustCounter/RustCounter.rs"), file
    assert reported_line == line
    # The handler never returned, so the command has no response
    completed = api.get_event_pred("CdhCore.cmdDisp.OpCodeCompleted", [api.translate_command_name(f"{COUNTER}.PANIC")])
    api.assert_event_count(0, completed)
