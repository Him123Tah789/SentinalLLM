from graph.state import SOCState

def generate_report(state: SOCState) -> dict:
    """Agent 5 - Incident Report Generation Agent"""
    print("Agent 5: Generating Incident Report...")
    event = state.get("normalized_event", {})
    analysis = state.get("log_analysis", {})
    mapping = state.get("mitre_mapping", {})
    risk = state.get("risk_assessment", {})
    
    report = f"""# Security Incident Report

## Incident ID
{event.get('event_id')}

## Classification
{analysis.get('suspected_behavior')}

## MITRE ATT&CK
{mapping.get('technique_id')} — {mapping.get('technique_name')}

## Severity
{risk.get('severity')}

## Risk Score
{risk.get('risk_score')}/100

## Evidence
- Source: {event.get('source_ip')}
- Destination: {event.get('destination_ip')}
- Observed behaviors: {', '.join(analysis.get('observed_behavior', []))}

## Analysis
{mapping.get('reasoning')}
{risk.get('justification')}

## Recommended Actions
1. Investigate source IP ({event.get('source_ip')})
2. Review specific service access logs for {event.get('destination_ip')}
3. Consider temporary block if activity persists.
"""
    return {"incident_report": report}
