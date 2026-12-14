# C3L in sed: validate a line as a serialized score and print its band.
#
#   sed -f c3l.sed
#
# Input: one line, the text to check, for example 267/350.
# Output: SCORE BAND for a valid serialization, for example "267 Good", and the
# word ERR for anything else.
#
# Only POSIX basic regular expressions are used: no alternation, no intervals,
# no GNU extensions. A valid serialization is a number from 1 to 350 without a
# leading zero, written as an exact list of ranges below, then /350. The ranges
# are grouped by band (70 scores each).

# The text must end in /350. Strip it, so that the rules below see the number.
/\/350$/!{
s/.*/ERR/
b
}
s,/350$,,

# Poor, 1 to 70
/^[1-9]$/{
s/$/ Poor/
b
}
/^[1-6][0-9]$/{
s/$/ Poor/
b
}
/^70$/{
s/$/ Poor/
b
}

# Fair, 71 to 140
/^7[1-9]$/{
s/$/ Fair/
b
}
/^[89][0-9]$/{
s/$/ Fair/
b
}
/^1[0-3][0-9]$/{
s/$/ Fair/
b
}
/^140$/{
s/$/ Fair/
b
}

# Average, 141 to 210
/^14[1-9]$/{
s/$/ Average/
b
}
/^1[5-9][0-9]$/{
s/$/ Average/
b
}
/^20[0-9]$/{
s/$/ Average/
b
}
/^210$/{
s/$/ Average/
b
}

# Good, 211 to 280
/^21[1-9]$/{
s/$/ Good/
b
}
/^2[2-7][0-9]$/{
s/$/ Good/
b
}
/^280$/{
s/$/ Good/
b
}

# Excellent, 281 to 350
/^28[1-9]$/{
s/$/ Excellent/
b
}
/^29[0-9]$/{
s/$/ Excellent/
b
}
/^3[0-4][0-9]$/{
s/$/ Excellent/
b
}
/^350$/{
s/$/ Excellent/
b
}

s/.*/ERR/
