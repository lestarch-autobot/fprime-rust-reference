module RustUtilities {

  @ Carries one sample; returns the mean of all samples received since the last reset, including this one
  port Sample(
    value: U32 @< Sample value
  ) -> F64

}
