Feature: Aggregation
  Several scores for the same thing are combined into one by taking their mean, rounded once
  after the division, with exact halves going up.

  Scenario Outline: The aggregate of a list of scores
    When I aggregate the scores <scores>
    Then the aggregate is <result>

    Examples: Exact means
      | scores        | result |
      | 100           | 100    |
      | 267, 300, 141 | 236    |
      | 1, 1, 1       | 1      |

    Examples: Ties on a half go up
      | scores   | result |
      | 267, 280 | 274    |
      | 70, 71   | 71     |
      | 1, 2     | 2      |
      | 262, 263 | 263    |
      | 1, 350   | 176    |

    Examples: Means that are not on a half
      | scores  | result |
      | 1, 1, 2 | 1      |
      | 1, 2, 2 | 2      |

  Scenario: Aggregating nothing fails
    When I aggregate no scores
    Then the aggregation fails

  Scenario Outline: A list with a value that is not a score cannot be aggregated
    When I aggregate the scores <scores>
    Then the aggregation fails

    Examples:
      | scores   |
      | 0, 5     |
      | 351, 5   |
      | 267.5, 5 |

  Scenario: One Poor and one Fair score aggregate to a Fair score
    When I aggregate the scores 70, 71
    Then the aggregate is 71
    And the band of the aggregate is "Fair"

  Scenario: An aggregate of aggregates can differ from the aggregate of the scores
    When I aggregate 1 and 2, and then aggregate that with 3
    Then the result differs from the aggregate of 1, 2, 3