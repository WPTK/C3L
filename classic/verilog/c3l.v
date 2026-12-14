// C3L, the 350-point rating scale, as a combinational Verilog module.
//
// Input: a 9-bit score (0 to 511).
// valid   1 for a score from 1 to 350.
// band    1 (Poor) to 5 (Excellent): ceil(score / 70). 0 for an invalid score.
// quarter quarter-star steps (0.25 star each): round_half_up(4 * score / 70), clamped to 1
//         through 20. 0 for an invalid score.
// Round half up is integer arithmetic: round_half_up(a / b) = (2a + b) / (2b), here
// (8 * score + 70) / 140 = (4 * score + 35) / 70.
// Only these two operations are in hardware; the text operations and the other rounded
// variants are not included.
`timescale 1ns / 1ps

module c3l_scale (
    input  wire [8:0] score,
    output wire       valid,
    output wire [2:0] band,
    output wire [4:0] quarter
);
  wire [11:0] raw = (4 * score + 35) / 70;
  wire [4:0] clamped = (raw < 1) ? 5'd1 : (raw > 20) ? 5'd20 : raw[4:0];

  assign valid   = (score >= 9'd1) && (score <= 9'd350);
  assign band    = valid ? ((score + 9'd69) / 9'd70) : 3'd0;
  assign quarter = valid ? clamped : 5'd0;
endmodule
