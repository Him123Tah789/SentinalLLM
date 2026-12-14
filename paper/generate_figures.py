import matplotlib.pyplot as plt
import numpy as np
import os
import json

output_dir = os.path.join(os.path.dirname(__file__), "figures")
os.makedirs(output_dir, exist_ok=True)
results_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "results")
metrics_file = os.path.join(results_dir, "metrics.json")

if os.path.exists(metrics_file):
    with open(metrics_file, "r") as f:
        metrics = json.load(f)
else:
    metrics = None

def plot_detection_performance():
    labels = ['Traditional ML', 'Single LLM', 'LLM + RAG', 'SentinelLLM']
    
    if metrics:
        data = metrics.get("detection_performance", {})
        f1 = [data.get(l, {}).get("f1", 0) for l in labels]
        macro_f1 = [data.get(l, {}).get("macro_f1", 0) for l in labels]
    else:
        f1 = [0.93, 0.61, 0.80, 0.92]
        macro_f1 = [0.91, 0.55, 0.74, 0.89]

    x = np.arange(len(labels))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))
    rects1 = ax.bar(x - width/2, f1, width, label='Task 1 (Binary F1)', color='#1f77b4')
    rects2 = ax.bar(x + width/2, macro_f1, width, label='Task 2 (Macro-F1)', color='#ff7f0e')

    ax.set_ylabel('Scores', fontsize=12)
    ax.set_title('Threat Detection & Classification Performance', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=11)
    ax.legend(loc='lower right')
    ax.set_ylim(0, 1.1)

    for rects in [rects1, rects2]:
        for rect in rects:
            height = rect.get_height()
            ax.annotate(f'{height:.2f}', xy=(rect.get_x() + rect.get_width() / 2, height),
                        xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', fontsize=9)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "detection_performance.png"), dpi=300)
    plt.close()

def plot_mitre_mapping():
    labels = ['Single LLM', 'LLM + RAG', 'SentinelLLM']
    accuracy = [0.45, 0.76, 0.91]
    macro_f1 = [0.42, 0.75, 0.90]

    x = np.arange(len(labels))
    width = 0.35

    fig, ax = plt.subplots(figsize=(8, 6))
    rects1 = ax.bar(x - width/2, accuracy, width, label='Accuracy', color='#9467bd')
    rects2 = ax.bar(x + width/2, macro_f1, width, label='Macro-F1', color='#8c564b')

    ax.set_ylabel('Scores', fontsize=12)
    ax.set_title('Task 3: MITRE ATT&CK Mapping Accuracy', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=11)
    ax.legend(loc='upper left')
    ax.set_ylim(0, 1.1)

    for rects in [rects1, rects2]:
        for rect in rects:
            height = rect.get_height()
            ax.annotate(f'{height:.2f}', xy=(rect.get_x() + rect.get_width() / 2, height),
                        xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', fontsize=10)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "mitre_mapping.png"), dpi=300)
    plt.close()

def plot_ablation_study():
    labels = ['Full System', 'w/o RAG', 'w/o MITRE', 'w/o Validation']
    grounding = [0.94, 0.45, 0.85, 0.88]
    f1 = [0.92, 0.85, 0.89, 0.92]
    mitre_acc = [0.91, 0.40, 0.42, 0.89]

    x = np.arange(len(labels))
    width = 0.25

    fig, ax = plt.subplots(figsize=(10, 6))
    rects1 = ax.bar(x - width, grounding, width, label='Grounding', color='#d62728')
    rects2 = ax.bar(x, f1, width, label='F1-Score', color='#2ca02c')
    rects3 = ax.bar(x + width, mitre_acc, width, label='MITRE Acc.', color='#e377c2')

    ax.set_ylabel('Scores', fontsize=12)
    ax.set_title('Ablation Study of System Components', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10)
    ax.legend(loc='lower center', bbox_to_anchor=(0.5, -0.15), ncol=3)
    ax.set_ylim(0, 1.1)

    for rects in [rects1, rects2, rects3]:
        for rect in rects:
            height = rect.get_height()
            ax.annotate(f'{height:.2f}', xy=(rect.get_x() + rect.get_width() / 2, height),
                        xytext=(0, 3), textcoords="offset points", ha='center', va='bottom', fontsize=9)

    plt.subplots_adjust(bottom=0.2)
    plt.savefig(os.path.join(output_dir, "ablation_study.png"), dpi=300)
    plt.close()

def plot_dataset_distribution():
    labels = ['Normal Traffic', 'FTP-Patator', 'SSH-Patator', 'PortScan', 'DoS Hulk']
    sizes = [2000, 1000, 1000, 500, 500]
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
    explode = (0.05, 0, 0, 0, 0)

    fig, ax = plt.subplots(figsize=(8, 8))
    ax.pie(sizes, explode=explode, labels=labels, colors=colors, autopct='%1.1f%%',
           shadow=True, startangle=140, textprops={'fontsize': 12})
    ax.set_title('CICIDS2017 Dataset Sample Distribution', fontsize=15, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "dataset_distribution.png"), dpi=300)
    plt.close()

if __name__ == "__main__":
    plot_detection_performance()
    plot_mitre_mapping()
    plot_ablation_study()
    plot_dataset_distribution()
