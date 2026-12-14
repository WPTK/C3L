$version: "2.0"

namespace org.wptk.c3l.examples

use org.wptk.c3l#RateWork

apply RateWork @examples([
    {
        title: "invalid-score-351"
        input: {
                "title": "Example Book Five",
                "score": 351
            }
    }
])
