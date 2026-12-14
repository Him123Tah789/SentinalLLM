from langgraph.graph import StateGraph, END
from graph.state import SOCState
from agents.log_analysis_agent import analyze_log
from agents.threat_intelligence_agent import retrieve_threat_intelligence
from agents.mitre_mapping_agent import map_to_mitre
from agents.risk_agent import prioritize_risk
from agents.report_agent import generate_report
from agents.validation_agent import validate_report

def should_regenerate(state: SOCState) -> str:
    """Conditional edge for validation"""
    result = state.get("validation_result", {})
    if result.get("status") == "INVALID":
        return "regenerate"
    return "end"

def build_workflow():
    workflow = StateGraph(SOCState)
    
    workflow.add_node("log_analysis", analyze_log)
    workflow.add_node("threat_intelligence", retrieve_threat_intelligence)
    workflow.add_node("mitre_mapping", map_to_mitre)
    workflow.add_node("risk_prioritization", prioritize_risk)
    workflow.add_node("report_generation", generate_report)
    workflow.add_node("validation", validate_report)
    
    workflow.set_entry_point("log_analysis")
    
    workflow.add_edge("log_analysis", "threat_intelligence")
    workflow.add_edge("threat_intelligence", "mitre_mapping")
    workflow.add_edge("mitre_mapping", "risk_prioritization")
    workflow.add_edge("risk_prioritization", "report_generation")
    workflow.add_edge("report_generation", "validation")
    
    workflow.add_conditional_edges(
        "validation",
        should_regenerate,
        {
            "regenerate": "report_generation",
            "end": END
        }
    )
    
    return workflow.compile()

if __name__ == "__main__":
    from data.data_generator import generate_synthetic_event, normalize_event
    
    print("Testing Workflow...")
    raw = generate_synthetic_event(1)
    normalized = normalize_event(raw)
    
    app = build_workflow()
    
    initial_state = {
        "raw_event": raw,
        "normalized_event": normalized["normalized_event"]
    }
    
    final_state = app.invoke(initial_state)
    print("\n--- Final Report ---")
    print(final_state["incident_report"])
