Feature: Rounded variants
  Four common displays take a score and return a value on a reference scale: half-stars,
  quarter-stars, 10-point with one decimal and the 100-point integer.

  Scenario Outline: The four displays of a score
    When I display the score <score>
    Then the half-star value is <half>
    And the quarter-star value is <quarter>
    And the one-decimal 10-point value is <ten>
    And the integer 100-point value is <hundred>

    Examples:
      | score | half | quarter | ten  | hundred |
      | 1     | 0.0  | 0.25    | 0.0  | 0       |
      | 5     | 0.0  | 0.25    | 0.1  | 1       |
      | 9     | 0.0  | 0.25    | 0.3  | 3       |
      | 17    | 0.0  | 0.25    | 0.5  | 5       |
      | 18    | 0.5  | 0.25    | 0.5  | 5       |
      | 71    | 1.0  | 1.00    | 2.0  | 20      |
      | 141   | 2.0  | 2.00    | 4.0  | 40      |
      | 267   | 4.0  | 3.75    | 7.6  | 76      |
      | 350   | 5.0  | 5.00    | 10.0 | 100     |

  Scenario Outline: The quarter-star clamp raises 0.00 to 0.25
    Then the quarter-star value of the score <score> is <quarter>

    Examples: Scores 1 to 8 would otherwise come out as 0.00
      | score | quarter |
      | 1     | 0.25    |
      | 2     | 0.25    |
      | 3     | 0.25    |
      | 4     | 0.25    |
      | 5     | 0.25    |
      | 6     | 0.25    |
      | 7     | 0.25    |
      | 8     | 0.25    |

    Examples: Score 9 reaches 0.25 by rounding, and 350 is exactly 5.00
      | score | quarter |
      | 9     | 0.25    |
      | 350   | 5.00    |

  Scenario: The clamp changes the result for scores 1 to 8 only
    Then the quarter-star clamp changes the result for the scores 1 to 8 and no others
    And every quarter-star value is from 0.25 to 5.00 in steps of 0.25

  Scenario: Scores 1 to 17 have a half-star value of 0
    Then the half-star value is 0 for the scores 1 to 17 and for no others

  Scenario Outline: A quarter-star round trip can lower the band
    When I convert the quarter-star value of the score <score> back to a score
    Then the quarter-star value is <quarter>
    And the score comes back as <back>
    And the band changes from "<before>" to "<after>"

    Examples:
      | score | quarter | back | before    | after   |
      | 71    | 1.00    | 70   | Fair      | Poor    |
      | 78    | 1.00    | 70   | Fair      | Poor    |
      | 141   | 2.00    | 140  | Average   | Fair    |
      | 148   | 2.00    | 140  | Average   | Fair    |
      | 211   | 3.00    | 210  | Good      | Average |
      | 218   | 3.00    | 210  | Good      | Average |
      | 281   | 4.00    | 280  | Excellent | Good    |
      | 288   | 4.00    | 280  | Excellent | Good    |

  Scenario Outline: A quarter-star round trip that keeps the band
    When I convert the quarter-star value of the score <score> back to a score
    Then the score comes back as <back>
    And the band changes from "<before>" to "<after>"

    Examples:
      | score | back | before | after |
      | 267   | 263  | Good   | Good  |
      | 79    | 88   | Fair   | Fair  |

  Scenario Outline: The scores whose band is lowered by a quarter-star round trip
    Then the lowered scores from <from> to <to> run from <first> to <last>

    Examples:
      | from | to  | first | last |
      | 71   | 140 | 71    | 78   |
      | 141  | 210 | 141   | 148  |
      | 211  | 280 | 211   | 218  |
      | 281  | 350 | 281   | 288  |

  Scenario: No other score changes band
    Then exactly 32 of the 350 scores come back one band lower
    And no score comes back in a higher band
    And no score moves by more than one band

  Scenario Outline: Round trips through the other displays
    When I convert the <display> value of the score 267 back to a score
    Then the score comes back as <back>

    Examples:
      | display          | back |
      | half-star        | 280  |
      | quarter-star     | 263  |
      | 100-point        | 266  |