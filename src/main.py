import uvicorn
from fastapi import FastAPI

from src.models import Payload, PowerPerPlant

app = FastAPI()


@app.post("/productionplan", response_model=list[PowerPerPlant])
def production_plan(payload: Payload) -> list[PowerPerPlant]:
    return payload.process()


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8888, reload=False)
