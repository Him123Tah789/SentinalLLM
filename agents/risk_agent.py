from graph.state import SOCState

def prioritize_risk(state: SOCState) -> dict:
    """Agent 4 - Risk Prioritization Agent"""
    print("Agent 4: Prioritizing Risk...")
    analysis = state.get("log_analysis", {})
    mapping = state.get("mitre_mapping", {})
    
    threat_conf = analysis.get("confidence", 0.5)
    mitre_conf = mapping.get("mapping_confidence", 0.5)
    
    # Simple formula mapping
    # Risk Score = 0.40 * Threat Confidence + 0.30 * Evidence Strength + 0.30 * Asset Criticality
    # For prototype, assume Asset Criticality = 0.8
    
    risk_score_raw = (0.40 * threat_conf) + (0.30 * mitre_conf) + (0.30 * 0.8)
    risk_score = min(max(int(risk_score_raw * 100), 0), 100)
    
    if risk_score < 30:
        severity = "LOW"
    elif risk_score < 60:
        severity = "MEDIUM"
    elif risk_score < 80:
        severity = "HIGH"
    else:
        severity = "CRITICAL"
        
    assessment = {
        "risk_score": risk_score,
        "severity": severity,
        "priority": f"P{max(1, 4 - (risk_score // 25))}",
        "justification": f"{severity} severity assigned based on threat confidence of {threat_conf:.2f} and MITRE mapping confidence of {mitre_conf:.2f}."
    }
    
    return {"risk_assessment": assessment}
