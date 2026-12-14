from graph.state import SOCState

def validate_report(state: SOCState) -> dict:
    """Agent 6 - Validation Agent"""
    print("Agent 6: Validating Incident Report...")
    report = state.get("incident_report", "")
    mapping = state.get("mitre_mapping", {})
    risk = state.get("risk_assessment", {})
    
    status = "VALID"
    issues = []
    
    # 1. Consistency check
    if risk.get("severity") not in report or str(risk.get("risk_score")) not in report:
        status = "INVALID"
        issues.append("Risk score or severity mismatch between assessment and report.")
        
    # 2. MITRE check
    if mapping.get("technique_id") != "Unknown" and mapping.get("technique_id") not in report:
        status = "INVALID"
        issues.append("MITRE Technique ID missing from report.")
        
    validation_result = {
        "status": status,
        "issues": issues
    }
    
    print(f"Validation Status: {status}")
    if issues:
        print(f"Validation Issues: {issues}")
        
    return {"validation_result": validation_result}
