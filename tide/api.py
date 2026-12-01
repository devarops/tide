from fastapi import FastAPI

app = FastAPI()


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
                "data": [{} for _ in range(1440)],
            }
        ]
    }


@app.get("/tide/2027/11/6/")
def day():
    return build_day_package()
