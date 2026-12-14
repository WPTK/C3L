// C3L, a 350-point rating scale, in TypeSpec. Maintained by WPTK, MIT license.
// Spec: https://wptk.github.io/C3L/spec/
//
// Declarative. It enforces the range of a score, the pattern of the serialized
// form, the band names and the shape of a record. TypeSpec has no cross-field
// rules, so it cannot say that the band and the serialized form agree with the
// score. Compile with `tsp compile .` to emit JSON Schema.
import "@typespec/json-schema";

using TypeSpec.JsonSchema;

@jsonSchema("https://wptk.github.io/C3L/typespec/")
namespace Org.Wptk.C3L;

/** A score is an integer from 1 to 350. */
@minValue(1)
@maxValue(350)
scalar Score extends int32;

/** A serialized score is "N/350" with N from 1 to 350, no whitespace. */
@pattern("^([1-9]|[1-9][0-9]|[12][0-9][0-9]|3[0-4][0-9]|350)/350$")
scalar SerializedScore extends string;

/** A date written YYYY-MM-DD. */
@pattern("^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
scalar IsoDate extends string;

/** The band of a score: Poor 1 to 70, Fair 71 to 140, Average 141 to 210, Good 211 to 280, Excellent 281 to 350. */
enum Band {
  Poor,
  Fair,
  Average,
  Good,
  Excellent,
}

/** A rated work, matching schema/c3l-record.schema.json. */
@extension("additionalProperties", false)
model Rating {
  @minLength(1) title: string;
  score: Score;
  serialized?: SerializedScore;
  band?: Band;
  @minItems(1) authors?: NonEmptyString[];
  @minItems(1) dates?: IsoDate[];
  review?: string;
}

@minLength(1)
scalar NonEmptyString extends string;
