Feature: Conversion to and from other rating scales
  A score converts to a reference scale with W x M / 350. A value converts to a score with
  350 x (S / M), rounded, and never below 1.

  Scenario Outline: Converting a value from a reference scale
    When I convert <value> on a scale with maximum <max> to a score
    Then the score is <score>

    Examples:
      | value | max | score |
      | 7.5   | 10  | 263   |
      | 0     | 5   | 1     |
      | 0     | 100 | 1     |
      | 5     | 5   | 350   |
      | 0.25  | 5   | 18    |
      | 1     | 5   | 70    |
      | 3.75  | 5   | 263   |
      | 4     | 5   | 280   |
      | 76    | 100 | 266   |

  Scenario Outline: A value outside its scale cannot be converted
    When I convert <value> on a scale with maximum <max> to a score
    Then the conversion fails

    Examples:
      | value | max |
      | -1    | 5   |
      | 5.5   | 5   |
      | 1     | 0   |
      | 1     | -3  |

  Scenario Outline: Converting a score to a reference scale
    When I convert the score <score> to a scale with maximum <max>
    Then the value shown with two decimals is <shown>

    Examples: A score of 267 on the common scales
      | score | max | shown |
      | 267   | 5   | 3.81  |
      | 267   | 10  | 7.63  |
      | 267   | 100 | 76.29 |
      | 267   | 4   | 3.05  |
      | 267   | 3   | 2.29  |

    Examples: The ends of the scale
      | score | max | shown |
      | 350   | 5   | 5.00  |
      | 1     | 5   | 0.01  |
      | 1     | 100 | 0.29  |

  Scenario Outline: A scale maximum that is not greater than 0 cannot be used
    When I convert the score 267 to a scale with maximum <max>
    Then the conversion fails

    Examples:
      | max |
      | 0   |
      | -5  |

  Scenario: Rounding sends exact halves up
    Then rounding 262.5 gives 263
    And rounding 2.5 gives 3
    And rounding 0.5 gives 1
    And rounding 3.49 gives 3