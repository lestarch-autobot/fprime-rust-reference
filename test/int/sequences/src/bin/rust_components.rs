//! Commands every Rust component of the deployment, follows a count from one to the next, and checks what came back.
//!
//! `../sequence_integration_test.py` runs this on `ReferenceDeployment.wasmSeq` and checks the events and telemetry
//! the components produce. A wrong answer ends the sequence with the exit code of the check that failed.

#![no_std]
#![no_main]

use rust_reference_sequences::*;

const LIMIT: u32 = 20;
const MAX_COUNT: u32 = 42;

/// `rustMonitor` handles counts and commands in arrival order, so once this completes every earlier count was handled
/// and forwarded to `rollingStats`
fn set_limit_after_queued_counts() {
    ReferenceDeployment.rustMonitor.SET_LIMIT(LIMIT);
}

#[fprime_main]
pub fn main() {
    set_fail_mode(FailMode::Checked);
    message(
        EventSeverity::ActivityHigh,
        "exercising the Rust components",
    );

    // Known start: counter at 0, no statistics
    ReferenceDeployment.rustCounter.THRESHOLD_PRM_SET(100);
    ReferenceDeployment.rustCounter.RESET();
    set_limit_after_queued_counts();
    ReferenceDeployment.rollingStats.RESET();

    // Counts 7, 12 and 42 go rustCounter -> relay (C++) -> rustMonitor -> rollingStats; 42 exceeds the limit
    ReferenceDeployment.rustCounter.BUMP(7);
    ReferenceDeployment.rustCounter.BUMP(5);
    ReferenceDeployment.rustCounter.BUMP(30);
    set_limit_after_queued_counts();
    ReferenceDeployment.rollingStats.REPORT();

    // Telemetry written by a Rust component, read back by the sequence
    let (counter, _) = Tlm::ReferenceDeployment.rustCounter.Counter();
    if counter != MAX_COUNT {
        exit(1);
    }
    let (maximum, _) = Tlm::ReferenceDeployment.rollingStats.Maximum();
    if maximum != MAX_COUNT {
        exit(2);
    }

    // A command the Rust handler refuses, with the refusal handled here
    set_fail_mode(FailMode::Permissive);
    if ReferenceDeployment.rustMonitor.SET_LIMIT(0) != CmdResponse::ValidationError {
        exit(3);
    }
    set_fail_mode(FailMode::Checked);

    message(
        EventSeverity::ActivityHigh,
        "Rust components answered as expected",
    );
}
