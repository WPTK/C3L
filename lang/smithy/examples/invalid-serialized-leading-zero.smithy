$version: "2.0"

namespace org.wptk.c3l.examples

use org.wptk.c3l#RateWork

apply RateWork @examples([
    {
        title: "invalid-serialized-leading-zero"
        input: {
                "title": "Example Book Seven",
                "score": 7,
                "serialized": "007/350"
            }
    }
])
