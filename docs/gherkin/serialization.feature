Feature: Serialization and parsing
  A C3L score is written as text in the form "267/350": the score, a slash, and 350.

  Scenario Outline: Serializing a score
    When I serialize the score <score>
    Then the text is "<text>"

    Examples:
      | score | text    |
      | 1     | 1/350   |
      | 9     | 9/350   |
      | 10    | 10/350  |
      | 99    | 99/350  |
      | 100   | 100/350 |
      | 267   | 267/350 |
      | 350   | 350/350 |

  Scenario Outline: Parsing accepts exactly the scores written as text
    When I parse the text "<text>"
    Then the parsed score is <score>

    Examples:
      | text    | score |
      | 267/350 | 267   |
      | 1/350   | 1     |
      | 350/350 | 350   |
      | 10/350  | 10    |
      | 99/350  | 99    |
      | 300/350 | 300   |

  Scenario Outline: Parsing rejects everything else
    When I parse the text "<text>"
    Then parsing fails

    Examples: A score that is not valid
      | text     |
      | 0/350    |
      | 0267/350 |
      | 00/350   |
      | 351/350  |
      | 999/350  |
      | 1000/350 |

    Examples: A denominator that is not exactly 350
      | text      |
      | 267/100   |
      | 267/5     |
      | 267/0350  |
      | 267/350.0 |
      | 267/      |
      | 267/3500  |

    Examples: Text that is not in the form at all
      | text        |
      | 267         |
      | /350        |
      | 267.0/350   |
      | 267/350/350 |
      | +267/350    |
      | -1/350      |
      | 1e2/350     |
      | 267 / 350   |

  Scenario Outline: Whitespace is never trimmed
    When I parse the text "<text>"
    Then parsing fails

    Examples:
      | text         |
      | 267/350 end  |
      | start 267/350 |

  Scenario: A parser does not repair its input
    Then parsing " 267/350" fails
    And parsing "267/350 " fails
    And parsing "267/350\n" fails
    And parsing "" fails

  Scenario: Serializing and parsing are inverses
    Then parsing the serialization of every score from 1 to 350 gives back that score
    And exactly 350 strings of the form "n/350" can be parsed

  Scenario: The grammar matches exactly the strings the parser accepts
    Then the grammar in grammar/c3l.abnf matches exactly the 350 strings from "1/350" to "350/350"