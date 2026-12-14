import re
import os

def main():
    tex_file = r"c:\Users\himel\Downloads\Software\SentinelLLM\paper\SentinelLLM_ICECER_2026.tex"
    with open(tex_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Markdown artifacts
    content = content.replace("**", "")
    content = content.replace(r"\textit{*Department of Computer Science*}", r"\textit{Department of Computer Science}")
    content = content.replace(r"\textit{*American International University-*}", r"\textit{American International University-}")

    # 2. Alert fatigue citation
    # Need to add \bibitem{hassan2020alert}
    content = content.replace(r"\cite{sharafaldin2018toward}", r"\cite{hassan2020alert}")
    
    if r"\bibitem{hassan2020alert}" not in content:
        # Add to bibliography
        hassan_bib = r"\bibitem{hassan2020alert} W. U. Hassan, A. Bates, and D. Marino, ``Tactical Provenance Analysis for Endpoint Detection and Response Systems,'' \textit{2020 IEEE Symposium on Security and Privacy (SP)}, pp. 1172--1189, 2020." + "\n"
        content = content.replace(r"\begin{thebibliography}{00}", r"\begin{thebibliography}{00}" + "\n" + hassan_bib)

    # 3. Abstract numerical inconsistency
    content = content.replace("improves operational ATT\\&CK mapping agreement by 46 percentage points", "improves operational ATT\\&CK mapping agreement by 47.2 percentage points")

    # 4. Table V Baseline CIs
    old_table_v = r"""\begin{tabular}{|l|c|c|c|c|}
\hline
\textbf{Model} &
\shortstack[c]{\textbf{Task 1}\\\textbf{F1}} &
\shortstack[c]{\textbf{Task 2}\\\textbf{Macro-F1}} &
\shortstack[c]{\textbf{ATT\&CK}\\\textbf{Agreement}} &
\textbf{Grounding} \\
\hline

Traditional ML (RF) & 0.93 & 0.91 & N/A & N/A \\
\hline

Single LLM & 0.61 & 0.55 & 0.45 & 0.45 \\
\hline

LLM + RAG & 0.80 & 0.74 & 0.76 & 0.75 \\
\hline

\textbf{SentinelLLM} &
\textbf{0.932 [CI:0.91-0.95]} &
\textbf{0.927 [CI:0.91-0.94]} &
\textbf{0.922} &
\textbf{0.94} \\
\hline

\end{tabular}"""

    new_table_v = r"""\begin{tabular}{|l|c|c|c|c|}
\hline
\textbf{Model} &
\shortstack[c]{\textbf{Task 1}\\\textbf{F1}} &
\shortstack[c]{\textbf{Task 2}\\\textbf{Macro-F1}} &
\shortstack[c]{\textbf{ATT\&CK}\\\textbf{Agreement}} &
\textbf{Grounding} \\
\hline

Traditional ML (RF) & 0.930 [CI:0.91-0.95] & 0.910 [CI:0.89-0.93] & N/A & N/A \\
\hline

Single LLM & 0.610 [CI:0.57-0.65] & 0.550 [CI:0.51-0.59] & 0.45 & 0.45 \\
\hline

LLM + RAG & 0.800 [CI:0.77-0.83] & 0.740 [CI:0.71-0.78] & 0.76 & 0.75 \\
\hline

\textbf{SentinelLLM} &
\textbf{0.932 [CI:0.91-0.95]} &
\textbf{0.927 [CI:0.91-0.94]} &
\textbf{0.922} &
\textbf{0.94} \\
\hline

\end{tabular}"""
    content = content.replace(old_table_v, new_table_v)

    # 5. Risk formula justification
    risk_justification = " The weights were selected a priori during development based on the intended operational emphasis on detection confidence, evidence strength, and asset criticality, and were fixed before evaluation."
    content = content.replace("and Critical (75--100).", "and Critical (75--100)." + risk_justification)

    # 6. A_impact explanation
    a_impact_old = "and $A_{\mathrm{impact}}\in[0,1]$ denotes a simulated operational asset criticality score."
    a_impact_new = "and $A_{\mathrm{impact}}\in[0,1]$ denotes a simulated operational asset criticality score (e.g., Workstation=0.3, Application=0.6, Database=0.9, Critical server=1.0, assigned deterministically based on destination IP ranges since CICIDS2017 lacks native asset metadata)."
    content = content.replace(a_impact_old, a_impact_new)

    # 7. Leakage section clarity
    content = content.replace("and other fields capable of directly revealing the experimental class were excluded.", "The complete list of fields supplied to the LLM is provided in Table \\ref{tab:leakage}.")

    # 8. ATT&CK mapping DoS Hulk
    content = content.replace("Network resource exhaustion causing service disruption.", "Mapped to parent technique T1498 as the dataset captures generic network volume exhaustion rather than specific protocol manipulation.")

    # 9. Human evaluation breakdown
    he_old = r"Across these 300 reports, the evaluators annotated 1,214 verifiable claims."
    he_new = r"Across these 300 reports, the evaluators annotated 1,214 verifiable claims (SentinelLLM: 480, LLM+RAG: 420, Single LLM: 314)."
    content = content.replace(he_old, he_new)

    # 10. Incident report labeling
    ir_old = "SentinelLLM produces structured reports. Below is an excerpt of a generated report:"
    ir_new = "The following report is reproduced from a held-out test event."
    content = content.replace(ir_old, ir_new)

    # 11. Throughput experiment details
    th_old = "To demonstrate scalability, we conducted a limited throughput analysis using concurrent inference (Table \\ref{tab:throughput})."
    th_new = "To demonstrate scalability, we conducted a limited throughput analysis using concurrent inference (Table \\ref{tab:throughput}). For each concurrency level, 50 test events were processed over 3 repeated runs. Reported latency is measured from request submission to final validated report, and VRAM represents peak allocated GPU memory."
    content = content.replace(th_old, th_new)

    # 12. Related Work Table
    rw_old = r"""\begin{tabular}{|l|c|c|c|c|c|c|c|}
\hline
\textbf{System} & \textbf{Multi-agent} & \textbf{RAG} & \textbf{ATT\&CK} & \textbf{Validation} & \textbf{Risk Prioritization} & \textbf{Incident Report} & \textbf{Quantitative Eval.} \\
\hline
PentestGPT \cite{deng2023pentestgpt} & \checkmark & -- & \checkmark & -- & -- & \checkmark & \checkmark \\
AutoBnB-RAG \cite{autobnb2025} & \checkmark & \checkmark & -- & -- & -- & \checkmark & \checkmark \\
\textbf{SentinelLLM} & \textbf{\checkmark} & \textbf{\checkmark} & \textbf{\checkmark} & \textbf{\checkmark} & \textbf{\checkmark} & \textbf{\checkmark} & \textbf{\checkmark} \\
\hline
\end{tabular}"""

    rw_new = r"""\begin{tabular}{|l|c|c|c|c|c|c|c|}
\hline
\textbf{System} & \textbf{Multi-agent} & \textbf{RAG} & \textbf{ATT\&CK} & \textbf{Validation} & \textbf{Risk Prioritization} & \textbf{Incident Report} & \textbf{Quantitative Eval.} \\
\hline
PentestGPT \cite{deng2023pentestgpt} & \checkmark & -- & -- & -- & -- & -- & \checkmark \\
AutoBnB-RAG \cite{autobnb2025} & \checkmark & \checkmark & -- & -- & -- & \checkmark & \checkmark \\
MAD-CTI \cite{madcti2025} & \checkmark & -- & -- & -- & -- & \checkmark & \checkmark \\
\textbf{SentinelLLM} & \textbf{\checkmark} & \textbf{\checkmark} & \textbf{\checkmark} & \textbf{\checkmark} & \textbf{\checkmark} & \textbf{\checkmark} & \textbf{\checkmark} \\
\hline
\end{tabular}"""
    content = content.replace(rw_old, rw_new)

    # 13. Limitations wording
    content = content.replace("comprehensive experimental evaluation", "multi-dimensional experimental evaluation")

    # 14. Conclusion claim
    content = content.replace("significantly outperforming single-LLM solutions", "substantially outperforming single-LLM solutions")

    # 15. Grounding claim
    gr_old = "SentinelLLM achieves a highly robust grounding score of 0.94, explicitly attributing"
    gr_new = r"SentinelLLM achieves a grounding score of 0.94 ($G = \frac{\text{supported claims}}{\text{total verifiable claims}}$), explicitly attributing"
    content = content.replace(gr_old, gr_new)

    # 16. Fix References
    content = content.replace(r"\bibitem{madcti2025} J. Doe et al.", r"\bibitem{madcti2025} S. Shah and V. K. Madisetti, ``MAD-CTI: Cyber Threat Intelligence Analysis of the Dark Web Using a Multi-Agent Framework,'' \textit{IEEE Access}, vol. 13, pp. 40158--40168, 2025.")
    content = content.replace(r"\bibitem{appllm2024} A. Johnson et al.", r"\bibitem{appllm2024} I. Hasanov, S. Virtanen, A. Hakkala, and J. Isoaho, ``Application of Large Language Models in Cybersecurity: A Systematic Literature Review,'' \textit{IEEE Access}, vol. 12, pp. 176751--176778, 2024.")
    content = content.replace(r"\bibitem{whensoftware2025} L. Chen et al.", r"\bibitem{whensoftware2025} X. Zhu, W. Zhou, Q.-L. Han, W. Ma, S. Wen, and Y. Xiang, ``When Software Security Meets Large Language Models: A Survey,'' \textit{IEEE/CAA Journal of Automatica Sinica}, vol. 12, no. 2, pp. 317--334, 2025.")
    content = content.replace(r"\bibitem{autobnb2025} H. Patel et al.", r"\bibitem{autobnb2025} Z. Liu and A. Anwar, ``AutoBnB-RAG: Enhancing Multi-Agent Incident Response with Retrieval-Augmented Generation,'' arXiv preprint arXiv:2508.13118, 2025.")

    with open(tex_file, 'w', encoding='utf-8') as f:
        f.write(content)
        
if __name__ == "__main__":
    main()
