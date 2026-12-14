import json
import random
from typing import Optional
from pydantic import BaseModel
from datetime import datetime, timedelta

class SecurityEvent(BaseModel):
    event_id: str
    timestamp: str
    source_ip: str
    destination_ip: str
    protocol: str
    source_port: Optional[int]
    destination_port: Optional[int]
    event_type: Optional[str]
    raw_message: str

def generate_synthetic_event(event_id: int) -> dict:
    """Generate a synthetic raw CSV-like log entry."""
    attack_types = ["Brute Force", "PortScan", "DoS", "Normal"]
    attack_type = random.choice(attack_types)
    
    src_ip = f"192.168.10.{random.randint(10, 200)}"
    dst_ip = f"172.16.0.{random.randint(10, 50)}"
    protocol = "TCP"
    src_port = random.randint(1024, 65535)
    
    if attack_type == "Brute Force":
        dst_port = 22
        pkt_count = random.randint(100, 500)
    elif attack_type == "PortScan":
        dst_port = random.randint(1, 1024)
        pkt_count = random.randint(1, 5)
    elif attack_type == "DoS":
        dst_port = 80
        pkt_count = random.randint(1000, 10000)
    else:
        dst_port = random.choice([80, 443, 8080, 53])
        pkt_count = random.randint(10, 50)
        protocol = "UDP" if dst_port == 53 else "TCP"

    timestamp = (datetime.now() - timedelta(minutes=random.randint(1, 1000))).isoformat()
    
    return {
        "event_id": f"EVT-{event_id:04d}",
        "timestamp": timestamp,
        "source_ip": src_ip,
        "destination_ip": dst_ip,
        "protocol": protocol,
        "source_port": src_port,
        "destination_port": dst_port,
        "flow_duration": random.randint(100, 5000),
        "packet_count": pkt_count,
        "attack_label": attack_type  # Ground truth, hidden from the model
    }

def normalize_event(raw_event: dict) -> dict:
    """Phase 2: Log Normalization Layer."""
    # Convert raw to JSON event schema
    raw_message = f"Connection from {raw_event['source_ip']}:{raw_event['source_port']} to {raw_event['destination_ip']}:{raw_event['destination_port']} protocol {raw_event['protocol']} packets {raw_event['packet_count']}"
    
    normalized = SecurityEvent(
        event_id=raw_event["event_id"],
        timestamp=raw_event["timestamp"],
        source_ip=raw_event["source_ip"],
        destination_ip=raw_event["destination_ip"],
        protocol=raw_event["protocol"],
        source_port=raw_event["source_port"],
        destination_port=raw_event["destination_port"],
        event_type="Network Flow",
        raw_message=raw_message
    )
    
    return {
        "normalized_event": normalized.model_dump(),
        "ground_truth": raw_event["attack_label"]
    }

if __name__ == "__main__":
    print("Generating sample event...")
    raw = generate_synthetic_event(1)
    normalized = normalize_event(raw)
    print(json.dumps(normalized, indent=2))
