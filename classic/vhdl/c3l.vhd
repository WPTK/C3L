-- C3L, the 350-point rating scale, as a combinational VHDL entity.
--
-- Input: a 9-bit score (0 to 511).
-- valid   '1' for a score from 1 to 350.
-- band    1 (Poor) to 5 (Excellent): ceil(score / 70). 0 for an invalid score.
-- quarter quarter-star steps (0.25 star each): round_half_up(4 * score / 70), clamped to 1
--         through 20. 0 for an invalid score.
-- Round half up is integer arithmetic: round_half_up(a / b) = (2a + b) / (2b), here
-- (8 * score + 70) / 140 = (4 * score + 35) / 70.
-- Only these two operations are in hardware; the text operations and the other rounded
-- variants are not included.

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity c3l_scale is
  port (
    score   : in  std_logic_vector(8 downto 0);
    valid   : out std_logic;
    band    : out std_logic_vector(2 downto 0);
    quarter : out std_logic_vector(4 downto 0)
  );
end entity c3l_scale;

architecture rtl of c3l_scale is
  signal w       : natural range 0 to 511;
  signal in_range : boolean;
  signal q_raw   : natural range 0 to 511;
  signal q_clamp : natural range 1 to 20;
begin
  w        <= to_integer(unsigned(score));
  in_range <= w >= 1 and w <= 350;
  q_raw    <= (4 * w + 35) / 70;
  q_clamp  <= 1 when q_raw < 1 else 20 when q_raw > 20 else q_raw;

  valid   <= '1' when in_range else '0';
  band    <= std_logic_vector(to_unsigned((w + 69) / 70, 3)) when in_range else "000";
  quarter <= std_logic_vector(to_unsigned(q_clamp, 5)) when in_range else "00000";
end architecture rtl;
