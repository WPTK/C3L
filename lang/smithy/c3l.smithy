$version: "2.0"

// C3L, a 350-point rating scale, in Smithy. Maintained by WPTK, MIT license.
// Spec: https://wptk.github.io/C3L/spec/
//
// Smithy is declarative. It enforces the range of a score, the pattern of the
// serialized form, the band names and the shape of a record. It cannot say that
// the band and the serialized form agree with the score.
namespace org.wptk.c3l

/// A score is an integer from 1 to 350.
@range(min: 1, max: 350)
integer Score

/// A serialized score is "N/350" with N from 1 to 350, no whitespace.
@pattern("^([1-9]|[1-9][0-9]|[12][0-9][0-9]|3[0-4][0-9]|350)/350$")
string SerializedScore

/// The band of a score. Poor is 1 to 70, Fair 71 to 140, Average 141 to 210,
/// Good 211 to 280 and Excellent 281 to 350.
enum Band {
    POOR = "Poor"
    FAIR = "Fair"
    AVERAGE = "Average"
    GOOD = "Good"
    EXCELLENT = "Excellent"
}

@length(min: 1)
string NonEmptyString

@pattern("^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
string IsoDate

@length(min: 1)
list Authors {
    member: NonEmptyString
}

@length(min: 1)
list Dates {
    member: IsoDate
}

/// A rated work, matching schema/c3l-record.schema.json.
structure Rating {
    @required
    title: NonEmptyString

    @required
    score: Score

    serialized: SerializedScore

    band: Band

    authors: Authors

    dates: Dates

    review: String
}

/// An operation that takes a rating. Its examples are the valid and invalid
/// instances in the examples folder; Smithy checks each against Rating.
operation RateWork {
    input: Rating
}
