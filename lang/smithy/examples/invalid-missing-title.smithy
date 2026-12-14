$version: "2.0"

namespace org.wptk.c3l.examples

use org.wptk.c3l#RateWork

apply RateWork @examples([
    {
        title: "invalid-missing-title"
        input: {
                "score": 267
            }
    }
])
