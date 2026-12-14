import re
import os

def main():
    tex_file = r"c:\Users\himel\Downloads\Software\SentinelLLM\paper\SentinelLLM_ICECER_2026.tex"
    with open(tex_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Remove Figure 5 (ablation study)
    fig5 = r"""\begin{figure}[htbp]
\centering
\includegraphics[width=\columnwidth]{ablation_study.png}
\caption{Ablation Study Impact on Core Metrics}
\label{fig:ablation}
\end{figure}"""
    content = content.replace(fig5, "")
    content = content.replace(r"Figure \ref{fig:ablation} illustrates the substantial reduction in evidence grounding and report quality when the RAG and Validation modules are removed.", "")
    
    # Also I should fix the label for the example report:
    # "Example Incident Report"
    
    with open(tex_file, 'w', encoding='utf-8') as f:
        f.write(content)
        
if __name__ == "__main__":
    main()
