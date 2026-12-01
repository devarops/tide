from fastapi import FastAPI

app = FastAPI()


@app.get("/tide/2027/11/6/")
def day():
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
                        {"name": "sea_level", "unit": "m"},
                    ]
                }
            }
        ]
    }
