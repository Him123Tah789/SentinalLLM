from fastapi import FastAPI
from pydantic import BaseModel
from graph.workflow import build_workflow
from data.data_generator import normalize_event

app = FastAPI(title="SentinelLLM API")
workflow = build_workflow()

@app.get("/")
def root():
    return {"status": "online", "service": "SentinelLLM API", "docs": "/docs"}

class RawEventInput(BaseModel):
    event_id: str
    timestamp: str
    source_ip: str
    destination_ip: str
    protocol: str
    source_port: int
    destination_port: int
    flow_duration: int
    packet_count: int
    attack_label: str

@app.post("/analyze")
def analyze_event(event: RawEventInput):
    raw_dict = event.model_dump()
    normalized = normalize_event(raw_dict)
    
    initial_state = {
        "raw_event": raw_dict,
        "normalized_event": normalized["normalized_event"]
    }
    
    final_state = workflow.invoke(initial_state)
    
    return {
        "incident_report": final_state.get("incident_report"),
        "validation_status": final_state.get("validation_result")
    }

if __name__ == "__main__":
    import os
    import socket
    import uvicorn

    def is_port_in_use(p: int) -> bool:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            return s.connect_ex(('127.0.0.1', p)) == 0

    default_port = 8000
    if os.environ.get("PORT"):
        port = int(os.environ["PORT"])
    elif is_port_in_use(default_port):
        port = 8001
        print(f"Notice: Port {default_port} is in use. Starting SentinelLLM API on port {port}.")
    else:
        port = default_port

    uvicorn.run(app, host="0.0.0.0", port=port)
