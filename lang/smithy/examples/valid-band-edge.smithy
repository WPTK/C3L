$version: "2.0"

namespace org.wptk.c3l.examples

use org.wptk.c3l#RateWork

apply RateWork @examples([
    {
        title: "valid-band-edge"
        input: {
                "title": "Example Book Three",
                "score": 70,
                "serialized": "70/350",
                "band": "Poor"
            }
    }
])
