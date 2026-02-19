from fastapi import FastAPI, HTTPException
from .schemas import EventSchema
from .publisher import publish_event

app = FastAPI()

@app.post("/api/events", status_code=202)
def publish_event_api(event: EventSchema):
    try:
        event_dict = event.dict()
        event_dict["user_id"] = str(event_dict["user_id"])  # convert UUID to string
        publish_event(event_dict)
        return {"status": "Event published"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health():
    return {"status": "healthy"}
