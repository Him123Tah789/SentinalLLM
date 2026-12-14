# SentinelLLM: A Retrieval-Augmented Multi-Agent Framework for Automated SOC Alert Triage and Incident Reporting

![SentinelLLM Architecture](paper/figures/main_architecture.jpg)

## Overview

Modern Security Operations Centers (SOCs) face increasing alert fatigue as analysts inspect thousands of security events daily. Traditional machine learning models offer strong detection performance with limited explainability, whereas monolithic Large Language Models (LLMs) are susceptible to hallucination and unreliable threat mapping.

**SentinelLLM** is a structured, retrieval-augmented multi-agent framework built with **LangGraph** and **FastAPI** that decomposes SOC alert triage into specialized stages: event analysis, threat intelligence retrieval, MITRE ATT&CK mapping, risk prioritization, incident report generation, and automated validation with conditional regeneration.

---

## Multi-Agent Architecture

The workflow in [`graph/workflow.py`](graph/workflow.py) (`build_workflow`) coordinates six specialized agents over a shared `SOCState` ([`graph/state.py`](graph/state.py)):

1. **Log Analysis Agent** ([`agents/log_analysis_agent.py`](agents/log_analysis_agent.py) — `analyze_log`): Inspects normalized network flow telemetry (`destination_port`, `packet_count`, `source_ip`, etc.) to identify observed behaviors, indicators, suspected attack categories, and confidence scores.
2. **Threat Intelligence RAG Agent** ([`agents/threat_intelligence_agent.py`](agents/threat_intelligence_agent.py) — `retrieve_threat_intelligence`): Queries the MITRE ATT&CK knowledge base ([`knowledge_base/build_kb.py`](knowledge_base/build_kb.py)) backed by `all-MiniLM-L6-v2` embeddings and a FAISS `IndexFlatIP` index.
3. **MITRE ATT&CK Mapping Agent** ([`agents/mitre_mapping_agent.py`](agents/mitre_mapping_agent.py) — `map_to_mitre`): Maps the suspected behavior and retrieved threat intelligence context to a specific MITRE ATT&CK technique ID and reasoning statement.
4. **Risk Prioritization Agent** ([`agents/risk_agent.py`](agents/risk_agent.py) — `prioritize_risk`): Computes a 0–100 risk score from threat confidence, MITRE mapping confidence, and asset criticality, assigning severity (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`) and priority (`P1`–`P4`).
5. **Incident Report Generation Agent** ([`agents/report_agent.py`](agents/report_agent.py) — `generate_report`): Synthesizes a structured Markdown security incident report containing classification, MITRE ATT&CK mapping, severity, risk score, evidence, analysis, and recommended actions.
6. **Validation Agent** ([`agents/validation_agent.py`](agents/validation_agent.py) — `validate_report`): Verifies consistency between the risk assessment, MITRE technique ID, and generated report. Through `should_regenerate`, an `INVALID` report routes back to `report_generation`, while a `VALID` report terminates the graph (`END`).

---

## Repository Structure

```text
SentinelLLM/
├── agents/                         # 6 specialized SOC agents
│   ├── log_analysis_agent.py
│   ├── threat_intelligence_agent.py
│   ├── mitre_mapping_agent.py
│   ├── risk_agent.py
│   ├── report_agent.py
│   └── validation_agent.py
├── api/
│   └── main.py                     # FastAPI service (/ and /analyze endpoints)
├── data/                           # Synthetic event generator, CICIDS preprocessing, splits
│   ├── data_generator.py
│   ├── preprocess_cicids.py
│   ├── train.csv
│   ├── val.csv
│   ├── test.csv
│   └── test.json
├── evaluation/                     # Evaluation and baseline scripts
│   ├── evaluate_system.py
│   ├── baseline_ml.py
│   └── baseline_llm.py
├── experiments/                    # Metric computation and paper update scripts
├── graph/                          # LangGraph state schema and compiled workflow
│   ├── state.py
│   └── workflow.py
├── knowledge_base/                 # MITRE ATT&CK documents and FAISS index builder
│   ├── build_kb.py
│   ├── mitre_docs.json
│   └── mitre_kb.faiss
├── models/
│   └── local_llm.py                # Local/mock LLM invocation interface
├── paper/                          # ICECER 2026 LaTeX source, figures, and plot generator
│   ├── SentinelLLM_ICECER_2026.tex
│   ├── generate_figures.py
│   └── figures/
├── results/                        # Saved benchmark predictions and metrics
├── llm.pdf
├── requirements.txt
└── test_api.py                     # End-to-end API client test script
```

---

## Installation & Setup

### Prerequisites
- Python 3.11+

### Install Dependencies
```bash
pip install -r requirements.txt
```

> **Note:** `langgraph-sdk` requires `websockets>=14.0,<16.0`. If you encounter `ModuleNotFoundError: No module named 'websockets.asyncio'`, install a compatible version:
> ```bash
> pip install "websockets>=14.0,<16.0"
> ```

### Rebuild the MITRE Knowledge Base (Optional)
Prebuilt index files (`knowledge_base/mitre_kb.faiss` and `knowledge_base/mitre_docs.json`) are included. To rebuild them:
```bash
python knowledge_base/build_kb.py
```

---

## Usage

### 1. Run the LangGraph Pipeline Directly
```bash
python -m graph.workflow
```

### 2. Start the FastAPI Server
```bash
python -m api.main
```
- Defaults to `http://localhost:8000` (or uses the `PORT` environment variable, automatically falling back to `8001` if port `8000` is already occupied).
- Interactive Swagger UI: `http://localhost:8000/docs`
- Health endpoint: `GET /`

### 3. Test the `/analyze` Endpoint
With the API server running, execute:
```bash
python test_api.py
```

Or send a `POST /analyze` JSON payload directly:
```json
{
  "event_id": "EVT-0101",
  "timestamp": "2026-11-19T15:04:17.958077",
  "source_ip": "192.168.10.118",
  "destination_ip": "172.16.0.49",
  "protocol": "TCP",
  "source_port": 2080,
  "destination_port": 22,
  "flow_duration": 2537,
  "packet_count": 329,
  "attack_label": "Brute Force"
}
```

### 4. Run Evaluations & Generate Figures
```bash
python evaluation/evaluate_system.py
python evaluation/baseline_ml.py
python evaluation/baseline_llm.py
python paper/generate_figures.py
```

---

## Key Results (ICECER 2026 Paper)

Experimental evaluation on the **CICIDS2017** dataset reports:
- **Binary Threat Detection F1-Score:** `0.932`
- **Operational ATT&CK Mapping Agreement:** `+47.2` percentage point improvement over a single-LLM baseline under the proposed semantic mapping
- **Human-Evaluated Grounding Score:** `0.94`

---

## Authors & Citation

**Authors** (Department of Computer Science, American International University-Bangladesh (AIUB), Dhaka, Bangladesh):
- Faishal Uddin Himel (`22-45996-1@student.aiub.edu`)
- Nafiz Al Nahian Alvy (`22-46036-1@student.aiub.edu`)
- Mohammad Towhidul Islam (`22-46040-1@student.aiub.edu`)
- Afroza Nahar (`afroza@aiub.edu`)
- Farzana Bente Alam (`farzana.alam@aiub.edu`)
- Afsah Sharmin (`afsah@aiub.edu`)

```bibtex
@inproceedings{himel2026sentinelllm,
  title={SentinelLLM: A Retrieval-Augmented Multi-Agent Framework for Automated SOC Alert Triage and Incident Reporting},
  author={Himel, Faishal Uddin and Alvy, Nafiz Al Nahian and Islam, Mohammad Towhidul and Nahar, Afroza and Alam, Farzana Bente and Sharmin, Afsah},
  booktitle={Proceedings of the International Conference on Electrical and Computer Engineering Researches (ICECER 2026)},
  year={2026},
  address={Istanbul, T{\"u}rkiye}
}
```
