from fastapi import FastAPI

app = FastAPI()

MINUTES_PER_DAY = 1440


def build_day_package():
    return {
        "resources": [
            {
                "schema": {
                    "fields": [
                        {
                            "name": "datetime",
                            "type": "datetime",
                            "format": "%Y-%m-%dT%H:%M:%S%z",
                        },
                        {"name": "sea_level", "type": "number", "unit": "m"},
                    ]
                },
                "data": [{} for _ in range(MINUTES_PER_DAY)],
            }
        ]
    }


@app.get("/tide/2027/11/6/")
def day():
    return build_day_package()
