""" sequence_integration_test.py:

Integration tests that run WebAssembly sequences on the deployment's Svc.WasmSequencer to command its Rust components.

The crate in sequences/ is built once against the running deployment's dictionary. Each test uplinks one of its
sequences (sequences/src/bin/<sequence>.rs), runs it on ReferenceDeployment.wasmSeq, and checks how it ends and what the
Rust components it commands report.
"""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from fprime_gds.common.testing_fw import predicates

DEPLOYMENT = "ReferenceDeployment"
SEQUENCER = f"{DEPLOYMENT}.wasmSeq"
COUNTER = f"{DEPLOYMENT}.rustCounter"
MONITOR = f"{DEPLOYMENT}.rustMonitor"
STATS = f"{DEPLOYMENT}.rollingStats"

CRATE = Path(__file__).parent / "sequences"
ARTIFACTS = CRATE / "target" / "wasm32v1-none" / "release"
# Relative to the flight software's working directory, which FileUplink is sandboxed to
ONBOARD_NAME = "rust_reference_test.wasm"
SEQUENCE_TIMEOUT = 60
TELEMETRY_DELAY = 10


@pytest.fixture(scope="session", autouse=True)
def built_sequences(fprime_test_api_session):
    """ Build every sequence of the crate against the dictionary the GDS runs with """
    if shutil.which("fprime-wasm") is None:
        pytest.fail("fprime-wasm is not installed, see README.md")
    dictionary = Path(fprime_test_api_session.dictionaries.dictionary_path).resolve()
    result = subprocess.run(["fprime-wasm", "build"], cwd=CRATE, capture_output=True, text=True, check=False,
                            env={**os.environ, "REFERENCE_DICTIONARY": str(dictionary)})
    assert result.returncode == 0, f"fprime-wasm build failed:\n{result.stdout}\n{result.stderr}"


def run_sequence(api, sequence):
    """ Uplink a sequence and run it to its end; returns whether it succeeded """
    api.clear_histories()
    assert api.uplink_file_and_await_completion(
        str(ARTIFACTS / f"{sequence}.wasm"), destination=ONBOARD_NAME, timeout=30), f"uplink of {sequence} failed"
    run_command = f"{SEQUENCER}.RUN"
    succeeded = api.get_event_pred(f"{SEQUENCER}.SequenceSucceeded")
    # With BLOCK a failed sequence fails the RUN command
    failed = api.get_event_pred("CdhCore.cmdDisp.OpCodeError", [api.translate_command_name(run_command), None])
    start = api.get_event_test_history().size()
    outcome = None
    try:
        api.send_command(run_command, [ONBOARD_NAME, "BLOCK"])
        outcome = api.find_history_item(predicates.satisfies_any([succeeded, failed]), api.get_event_test_history(),
                                        start=start, timeout=SEQUENCE_TIMEOUT)
        assert outcome is not None, f"{sequence} did not end within {SEQUENCE_TIMEOUT} s"
        return succeeded(outcome)
    finally:
        if outcome is None:
            api.send_command(f"{SEQUENCER}.CANCEL")
        api.send_and_assert_command("FileHandling.fileManager.RemoveFile", [ONBOARD_NAME, True], max_delay=5)


def test_sequence_drives_rust_components(fprime_test_api):
    """ Test a sequence that commands all three Rust components and follows a count from the first to the last """
    api = fprime_test_api
    assert run_sequence(api, "rust_components"), "the sequence failed: see its exit code in the sequencer's events"

    # What the components reported, in the order the sequence caused it
    api.assert_event_sequence([
        api.get_event_pred(f"{SEQUENCER}.LogActivityHi", ["exercising the Rust components"]),
        api.get_event_pred(f"{COUNTER}.ResetIssued"),
        api.get_event_pred(f"{MONITOR}.LimitSet", [20]),
        api.get_event_pred(f"{STATS}.StatsReset"),
        api.get_event_pred(f"{COUNTER}.Bumped", [7]),
        api.get_event_pred(f"{COUNTER}.Bumped", [12]),
        api.get_event_pred(f"{COUNTER}.Bumped", [42]),
        api.get_event_pred(f"{MONITOR}.LimitExceeded", [42, 20]),
        api.get_event_pred(f"{STATS}.Report", [3, 7, 42, predicates.within_range(20.333, 20.334)]),
        api.get_event_pred(f"{MONITOR}.InvalidLimit", [0]),
        api.get_event_pred(f"{SEQUENCER}.LogActivityHi", ["Rust components answered as expected"]),
        api.get_event_pred(f"{SEQUENCER}.SequenceSucceeded"),
    ], start=0, timeout=5)

    api.assert_telemetry(f"{COUNTER}.Counter", 42, start=0, timeout=TELEMETRY_DELAY)
    api.assert_telemetry(f"{MONITOR}.LastCount", 42, start=0, timeout=TELEMETRY_DELAY)
    api.assert_telemetry(f"{STATS}.SampleCount", 3, start=0, timeout=TELEMETRY_DELAY)
    api.assert_telemetry(f"{STATS}.Maximum", 42, start=0, timeout=TELEMETRY_DELAY)


def test_failed_sequence_leaves_the_components_running(fprime_test_api):
    """ Test that a command refused by a Rust component panics the sequence only """
    api = fprime_test_api
    assert not run_sequence(api, "refused_command"), "the refused command did not fail the sequence"
    api.assert_event(f"{SEQUENCER}.SequencePanic", start=0, timeout=5)
    api.assert_event(f"{MONITOR}.InvalidLimit", [0], start=0, timeout=5)
    api.assert_event_count(0, f"{SEQUENCER}.LogWarningHi", start=0)

    # Both sides of the shared Rust archive still work: the components, then the interpreter
    api.send_and_assert_command(f"{COUNTER}.RESET", max_delay=5)
    assert run_sequence(api, "rust_components")
