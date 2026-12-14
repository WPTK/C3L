-- Self-checking testbench for c3l_scale: applies all 512 values of the 9-bit input, compares
-- each result with a behavioural model written as plain integer arithmetic, and prints one
-- "DUMP <score> <valid> <band> <quarter>" line per input for classic/hw_check.py, which
-- compares the same results with the shared vectors.

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;

entity c3l_tb is
end entity c3l_tb;

architecture sim of c3l_tb is
  signal score   : std_logic_vector(8 downto 0) := (others => '0');
  signal valid   : std_logic;
  signal band    : std_logic_vector(2 downto 0);
  signal quarter : std_logic_vector(4 downto 0);
begin
  dut : entity work.c3l_scale
    port map (score => score, valid => valid, band => band, quarter => quarter);

  stimulus : process
    variable l          : line;
    variable errors     : natural := 0;
    variable want_valid : std_logic;
    variable want_band  : natural;
    variable want_q     : natural;
    variable q          : integer;
  begin
    for w in 0 to 511 loop
      score <= std_logic_vector(to_unsigned(w, 9));
      wait for 1 ns;

      if w >= 1 and w <= 350 then
        want_valid := '1';
        want_band  := (w + 69) / 70;
        q          := (4 * w + 35) / 70;
        if q < 1 then q := 1; end if;
        if q > 20 then q := 20; end if;
        want_q := q;
      else
        want_valid := '0';
        want_band  := 0;
        want_q     := 0;
      end if;

      if valid /= want_valid
         or to_integer(unsigned(band)) /= want_band
         or to_integer(unsigned(quarter)) /= want_q then
        errors := errors + 1;
        report "mismatch for score " & integer'image(w) severity error;
      end if;

      write(l, string'("DUMP ") & integer'image(w) & " ");
      if valid = '1' then write(l, string'("1")); else write(l, string'("0")); end if;
      write(l, " " & integer'image(to_integer(unsigned(band))) & " "
               & integer'image(to_integer(unsigned(quarter))));
      writeline(output, l);
    end loop;

    write(l, string'("c3l vhdl testbench: 512 inputs checked, ") & integer'image(errors) & " failed");
    writeline(output, l);
    assert errors = 0 report "c3l_scale does not match the model" severity failure;
    wait;
  end process stimulus;
end architecture sim;
