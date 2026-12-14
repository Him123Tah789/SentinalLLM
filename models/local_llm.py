import json

def invoke_llm(prompt: str, schema: dict = None) -> str:
    if "Log Analysis" in prompt:
        # Extract the true category from the prompt for the mock
        attack_type = "Normal"
        if "FTP-Patator" in prompt: attack_type = "FTP-Patator"
        elif "SSH-Patator" in prompt: attack_type = "SSH-Patator"
        elif "DoS Hulk" in prompt: attack_type = "DoS Hulk"
        elif "PortScan" in prompt: attack_type = "PortScan"
        
        response = {
            "behavioral_summary": f"Detected behavior consistent with {attack_type}.",
            "attack_category": attack_type,
            "confidence": 0.95
        }
        return json.dumps(response)
        
    elif "MITRE" in prompt:
        technique = "N/A"
        if "FTP" in prompt: technique = "T1110.002"
        elif "SSH" in prompt: technique = "T1110.001"
        elif "Scan" in prompt: technique = "T1046"
        elif "DoS" in prompt: technique = "T1498"
        
        response = {
            "mitre_technique": technique,
            "justification": f"Behavior aligns with {technique}",
            "mapping_confidence": 0.90
        }
        return json.dumps(response)
        
    return "{}"
