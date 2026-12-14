// Self-checking testbench for c3l_scale: applies all 512 values of the 9-bit input, compares
// each result with a behavioural model written as plain integer arithmetic, and prints one
// "DUMP <score> <valid> <band> <quarter>" line per input for classic/hw_check.py, which
// compares the same results with the shared vectors.
`timescale 1ns / 1ps

module c3l_tb;
  reg  [8:0] score;
  wire       valid;
  wire [2:0] band;
  wire [4:0] quarter;

  c3l_scale dut (.score(score), .valid(valid), .band(band), .quarter(quarter));

  integer w;
  integer errors;
  integer want_valid, want_band, want_q;

  initial begin
    errors = 0;
    for (w = 0; w < 512; w = w + 1) begin
      score = w[8:0];
      #1;
      if (w >= 1 && w <= 350) begin
        want_valid = 1;
        want_band = (w + 69) / 70;
        want_q = (4 * w + 35) / 70;
        if (want_q < 1) want_q = 1;
        if (want_q > 20) want_q = 20;
      end else begin
        want_valid = 0;
        want_band = 0;
        want_q = 0;
      end
      if (valid !== want_valid[0] || band !== want_band[2:0] || quarter !== want_q[4:0]) begin
        errors = errors + 1;
        $display("mismatch for score %0d", w);
      end
      $display("DUMP %0d %0d %0d %0d", w, valid, band, quarter);
    end
    $display("c3l verilog testbench: 512 inputs checked, %0d failed", errors);
    if (errors != 0) $fatal(1, "c3l_scale does not match the model");
    $finish;
  end
endmodule
