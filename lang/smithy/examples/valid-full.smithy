$version: "2.0"

namespace org.wptk.c3l.examples

use org.wptk.c3l#RateWork

apply RateWork @examples([
    {
        title: "valid-full"
        input: {
                "title": "Example Book Two",
                "score": 267,
                "serialized": "267/350",
                "band": "Good",
                "authors": [
                    "Example Author"
                ],
                "dates": [
                    "2025-03-01",
                    "2025-03-14"
                ],
                "review": "Invented example review."
            }
    }
])
