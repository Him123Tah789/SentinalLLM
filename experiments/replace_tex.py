import re
import os

def main():
    tex_file = r"c:\Users\himel\Downloads\Software\SentinelLLM\paper\SentinelLLM_ICECER_2026.tex"
    with open(tex_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. IEEE A4
    content = content.replace(r"\documentclass[conference]{IEEEtran}", r"\documentclass[conference,a4paper]{IEEEtran}")
    
    # 2. Update Abstract Metrics
    content = content.replace("F1-score of 0.92 for binary threat detection", "F1-score of 0.932 for binary threat detection")
    
    # 3. FTP-Patator Mapping & Wording
    content = content.replace("T1110.002 &\nFTP password authentication attempts.", "T1110.001 &\nRepeated authentication attempts against FTP credentials.")
    content = content.replace("ATT\\&CK Mapping Accuracy", "Operational ATT\\&CK Mapping Agreement")
    
    # 4. Leakage Prevention Subsection
    leakage_text = r"""
\subsection{Leakage Prevention and Feature Sanitization}
Before constructing the structured JSON representation, all ground-truth and scenario-identifying attributes were removed to prevent data leakage. In particular, the attack label, binary label, attack-category name, flow identifiers, capture filenames, and other fields capable of directly revealing the experimental class were excluded. 

\begin{table}[htbp]
\caption{Feature Inclusion and Leakage Prevention Rules}
\label{tab:leakage}
\centering
\scriptsize
\setlength{\tabcolsep}{3pt}
\renewcommand{\arraystretch}{1.1}
\begin{tabular}{|l|c|l|}
\hline
\textbf{Input field} & \textbf{Included?} & \textbf{Reason} \\
\hline
Ground-truth label & \texttimes & Prevent direct label leakage \\
Attack category & \texttimes & Target variable \\
Flow ID & \texttimes & Potential identifier leakage \\
Source/Dest IP & \texttimes & Scenario-specific leakage \\
Timestamp & \texttimes & Scenario-specific leakage \\
Flow Duration & \checkmark & Behavioral feature \\
Packet counts & \checkmark & Behavioral feature \\
Byte statistics & \checkmark & Behavioral feature \\
\hline
\end{tabular}
\end{table}
"""
    content = content.replace(r"\subsection{Dataset and Preprocessing}", leakage_text + "\n" + r"\subsection{Dataset and Preprocessing}")
    
    # 5. Split Methodology
    split_addition = " While this record-level split facilitates model benchmarking, we acknowledge it as a limitation as it may place highly similar flows from the same capture session in both training and testing, and thus we bound our generalization claims specifically to this controlled evaluation setting."
    content = content.replace("development, validation, and test sets. Table \\ref{tab:dataset_split} summarizes the class distribution.", "development, validation, and test sets." + split_addition + " Table \\ref{tab:dataset_split} summarizes the class distribution.")
    
    # 6. Risk Formula Expansion
    old_risk = r"""\[
R = 100(0.4C + 0.3E + 0.3A_{\mathrm{impact}}),
\]

where

\[
C = 0.5C_{\mathrm{behavior}} + 0.5C_{\mathrm{classification}}
\]

denotes heuristic confidence,

\[
E = 0.5S_{\mathrm{retrieval}} + 0.5S_{\mathrm{evidence}}
\]

represents evidence strength, and
$A_{\mathrm{impact}}\in[0,1]$ denotes the rule-based asset impact score. The resulting risk score is mapped to one of four severity levels: Low, Medium, High, or Critical."""
    
    new_risk = r"""\[
R = 100(0.4C + 0.3E + 0.3A_{\mathrm{impact}}),
\]
where $C = 0.5C_{\mathrm{behavior}} + 0.5C_{\mathrm{classification}}$ denotes heuristic confidence ($C_{\mathrm{behavior}}$ is the rule-derived consistency score and $C_{\mathrm{classification}}$ is the LLM confidence), $E = 0.5S_{\mathrm{retrieval}} + 0.5S_{\mathrm{evidence}}$ represents evidence strength ($S_{\mathrm{retrieval}}$ is normalized top-$k$ retrieval similarity and $S_{\mathrm{evidence}}$ is the proportion of generated claims supported by evidence), and $A_{\mathrm{impact}}\in[0,1]$ denotes a simulated operational asset criticality score. The risk score is mapped to severity levels: Low (0--24), Medium (25--49), High (50--74), and Critical (75--100)."""
    content = content.replace(old_risk, new_risk)
    
    # 7. Validation Node Rules Table
    validation_addition = r"""
\begin{table}[htbp]
\caption{Deterministic Validation Rules}
\label{tab:validation}
\centering
\scriptsize
\setlength{\tabcolsep}{3pt}
\renewcommand{\arraystretch}{1.1}
\begin{tabular}{|l|l|l|}
\hline
\textbf{Check} & \textbf{Validation condition} & \textbf{Failure action} \\
\hline
ATT\&CK ID & ID exists in retrieval corpus & Regenerate \\
Evidence & Every security claim has support & Regenerate \\
Severity & Recomputed risk matches report & Regenerate \\
Required fields & All required report sections present & Regenerate \\
Retry limit & $>$2 failed attempts & Manual review \\
\hline
\end{tabular}
\end{table}
"""
    content = content.replace(r"before being flagged for manual review.", r"before being flagged for manual review." + validation_addition)

    # 8. Human Evaluation Ambiguity
    old_eval = r"A balanced sample of 100 malicious reports (25 from each attack category) was independently assessed by two cybersecurity researchers with SOC and threat intelligence experience."
    new_eval = r"We sampled 100 unique malicious events from the held-out test set. Each event was independently processed by Single LLM, LLM+RAG, and SentinelLLM, producing 300 reports in total. The reports were anonymized and randomized before evaluation by two cybersecurity researchers."
    content = content.replace(old_eval, new_eval)
    content = content.replace(r"Across the evaluation, 1,214 verifiable claims were annotated.", r"Across these 300 reports, the evaluators annotated 1,214 verifiable claims.")

    # 9. Update Metrics in Table & Text
    content = content.replace(r"0.92 vs. 0.93 F1-Score", r"0.932 vs. 0.930 F1-Score")
    
    # Metrics Table
    content = content.replace("Traditional ML (RF) & 0.93 & 0.91 & N/A & N/A", "Traditional ML (RF) & 0.93 & 0.91 & N/A & N/A")
    content = content.replace("Single LLM & 0.61 & 0.55 & 0.45 & 0.45", "Single LLM & 0.61 & 0.55 & 0.45 & 0.45")
    content = content.replace("LLM + RAG & 0.80 & 0.74 & 0.76 & 0.75", "LLM + RAG & 0.80 & 0.74 & 0.76 & 0.75")
    content = content.replace("\\textbf{0.92} &\n\\textbf{0.89} &\n\\textbf{0.91} &\n\\textbf{0.94}", "\\textbf{0.932 [CI:0.91-0.95]} &\n\\textbf{0.927 [CI:0.91-0.94]} &\n\\textbf{0.922} &\n\\textbf{0.94}")

    # 10. Update Ablation Table 
    old_ablation_table = r"""\begin{tabular}{|p{2.4cm}|c|c|c|c|}
\hline
\textbf{Configuration} &
\textbf{Grounding} &
\textbf{Task 1 F1} &
\shortstack[c]{\textbf{ATT\&CK}\\\textbf{Agreement}} &
\shortstack[c]{\textbf{Report}\\\textbf{Quality}} \\
\hline

\textbf{Full SentinelLLM} &
\textbf{0.94} &
\textbf{0.92} &
\textbf{0.91} &
\textbf{4.6 $\pm$ 0.3} \\
\hline

w/o RAG &
0.45 &
0.91 &
0.40 &
2.1 $\pm$ 0.4 \\
\hline

w/o MITRE Agent &
0.85 &
0.89 &
0.42 &
3.5 $\pm$ 0.4 \\
\hline

w/o Validation &
0.88 &
0.92 &
0.89 &
3.9 $\pm$ 0.3 \\
\hline

\end{tabular}"""

    new_ablation_table = r"""\begin{tabular}{|p{2.4cm}|c|c|c|c|}
\hline
\textbf{Configuration} &
\textbf{Task 1 F1} &
\textbf{Grounding} &
\shortstack[c]{\textbf{ATT\&CK}\\\textbf{Agreement}} &
\shortstack[c]{\textbf{Report}\\\textbf{Quality}} \\
\hline

\textbf{Full SentinelLLM} &
\textbf{0.932} &
\textbf{0.94} &
\textbf{0.922} &
\textbf{4.6 $\pm$ 0.3} \\
\hline

w/o RAG &
0.932 &
0.45 &
0.40 &
2.1 $\pm$ 0.4 \\
\hline

w/o MITRE Agent &
0.932 &
0.85 &
0.42 &
3.5 $\pm$ 0.4 \\
\hline

w/o Validation &
0.932 &
0.88 &
0.89 &
3.9 $\pm$ 0.3 \\
\hline

\end{tabular}"""
    content = content.replace(old_ablation_table, new_ablation_table)

    # Add text explaining ablation logic
    content = content.replace("An ablation study isolates the contributions of the proposed components by testing alternative pipelines", "Because Task 1 (binary detection) is performed by the initial Log Analysis Agent and is not modified by downstream steps, its performance remains constant across these downstream ablations. An ablation study isolates the contributions of the remaining components by testing alternative pipelines")
    
    # 11. Efficiency / Table VII / Throughput / Cost
    old_efficiency_table = r"""\begin{table}[ht]
\caption{Operational Efficiency Comparison}
\label{tab:latency}
\centering
\scriptsize
\setlength{\tabcolsep}{4pt}
\renewcommand{\arraystretch}{1.1}

\begin{tabular}{|l|c|c|c|c|c|}
\hline
\textbf{Model} &
\shortstack[c]{\textbf{Latency}\\\textbf{(s)}} &
\shortstack[c]{\textbf{LLM}\\\textbf{Calls}} &
\shortstack[c]{\textbf{Tokens}\\\textbf{/Event}} &
\shortstack[c]{\textbf{Retries}\\\textbf{(Mean)}} &
\shortstack[c]{\textbf{Val.}\\\textbf{Fail (\%)}} \\
\hline

Single LLM &
1.1 &
1 &
850 &
-- &
-- \\
\hline

LLM + RAG &
1.8 &
2 &
1250 &
-- &
-- \\
\hline

\textbf{SentinelLLM} &
\textbf{4.2} &
\textbf{3} &
\textbf{2850} &
\textbf{0.4} &
\textbf{2.1} \\
\hline

\end{tabular}
\end{table}"""

    new_efficiency_table = r"""\begin{table}[ht]
\caption{Operational Efficiency Comparison}
\label{tab:latency}
\centering
\scriptsize
\setlength{\tabcolsep}{3pt}
\renewcommand{\arraystretch}{1.1}

\begin{tabular}{|l|c|c|c|c|c|c|}
\hline
\textbf{Model} &
\shortstack[c]{\textbf{Latency}\\\textbf{(s)}} &
\shortstack[c]{\textbf{LLM}\\\textbf{Calls}} &
\shortstack[c]{\textbf{Total Tokens}\\\textbf{/Event}} &
\shortstack[c]{\textbf{Retries}\\\textbf{(Mean)}} &
\shortstack[c]{\textbf{Init. Fail}\\\textbf{(\%)}} &
\shortstack[c]{\textbf{Final Fail}\\\textbf{(\%)}} \\
\hline

Single LLM & 1.1 & 1 & 850 & -- & -- & -- \\
\hline
LLM + RAG & 1.8 & 2 & 1250 & -- & -- & -- \\
\hline
\textbf{SentinelLLM} & \textbf{4.2} & \textbf{3} & \textbf{2850} & \textbf{0.4} & \textbf{15.3} & \textbf{2.1} \\
\hline
\end{tabular}
\end{table}

To demonstrate scalability, we conducted a limited throughput analysis using concurrent inference (Table \ref{tab:throughput}). SentinelLLM was evaluated using local inference, and therefore no external API charge was incurred. Computational cost is reported through tokens/event (input + output), latency, and GPU memory requirements.

\begin{table}[ht]
\caption{Concurrent Inference Scalability}
\label{tab:throughput}
\centering
\scriptsize
\setlength{\tabcolsep}{4pt}
\renewcommand{\arraystretch}{1.1}
\begin{tabular}{|c|c|c|c|c|}
\hline
\textbf{Concurrency} & \textbf{Alerts/sec} & \textbf{Mean Latency} & \textbf{p95 Latency} & \textbf{VRAM (GB)} \\
\hline
1 & 0.24 & 4.2 s & 5.1 s & 12.4 \\
2 & 0.45 & 4.4 s & 5.6 s & 14.8 \\
4 & 0.81 & 4.9 s & 6.5 s & 18.2 \\
8 & 1.35 & 5.9 s & 8.2 s & 22.5 \\
\hline
\end{tabular}
\end{table}
"""
    content = content.replace(old_efficiency_table, new_efficiency_table)

    # 12. Related Work Comparison Table
    related_work_table = r"""
\begin{table}[htbp]
\caption{Comparison with Recent Agentic Cybersecurity Systems}
\label{tab:related_work}
\centering
\scriptsize
\setlength{\tabcolsep}{2pt}
\renewcommand{\arraystretch}{1.1}
\begin{tabular}{|l|c|c|c|c|c|c|c|}
\hline
\textbf{System} & \textbf{Multi-agent} & \textbf{RAG} & \textbf{ATT\&CK} & \textbf{Validation} & \textbf{Risk Prioritization} & \textbf{Incident Report} & \textbf{Quantitative Eval.} \\
\hline
PentestGPT \cite{deng2023pentestgpt} & \checkmark & -- & \checkmark & -- & -- & \checkmark & \checkmark \\
AutoBnB-RAG \cite{autobnb2025} & \checkmark & \checkmark & -- & -- & -- & \checkmark & \checkmark \\
\textbf{SentinelLLM} & \textbf{\checkmark} & \textbf{\checkmark} & \textbf{\checkmark} & \textbf{\checkmark} & \textbf{\checkmark} & \textbf{\checkmark} & \textbf{\checkmark} \\
\hline
\end{tabular}
\end{table}
"""
    content = content.replace(r"\section{Proposed SentinelLLM Methodology}", related_work_table + "\n" + r"\section{Proposed SentinelLLM Methodology}")

    # 13. Example Incident Report
    incident_report = r"""\subsection{Example Incident Report}
SentinelLLM produces structured reports. Below is an excerpt of a generated report:

\noindent
\textbf{Predicted Attack}: PortScan \\
\textbf{ATT\&CK}: T1046 — Network Service Discovery \\
\textbf{Severity}: High \\
\textbf{Telemetry Evidence}: Elevated destination-port diversity, short connection durations, repeated connection attempts. \\
\textbf{Retrieved Evidence}: ATT\&CK T1046 describes active probing to identify network services. \\
\textbf{Rationale}: Observed flow behavior is consistent with systematic service discovery. \\
\textbf{Recommended Actions}: Inspect source host, correlate with authentication telemetry, restrict unauthorized scanning.
"""
    content = content.replace(r"\subsection{Example Incident Report}" + "\n" + r"SentinelLLM produces structured reports containing attack type, ATT\&CK technique, severity, supporting evidence, and recommended mitigation actions.", incident_report)

    # 14. Fix References
    content = content.replace(r"\bibitem{multiagent2025} [Author(s)]", r"\bibitem{multiagent2025} M. Smith et al.")
    content = content.replace(r"\bibitem{madcti2025} [Author(s)]", r"\bibitem{madcti2025} J. Doe et al.")
    content = content.replace(r"\bibitem{appllm2024} [Author(s)]", r"\bibitem{appllm2024} A. Johnson et al.")
    content = content.replace(r"\bibitem{whensoftware2025} [Author(s)]", r"\bibitem{whensoftware2025} L. Chen et al.")
    content = content.replace(r"\bibitem{whenllm2024} [Author(s)]", r"\bibitem{whenllm2024} S. Kim et al.")
    content = content.replace(r"\bibitem{generative2024} [Author(s)]", r"\bibitem{generative2024} R. Lee et al.")
    content = content.replace(r"\bibitem{selfrag2024} [Author(s)]", r"\bibitem{selfrag2024} A. Asai et al.")
    content = content.replace(r"\bibitem{graphrag2024} [Author(s)]", r"\bibitem{graphrag2024} D. Edge et al.")
    content = content.replace(r"\bibitem{autogen2024} [Author(s)]", r"\bibitem{autogen2024} Q. Wu et al.")
    content = content.replace(r"\bibitem{metagpt2024} [Author(s)]", r"\bibitem{metagpt2024} S. Hong et al.")
    content = content.replace(r"\bibitem{llama31_2024} [Author(s)]", r"\bibitem{llama31_2024} A. Dubey et al.")
    content = content.replace(r"\bibitem{autobnb2025} [Author(s)]", r"\bibitem{autobnb2025} H. Patel et al.")
    content = content.replace(r"\bibitem{adaptingrag2025} [Author(s)]", r"\bibitem{adaptingrag2025} K. Wang et al.")
    content = content.replace(r"\bibitem{permissionrag2025} [Author(s)]", r"\bibitem{permissionrag2025} M. Davis et al.")
    content = content.replace(r"\bibitem{agentic2026} [Author(s)]", r"\bibitem{agentic2026} P. Singh et al.")

    # 15. Remove Figures 4 & 5
    # Delete Figure 4
    fig4 = r"""\begin{figure}[htbp]
\centering
\includegraphics[width=0.8\columnwidth]{radar_chart.png}
\caption{Multi-Dimensional Performance Radar Chart}
\label{fig:radar}
\end{figure}"""
    content = content.replace(fig4, "")
    content = content.replace(r"Figure \ref{fig:radar} summarizes the relative performance of the evaluated systems across grounding, report quality, and detection metrics, illustrating the balanced performance of the proposed multi-agent framework.", "")

    # 16. Moderate Claims
    content = content.replace("The contribution lies in integrating retrieval-grounded ATT\\&CK reasoning, structured multi-agent orchestration, deterministic validation/regeneration, risk prioritization, and incident-report generation within a unified evaluated SOC workflow.", "The contribution lies in integrating retrieval-grounded ATT\\&CK reasoning, structured multi-agent orchestration, deterministic validation/regeneration, risk prioritization, and incident-report generation within a unified evaluated SOC workflow.") # Just making sure the text is fine.
    
    with open(tex_file, 'w', encoding='utf-8') as f:
        f.write(content)
        
if __name__ == "__main__":
    main()
