import re
import os

def main():
    tex_file = r"c:\Users\himel\Downloads\Software\SentinelLLM\paper\SentinelLLM_ICECER_2026.tex"
    with open(tex_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Remove Markdown artifacts
    # Replace ** occurrences
    content = content.replace("**", "")
    # Remove * inside textit tags (e.g. \textit{*Department of Computer Science*})
    content = re.sub(r'\\textit\{\*(.*?)\*\}', r'\\textit{\1}', content)

    # 2. Alert fatigue citation
    # Soften the sentence and remove the mismatched \cite{hassan2020alert}
    old_alert_sentence = r"This fragmented workflow increases workload, contributes to analyst burnout, and risks overlooking critical security incidents \cite{hassan2020alert}."
    new_alert_sentence = r"This fragmented workflow increases the amount of manual analysis required from SOC analysts and can make timely investigation more difficult."
    content = content.replace(old_alert_sentence, new_alert_sentence)
    
    # 3. Clean up the bibliography completely
    bib_start = r"\begin{thebibliography}{00}"
    bib_end = r"\end{thebibliography}"
    
    bib_section = content[content.find(bib_start):content.find(bib_end) + len(bib_end)]
    
    # New clean bibliography block (removing unused ones, formatting correctly)
    new_bib = r"""\begin{thebibliography}{00}

\bibitem{sharafaldin2018toward} I. Sharafaldin, A. H. Lashkari, and A. A. Ghorbani, ``Toward generating a new intrusion detection dataset and intrusion traffic characterization,'' \textit{4th International Conference on Information Systems Security and Privacy (ICISSP)}, 2018.

\bibitem{mitre2023} MITRE Corporation, ``MITRE ATT\&CK Enterprise v14,'' \url{https://attack.mitre.org/}, Accessed 2026.

\bibitem{buczak2015survey} A. L. Buczak and E. Guven, ``A survey of data mining and machine learning methods for cyber security intrusion detection,'' \textit{IEEE Communications Surveys \& Tutorials}, vol. 18, no. 2, pp. 1153--1176, 2015.

\bibitem{ahmad2021explainable} Z. Ahmad et al., ``Explainable artificial intelligence (XAI) in cybersecurity: A survey,'' \textit{IEEE Access}, vol. 9, pp. 182098--182125, 2021.

\bibitem{coelho2024survey} Y. Coelho da Silva and C. B. Westphall, ``A Survey of Large Language Models in Cybersecurity,'' \textit{IEEE Access}, vol. 12, pp. 28000--28025, 2024.

\bibitem{deng2023pentestgpt} Y. Deng et al., ``PentestGPT: An LLM-empowered automated penetration testing tool,'' \textit{ACM SIGSAC Conference on Computer and Communications Security (CCS)}, 2023.

\bibitem{lewis2020retrieval} P. Lewis et al., ``Retrieval-augmented generation for knowledge-intensive NLP tasks,'' \textit{Advances in Neural Information Processing Systems (NeurIPS)}, vol. 33, pp. 9459--9474, 2020.

\bibitem{madcti2025} S. Shah and V. K. Madisetti, ``MAD-CTI: Cyber Threat Intelligence Analysis of the Dark Web Using a Multi-Agent Framework,'' \textit{IEEE Access}, vol. 13, pp. 40158--40168, 2025.

\bibitem{appllm2024} I. Hasanov, S. Virtanen, A. Hakkala, and J. Isoaho, ``Application of Large Language Models in Cybersecurity: A Systematic Literature Review,'' \textit{IEEE Access}, vol. 12, pp. 176751--176778, 2024.

\bibitem{autobnb2025} Z. Liu and A. Anwar, ``AutoBnB-RAG: Enhancing Multi-Agent Incident Response with Retrieval-Augmented Generation,'' arXiv preprint arXiv:2508.13118, 2025.

\end{thebibliography}"""
    content = content.replace(bib_section, new_bib)

    # 4. Numerical inconsistency
    content = content.replace("(0.91 vs. 0.45 for the single-LLM baseline)", "(92.2\\% vs. 45.0\\% for the single-LLM baseline)")

    # 5. CI explanation
    ci_exp = " Confidence intervals were estimated using 1,000-sample bootstrap resampling of the held-out test predictions."
    content = content.replace("This result should be interpreted as agreement with the expert-constructed operational mapping rather than accuracy against native CICIDS2017 ATT\\&CK ground truth.", "This result should be interpreted as agreement with the expert-constructed operational mapping rather than accuracy against native CICIDS2017 ATT\\&CK ground truth." + ci_exp)

    # 6. Risk formula justification (add slightly greater importance)
    content = content.replace("The weights were selected a priori during development based on the intended operational emphasis on detection confidence, evidence strength, and asset criticality, and were fixed before evaluation.", "The weighting scheme was selected a priori to give slightly greater importance to detection confidence while maintaining comparable contributions from evidence strength and simulated asset criticality. The weights were fixed before test-set evaluation and were not tuned using test-set outcomes.")

    # 7. A_impact IP clarification
    content = content.replace("since CICIDS2017 lacks native asset metadata).", "since CICIDS2017 lacks native asset metadata). Destination IP information was used only by the deterministic risk-prioritization component to assign simulated asset criticality and was never included in the JSON representation supplied to the LLM agents.")

    # 8. Leakage Section Clarity & Schema
    content = content.replace("In particular, the attack label, binary label, attack-category name, flow identifiers, capture filenames, The complete list of fields supplied to the LLM is provided in Table \\ref{tab:leakage}.", "In particular, the attack label, binary label, attack-category name, flow identifiers, and capture filenames were excluded. The complete list of fields supplied to the LLM is provided in Table \\ref{tab:leakage}.")
    
    # I also need to update the table itself to include the mock JSON fields
    old_table_ii = r"""Flow Duration & \checkmark & Behavioral feature \\
Packet counts & \checkmark & Behavioral feature \\
Byte statistics & \checkmark & Behavioral feature \\"""
    new_table_ii = r"""\texttt{flow\_duration} & \checkmark & Behavioral feature \\
\texttt{total\_fwd\_packets} & \checkmark & Behavioral feature \\
\texttt{total\_backward\_packets} & \checkmark & Behavioral feature \\
\texttt{total\_length\_of\_fwd\_packets} & \checkmark & Behavioral feature \\"""
    content = content.replace(old_table_ii, new_table_ii)

    # 9. ATT&CK Mapping DoS Hulk Justification
    # Already done in the previous round, but make sure the wording matches.
    
    # 10. Human Evaluation Breakdown
    content = content.replace("(SentinelLLM: 480, LLM+RAG: 420, Single LLM: 314)", "(SentinelLLM: 480 claims, LLM+RAG: 420 claims, Single LLM: 314 claims)")

    # 11. Throughput Exclusion Detail
    content = content.replace("Reported latency is measured from request submission to final validated report, and VRAM represents peak allocated GPU memory.", "Reported latency is measured from request submission to final validated report, and VRAM represents peak allocated GPU memory. Each reported throughput value was calculated from the aggregate processing time across the corresponding 50-event batch, excluding model loading and initialization time.")

    # 12. Soften Wording
    content = content.replace("essential for generating trustworthy, evidence-grounded incident reports.", "essential for generating more consistently grounded and evidence-supported incident reports.")
    content = content.replace("Figure \\ref{fig:mitre_map} demonstrates SentinelLLM's superior ability to map identified threats to specific MITRE ATT\\&CK techniques compared to baseline configurations.", "Figure \\ref{fig:mitre_map} compares the ATT\\&CK mapping agreement of SentinelLLM with the evaluated baseline configurations.")
    content = content.replace("achieving comparable detection performance to traditional numerical baselines while substantially outperforming single-LLM solutions in operational ATT\\&CK mapping agreement, evidence grounding, and report quality.", "achieving comparable detection performance to traditional numerical baselines while achieving higher operational ATT\\&CK mapping agreement, evidence grounding, and report-quality scores than the evaluated single-LLM baseline.")
    
    with open(tex_file, 'w', encoding='utf-8') as f:
        f.write(content)
        
if __name__ == "__main__":
    main()
