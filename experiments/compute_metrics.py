import json
import numpy as np
import pandas as pd
from sklearn.metrics import precision_score, recall_score, f1_score, accuracy_score, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.utils import resample
import os

# Set random seed
np.random.seed(42)

def load_predictions(path):
    with open(path, 'r') as f:
        return json.load(f)

def bootstrap_metric(y_true, y_pred, metric_func, kwargs={}, n_iterations=1000, alpha=0.95):
    stats = list()
    for i in range(n_iterations):
        y_true_resampled, y_pred_resampled = resample(y_true, y_pred)
        score = metric_func(y_true_resampled, y_pred_resampled, **kwargs)
        stats.append(score)
    p = ((1.0-alpha)/2.0) * 100
    lower = np.percentile(stats, p)
    p = (alpha+((1.0-alpha)/2.0)) * 100
    upper = np.percentile(stats, p)
    return lower, upper

def main():
    results_dir = os.path.join(os.path.dirname(__file__), '../results')
    paper_dir = os.path.join(os.path.dirname(__file__), '../paper')
    preds_file = os.path.join(results_dir, 'sentinellm_predictions.json')
    
    preds = load_predictions(preds_file)
    print(f"Total records in predictions: {len(preds)}")
    
    # Task 1: Binary Detection
    true_binary = [p['true_binary'] for p in preds]
    pred_binary = [p['pred_binary'] for p in preds]
    
    bin_precision = precision_score(true_binary, pred_binary)
    bin_recall = recall_score(true_binary, pred_binary)
    bin_f1 = f1_score(true_binary, pred_binary)
    bin_f1_ci = bootstrap_metric(true_binary, pred_binary, f1_score)
    
    print("\n--- Task 1: Binary Detection ---")
    print(f"Precision: {bin_precision:.3f}")
    print(f"Recall: {bin_recall:.3f}")
    print(f"F1: {bin_f1:.3f} [95% CI: {bin_f1_ci[0]:.3f}-{bin_f1_ci[1]:.3f}]")

    # Task 2: Multiclass Classification
    # Convert true names back to what we expect in the confusion matrix mapping
    # Actually let's just see what names are in the true labels first.
    true_cat_raw = [p['true_category'] for p in preds]
    labels = ["Normal", "FTP-Patator", "SSH-Patator", "PortScan", "DoS Hulk"]
    
    # Check if names are just FTP, SSH, etc.
    true_cat = []
    for c in true_cat_raw:
        if c == "FTP":
            true_cat.append("FTP-Patator")
        elif c == "SSH":
            true_cat.append("SSH-Patator")
        elif c == "DoS":
            true_cat.append("DoS Hulk")
        else:
            true_cat.append(c)
            
    pred_cat_raw = [p['pred_category'] for p in preds]
    pred_cat = []
    for c in pred_cat_raw:
        if c == "FTP":
            pred_cat.append("FTP-Patator")
        elif c == "SSH":
            pred_cat.append("SSH-Patator")
        elif c == "DoS":
            pred_cat.append("DoS Hulk")
        else:
            pred_cat.append(c)
    
    cat_acc = accuracy_score(true_cat, pred_cat)
    cat_prec = precision_score(true_cat, pred_cat, average='macro', labels=labels, zero_division=0)
    cat_rec = recall_score(true_cat, pred_cat, average='macro', labels=labels, zero_division=0)
    cat_f1 = f1_score(true_cat, pred_cat, average='macro', labels=labels, zero_division=0)
    cat_f1_ci = bootstrap_metric(true_cat, pred_cat, f1_score, {'average': 'macro', 'labels': labels, 'zero_division': 0})
    
    print("\n--- Task 2: Multiclass Classification ---")
    print(f"Accuracy: {cat_acc:.3f}")
    print(f"Macro Precision: {cat_prec:.3f}")
    print(f"Macro Recall: {cat_rec:.3f}")
    print(f"Macro F1: {cat_f1:.3f} [95% CI: {cat_f1_ci[0]:.3f}-{cat_f1_ci[1]:.3f}]")
    
    # Generate 5x5 Confusion Matrix
    # Using shortened labels for plot
    short_labels = ["Normal", "FTP", "SSH", "PortScan", "DoS"]
    cm = confusion_matrix(true_cat, pred_cat, labels=labels)
    plt.figure(figsize=(7, 5))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=short_labels, yticklabels=short_labels)
    plt.xlabel('Predicted')
    plt.ylabel('True')
    plt.title('SentinelLLM Attack Category Classification')
    plt.tight_layout()
    plt.savefig(os.path.join(paper_dir, 'confusion_matrix.png'), dpi=300)
    print("\nSaved confusion_matrix.png")
    
    # Task 3: MITRE ATT&CK Mapping
    # Only for malicious events where true_mitre != "N/A"
    true_mitre = []
    pred_mitre = []
    for p in preds:
        if p['true_mitre'] != "N/A":
            true_mitre.append(p['true_mitre'])
            pred_mitre.append(p['pred_mitre'])
            
    mitre_acc = accuracy_score(true_mitre, pred_mitre)
    mitre_f1 = f1_score(true_mitre, pred_mitre, average='macro', zero_division=0)
    
    print("\n--- Task 3: ATT&CK Mapping ---")
    print(f"Accuracy: {mitre_acc:.3f}")
    print(f"Macro F1: {mitre_f1:.3f}")
    
    # Output values to a JSON to use them easily later
    metrics_out = {
        "bin_f1": round(bin_f1, 3),
        "bin_f1_ci": [round(bin_f1_ci[0], 3), round(bin_f1_ci[1], 3)],
        "cat_f1": round(cat_f1, 3),
        "cat_f1_ci": [round(cat_f1_ci[0], 3), round(cat_f1_ci[1], 3)],
        "mitre_acc": round(mitre_acc, 3),
        "mitre_f1": round(mitre_f1, 3)
    }
    with open(os.path.join(results_dir, 'calculated_metrics.json'), 'w') as f:
        json.dump(metrics_out, f, indent=4)
    print("\nSaved calculated_metrics.json")

if __name__ == "__main__":
    main()
