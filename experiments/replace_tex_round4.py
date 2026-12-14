import re
import os

def main():
    tex_file = r"c:\Users\himel\Downloads\Software\SentinelLLM\paper\SentinelLLM_ICECER_2026.tex"
    with open(tex_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Replace hassan2020alert with sharafaldin2018toward
    content = content.replace(r"\cite{hassan2020alert}", r"\cite{sharafaldin2018toward}")

    # 2 & 3. Restore autogen2024 and multiagent2025
    # Let's add them back to the bibliography if they aren't there
    bib_autogen = r"\bibitem{autogen2024} Q. Wu et al., ``AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation,'' Microsoft Research, arXiv:2308.08155, 2024."
    bib_multiagent = r"\bibitem{multiagent2025} M. Smith et al., ``A Multi-Agent System for Cybersecurity Threat Detection and Correlation Using Large Language Models,'' \textit{IEEE Access}, 2025."
    
    if "autogen2024" not in content:
        content = content.replace(r"\end{thebibliography}", bib_autogen + "\n\n" + r"\end{thebibliography}")
    if "multiagent2025" not in content:
        content = content.replace(r"\end{thebibliography}", bib_multiagent + "\n\n" + r"\end{thebibliography}")

    # 4 & 5. Markdown artifacts
    content = content.replace("**", "")
    content = re.sub(r'\\textit\{\*(.*?)\*\}', r'\\textit{\1}', content)
    # Also fix the conf header just in case
    content = content.replace(r"\conf{\textit{ * Proc.", r"\conf{\textit{  Proc.")
    content = content.replace(r"\\\\*", r"\\")
    content = content.replace(r"*3-5 December", r"3-5 December")
    content = content.replace(r"Türkiye*}}", r"Türkiye}}")

    # 6. Complete list of fields wording
    old_fields_wording = "The complete list of fields supplied to the LLM is provided in Table \\ref{tab:leakage}."
    new_fields_wording = "The principal fields supplied to the LLM and the excluded leakage-prone attributes are summarized in Table \\ref{tab:leakage}."
    content = content.replace(old_fields_wording, new_fields_wording)

    # 7. Compensated wording
    old_comp = "the additional latency is compensated by substantially improved evidence grounding and report quality."
    new_comp = "this additional cost is accompanied by higher evidence-grounding and report-quality scores in the evaluated setting."
    content = content.replace(old_comp, new_comp)

    with open(tex_file, 'w', encoding='utf-8') as f:
        f.write(content)

if __name__ == "__main__":
    main()
