from graph.state import SOCState

def map_to_mitre(state: SOCState) -> dict:
    """Agent 3 - MITRE ATT&CK Mapping Agent"""
    print("Agent 3: Mapping to MITRE ATT&CK...")
    retrieved = state.get("retrieved_context", [])
    analysis = state.get("log_analysis", {})
    
    if not retrieved:
        return {
            "mitre_mapping": {
                "technique_id": "Unknown",
                "technique_name": "Unknown",
                "mapping_confidence": 0.0,
                "reasoning": "No threat intelligence context retrieved."
            }
        }
    
    # In a real setup, an LLM would synthesize this. We use the top retrieved doc here.
    top_doc = retrieved[0]
    
    mapping = {
        "technique_id": top_doc.get("technique"),
        "technique_name": top_doc.get("name"),
        "mapping_confidence": 0.90,
        "reasoning": f"Observed behavior '{analysis.get('suspected_behavior')}' closely matches {top_doc.get('technique')}."
    }
    
    return {"mitre_mapping": mapping}
