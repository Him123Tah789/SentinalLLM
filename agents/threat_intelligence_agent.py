from graph.state import SOCState
from knowledge_base.build_kb import get_retriever

def retrieve_threat_intelligence(state: SOCState) -> dict:
    """Agent 2 - Threat Intelligence RAG Agent"""
    print("Agent 2: Retrieving Threat Intelligence...")
    analysis = state.get("log_analysis", {})
    query = analysis.get("suspected_behavior", "")
    
    try:
        retriever = get_retriever()
        docs = retriever.invoke(query)
        
        retrieved_context = []
        for d in docs:
            retrieved_context.append({
                "source": "MITRE ATT&CK",
                "technique": d.metadata.get("technique", "Unknown"),
                "name": d.metadata.get("name", "Unknown"),
                "content": d.page_content,
                "relevance_score": 0.85 # Mocked for prototype
            })
    except Exception as e:
        print(f"RAG Retrieval failed: {e}")
        retrieved_context = []
        
    return {"retrieved_context": retrieved_context}
