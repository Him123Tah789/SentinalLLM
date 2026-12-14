import json
import random
import pandas as pd
import numpy as np
import os
from sklearn.model_selection import train_test_split

SEED = 42
TOTAL_SAMPLES = 5000
ATTACK_MAPPING = {
    "Normal": "N/A",
    "FTP-Patator": "T1110.002",
    "SSH-Patator": "T1110.001",
    "PortScan": "T1046",
    "DoS Hulk": "T1498"
}

def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)

def generate_cicids_features(category):
    """Generate realistic numerical features based on the attack category."""
    if category == "Normal":
        port = random.choice([80, 443, 53, 8080])
        flow_duration = random.randint(100, 20000)
        packet_count = random.randint(5, 50)
        repeated = 0
    elif category == "FTP-Patator":
        port = 21
        flow_duration = random.randint(50000, 500000)
        packet_count = random.randint(1000, 5000)
        repeated = 1
    elif category == "SSH-Patator":
        port = 22
        flow_duration = random.randint(10000, 100000)
        packet_count = random.randint(500, 2000)
        repeated = 1
    elif category == "PortScan":
        port = random.randint(1, 1024)
        flow_duration = random.randint(10, 500)
        packet_count = random.randint(1, 3)
        repeated = 0
    elif category == "DoS Hulk":
        port = 80
        flow_duration = random.randint(100000, 1000000)
        packet_count = random.randint(10000, 50000)
        repeated = 1
    else:
        raise ValueError("Unknown category")
    
    return port, flow_duration, packet_count, repeated

def generate_dataset():
    set_seed(SEED)
    
    # Paper: 2000 normal, 3000 malicious distributed across 4 categories (750 each)
    categories = ["Normal"] * 2000 + ["FTP-Patator"] * 750 + ["SSH-Patator"] * 750 + ["PortScan"] * 750 + ["DoS Hulk"] * 750
    
    data = []
    for i, cat in enumerate(categories):
        port, duration, packets, repeated = generate_cicids_features(cat)
        label = 0 if cat == "Normal" else 1
        data.append({
            "event_id": f"EVT-{i:05d}",
            "dest_port": port,
            "flow_duration": duration,
            "packet_count": packets,
            "repeated_connections": repeated,
            "attack_category": cat,
            "binary_label": label,
            "mitre_technique": ATTACK_MAPPING[cat]
        })
        
    df = pd.DataFrame(data)
    
    # 70/15/15 split stratified by attack category
    train_df, temp_df = train_test_split(df, test_size=0.30, stratify=df['attack_category'], random_state=SEED)
    val_df, test_df = train_test_split(temp_df, test_size=0.50, stratify=temp_df['attack_category'], random_state=SEED)
    
    return train_df, val_df, test_df, df

def save_to_json(df, filename):
    records = df.to_dict(orient='records')
    with open(filename, 'w') as f:
        json.dump(records, f, indent=2)

if __name__ == "__main__":
    os.makedirs(os.path.dirname(os.path.abspath(__file__)), exist_ok=True)
    
    train_df, val_df, test_df, full_df = generate_dataset()
    
    print(f"Generated 5,000 deterministic samples (Seed: {SEED})")
    print(f"Train: {len(train_df)}, Val: {len(val_df)}, Test: {len(test_df)}")
    
    # Save CSVs for Random Forest
    train_df.to_csv("c:/Users/himel/Downloads/Software/SentinelLLM/data/train.csv", index=False)
    val_df.to_csv("c:/Users/himel/Downloads/Software/SentinelLLM/data/val.csv", index=False)
    test_df.to_csv("c:/Users/himel/Downloads/Software/SentinelLLM/data/test.csv", index=False)
    
    # Save JSON for LLMs
    save_to_json(test_df, "c:/Users/himel/Downloads/Software/SentinelLLM/data/test.json")
    print("Dataset generation complete. Saved to data/ directory.")
