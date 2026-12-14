Feature: Scores and bands
  A C3L score is an integer from 1 to 350. Each score falls in exactly one of five bands,
  and each band covers 70 scores.

  Scenario Outline: A value is or is not a score
    When I check whether <value> is a score
    Then the answer is <answer>

    Examples: Integers from 1 to 350 are scores
      | value | answer |
      | 1     | yes    |
      | 70    | yes    |
      | 267   | yes    |
      | 350   | yes    |

    Examples: Everything else is not a score
      | value   | answer |
      | 0       | no     |
      | 351     | no     |
      | -1      | no     |
      | 267.5   | no     |
      | "267"   | no     |
      | True    | no     |
      | None    | no     |

  Scenario Outline: The band of a score at the edges of each band
    When I find the band of the score <score>
    Then the band is "<band>"

    Examples:
      | score | band      |
      | 1     | Poor      |
      | 70    | Poor      |
      | 71    | Fair      |
      | 140   | Fair      |
      | 141   | Average   |
      | 210   | Average   |
      | 211   | Good      |
      | 267   | Good      |
      | 280   | Good      |
      | 281   | Excellent |
      | 350   | Excellent |

  Scenario Outline: The range of each band
    Then the band "<band>" runs from <lowest> to <highest>

    Examples:
      | band      | lowest | highest |
      | Poor      | 1      | 70      |
      | Fair      | 71     | 140     |
      | Average   | 141    | 210     |
      | Good      | 211    | 280     |
      | Excellent | 281    | 350     |

  Scenario: Every score is in exactly one band of 70 scores
    Then every score from 1 to 350 is in exactly one band
    And each band holds 70 scores

  Scenario Outline: A value that is not a score has no band
    When I find the band of the value <value>
    Then finding the band fails

    Examples:
      | value |
      | 0     |
      | 351   |
      | 267.5 |