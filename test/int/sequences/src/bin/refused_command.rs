//! Sends `rustMonitor` a limit it refuses, in `Checked` mode: the refusal panics the sequence.
//!
//! The guest's panic ends the sequence, not the flight software, although the interpreter and the Rust components share
//! one Rust standard library.

#![no_std]
#![no_main]

use rust_reference_sequences::*;

#[fprime_main]
pub fn main() {
    set_fail_mode(FailMode::Checked);
    ReferenceDeployment.rustMonitor.SET_LIMIT(0);
    message(
        EventSeverity::WarningHi,
        "unreachable: the refused command ends the sequence",
    );
}
