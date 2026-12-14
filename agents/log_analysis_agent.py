import json
from models.local_llm import invoke_llm as get_llm
from graph.state import SOCState

def analyze_log(state: SOCState) -> dict:
    """Agent 1 - Log Analysis Agent"""
    print("Agent 1: Analyzing Log...")
    normalized = state.get("normalized_event", {})
    
    # Try using LLM here in a real scenario
    llm = None
    if llm and False: # Disabled for mock run, enable for real LLM run
        pass
    
    # Mock / Rule-based fallback for the prototype
    dest_port = normalized.get("destination_port")
    packet_count = normalized.get("packet_count", 0)
    
    observed = [f"Destination Port: {dest_port}", f"Packet Count: {packet_count}"]
    indicators = [f"Source IP: {normalized.get('source_ip')}", f"Target Port: {dest_port}"]
    
    if dest_port == 22 and packet_count > 50:
        suspected = "Credential brute-force activity"
        conf = 0.92
    elif dest_port == 80 and packet_count > 1000:
        suspected = "Denial of Service (DoS) attack"
        conf = 0.95
    elif packet_count < 10 and dest_port not in [80, 443, 8080]:
        suspected = "Possible Port Scan"
        conf = 0.85
    else:
        suspected = "Normal Traffic or Unknown Activity"
        conf = 0.30
        
    analysis_result = {
        "event_id": normalized.get("event_id"),
        "observed_behavior": observed,
        "indicators": indicators,
        "suspected_behavior": suspected,
        "confidence": conf
    }
    
    return {"log_analysis": analysis_result}
