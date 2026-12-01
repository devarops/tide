from fastapi import FastAPI

app = FastAPI()


@app.get("/tide/2027/11/6/")
def day():
    return {"resources": [{"schema": {"fields": [{"name": "datetime", "type": "datetime"}, {"name": "sea_level", "unit": "m"}]}}]}
