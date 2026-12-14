# GNU units

`c3l.units` defines `c3l` as a primitive unit and the linear conversions:

    c3l_star     70 c3l
    c3l_ten      35 c3l
    c3l_hundred  3.5 c3l
    c3l_percent  3.5 c3l

    units -f media/units/c3l.units '267 c3l' c3l_star

Rounding is not expressible in a units file. The results are the exact linear values, shown
as floating point. Half-up rounding, half-star and quarter-star steps, the floor of 1 on the
way in and the clamp to 0.25 cannot be written here, so `267 c3l` gives 3.8142857 stars, not
the 3.75 quarter-star value.

Regenerate: `python media/units/generate.py`. Check: `python media/units/check.py` converts
every score to every unit with `units` and compares with the exact value from `c3l.to_scale`
to a relative tolerance of 1e-12, and checks the reverse direction for sample values.
