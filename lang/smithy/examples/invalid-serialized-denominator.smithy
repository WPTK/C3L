$version: "2.0"

namespace org.wptk.c3l.examples

use org.wptk.c3l#RateWork

apply RateWork @examples([
    {
        title: "invalid-serialized-denominator"
        input: {
                "title": "Example Book Eight",
                "score": 7,
                "serialized": "7/351"
            }
    }
])
