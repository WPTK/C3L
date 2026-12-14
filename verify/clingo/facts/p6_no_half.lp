% P6: none of the four rounded variants lands exactly on a half for scores 1..350.
violation :- onhalf(_, _, _).
:- not violation.
