from typing import TypedDict, List, Dict, Any

class SOCState(TypedDict):
    raw_event: Dict[str, Any]
    normalized_event: Dict[str, Any]
    log_analysis: Dict[str, Any]
    retrieved_context: List[Dict[str, Any]]
    mitre_mapping: Dict[str, Any]
    risk_assessment: Dict[str, Any]
    incident_report: str
    validation_result: Dict[str, Any]
