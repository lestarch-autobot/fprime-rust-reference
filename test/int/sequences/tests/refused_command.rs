//! `refused_command` sequence tests, on the ground interpreter. Run with `fprime-wasm test`.

use fprime_test::*;
use rust_reference_sequences::*;

#[fprime_test(sequence = "refused_command")]
fn refusal_panics_the_sequence(t: Test) {
    t.expect_command(ReferenceDeployment.rustMonitor.SET_LIMIT(0))
        .responds(Desc::Response::VALIDATION_ERROR);
    t.never_event_containing("unreachable");
    // 2 is PanicCode::CmdFailed
    t.expect_panic(2);
}
