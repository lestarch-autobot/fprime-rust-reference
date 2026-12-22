//! `RustUtilities.RollingStats` implementation: running statistics of a stream of samples

use crate::rollingstats_base::*;

/// State of `RustUtilities.RollingStats`: the statistics since the last reset
#[derive(Debug, Default)]
pub struct RollingStats {
    samples: u32,
    minimum: u32,
    maximum: u32,
    mean: f64,
}

impl RollingStats {
    /// Take `value` into account; the sample count stops at `u32::MAX`, from where on the mean is a moving average
    fn add(&mut self, value: u32) {
        self.minimum = if self.samples == 0 { value } else { self.minimum.min(value) };
        self.maximum = self.maximum.max(value);
        self.samples = self.samples.saturating_add(1);
        self.mean += (f64::from(value) - self.mean) / f64::from(self.samples);
    }

    fn publish(&self, ctx: &mut Context<'_>) {
        ctx.tlmWrite_SampleCount(self.samples);
        ctx.tlmWrite_Minimum(self.minimum);
        ctx.tlmWrite_Maximum(self.maximum);
        ctx.tlmWrite_Mean(self.mean);
    }
}

impl Component for RollingStats {
    fn new() -> Self {
        RollingStats::default()
    }

    fn sampleIn_handler(&mut self, ctx: &mut Context<'_>, _port_num: FwIndexType, value: u32) -> f64 {
        self.add(value);
        self.publish(ctx);
        self.mean
    }

    fn REPORT_cmd_handler(&mut self, ctx: &mut Context<'_>) -> CmdResponse {
        if self.samples == 0 {
            ctx.log_WARNING_LO_NoSamples();
            return CmdResponse::ExecutionError;
        }
        ctx.log_ACTIVITY_HI_Report(self.samples, self.minimum, self.maximum, self.mean);
        CmdResponse::Ok
    }

    fn RESET_cmd_handler(&mut self, ctx: &mut Context<'_>) -> CmdResponse {
        ctx.log_ACTIVITY_LO_StatsReset(self.samples);
        *self = RollingStats::default();
        self.publish(ctx);
        CmdResponse::Ok
    }
}
