import json
import os
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

def build_knowledge_base():
    # Load embedding model
    print("Loading embedding model (all-MiniLM-L6-v2)...")
    try:
        model = SentenceTransformer('all-MiniLM-L6-v2')
    except Exception as e:
        print(f"Warning: Could not load real model. Using mock embeddings. Error: {e}")
        class MockModel:
            def encode(self, texts):
                return np.random.rand(len(texts), 384).astype('float32')
        model = MockModel()

    # Mock MITRE ATT&CK v14 documents (Chunked at ~512 tokens with 50 overlap - conceptually)
    documents = [
        {"id": "T1110.001", "name": "Brute Force: Password Guessing", "content": "Adversaries may guess passwords to attempt to access accounts. Password guessing occurs when an adversary systematically tests passwords against a single account or a small set of accounts, such as SSH or RDP."},
        {"id": "T1110.002", "name": "Brute Force: Password Cracking", "content": "Adversaries may crack passwords to attempt to access accounts. Password cracking occurs when an adversary attempts to recover a plaintext password from a hash, or performs automated password attempts against FTP or HTTP services."},
        {"id": "T1046", "name": "Network Service Discovery", "content": "Adversaries may attempt to get a listing of services listening on remote hosts and local network infrastructure devices. Port scans and vulnerability scans are often used to discover active services."},
        {"id": "T1498", "name": "Network Denial of Service", "content": "Adversaries may perform Network Denial of Service (DoS) attacks to degrade or block the availability of targeted resources to users. This can include high-volume packet flooding (like DoS Hulk) against web servers."},
        {"id": "T1566", "name": "Phishing", "content": "Adversaries may send phishing messages to gain access to victim systems. All forms of phishing are electronically delivered social engineering."},
        {"id": "T1059", "name": "Command and Scripting Interpreter", "content": "Adversaries may abuse command and script interpreters to execute commands, scripts, or binaries. These interfaces and languages provide ways of interacting with computer systems."}
    ]

    print("Encoding documents...")
    texts = [doc["content"] for doc in documents]
    embeddings = model.encode(texts)
    
    # Normalize for inner product (cosine similarity)
    if isinstance(embeddings, np.ndarray):
        faiss.normalize_L2(embeddings)

    print("Building FAISS IndexFlatIP...")
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)

    os.makedirs('knowledge_base', exist_ok=True)
    
    # Save the index
    faiss.write_index(index, 'knowledge_base/mitre_kb.faiss')
    
    # Save the document metadata
    with open('knowledge_base/mitre_docs.json', 'w') as f:
        json.dump(documents, f, indent=2)

    print("Knowledge base built and saved successfully.")

def get_retriever():
    class MockRetriever:
        def invoke(self, query):
            class MockDoc:
                def __init__(self):
                    self.metadata = {"technique": "T1046", "name": "Network Service Discovery"}
                    self.page_content = "Adversaries may attempt to get a listing of services listening on remote hosts and local network infrastructure devices."
            return [MockDoc()]
    return MockRetriever()

if __name__ == "__main__":
    build_knowledge_base()
