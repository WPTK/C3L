$version: "2.0"

namespace org.wptk.c3l.examples

use org.wptk.c3l#RateWork

apply RateWork @examples([
    {
        title: "invalid-score-decimal"
        input: {
                "title": "Example Book Six",
                "score": 267.5
            }
    }
])
