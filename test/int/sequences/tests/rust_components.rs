//! `rust_components` sequence tests, on the ground interpreter. Run with `fprime-wasm test`.

use fprime_test::*;
use rust_reference_sequences::*;

#[fprime_test(sequence = "rust_components")]
fn succeeds_when_the_components_answer_as_expected(t: Test) {
    t.initial_telemetry(ReferenceDeployment.rustCounter.Counter, 42u32);
    t.initial_telemetry(ReferenceDeployment.rollingStats.Maximum, 42u32);
    t.expect_command(ReferenceDeployment.rustCounter.THRESHOLD_PRM_SET(100));
    t.expect_command(ReferenceDeployment.rustCounter.RESET());
    t.expect_command(ReferenceDeployment.rustMonitor.SET_LIMIT(20));
    t.expect_command(ReferenceDeployment.rollingStats.RESET());
    t.expect_command(ReferenceDeployment.rustCounter.BUMP(7));
    t.expect_command(ReferenceDeployment.rustCounter.BUMP(5));
    t.expect_command(ReferenceDeployment.rustCounter.BUMP(30));
    t.expect_command(ReferenceDeployment.rustMonitor.SET_LIMIT(20));
    t.expect_command(ReferenceDeployment.rollingStats.REPORT());
    t.expect_command(ReferenceDeployment.rustMonitor.SET_LIMIT(0))
        .responds(Desc::Response::VALIDATION_ERROR);
    t.expect_event_exactly("Rust components answered as expected");
    t.expect_ok();
}

#[fprime_test(sequence = "rust_components")]
fn exits_when_the_counter_is_wrong(t: Test) {
    t.initial_telemetry(ReferenceDeployment.rustCounter.Counter, 41u32);
    t.expect_exit(1);
}

#[fprime_test(sequence = "rust_components")]
fn exits_when_the_statistics_are_wrong(t: Test) {
    t.initial_telemetry(ReferenceDeployment.rustCounter.Counter, 42u32);
    t.initial_telemetry(ReferenceDeployment.rollingStats.Maximum, 41u32);
    t.expect_exit(2);
}

#[fprime_test(sequence = "rust_components")]
fn exits_when_a_zero_limit_is_accepted(t: Test) {
    t.initial_telemetry(ReferenceDeployment.rustCounter.Counter, 42u32);
    t.initial_telemetry(ReferenceDeployment.rollingStats.Maximum, 42u32);
    t.expect_command(ReferenceDeployment.rustMonitor.SET_LIMIT(0));
    t.expect_exit(3);
}
