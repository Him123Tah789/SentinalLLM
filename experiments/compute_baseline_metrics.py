import json
import numpy as np
import pandas as pd
from sklearn.metrics import f1_score
from sklearn.utils import resample
import os

np.random.seed(42)

def load_json_predictions(path):
    with open(path, 'r') as f:
        return json.load(f)

def load_csv_predictions(path):
    return pd.read_csv(path).to_dict('records')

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

def format_category(c):
    if c == "FTP": return "FTP-Patator"
    if c == "SSH": return "SSH-Patator"
    if c == "DoS": return "DoS Hulk"
    return c

def process_model(name, preds):
    true_binary = [p['true_binary'] for p in preds]
    pred_binary = [p['pred_binary'] for p in preds]
    
    bin_f1 = f1_score(true_binary, pred_binary)
    bin_f1_ci = bootstrap_metric(true_binary, pred_binary, f1_score)
    
    true_cat = [format_category(p['true_category']) for p in preds]
    pred_cat = [format_category(p.get('pred_category', p.get('prediction', 'Normal'))) for p in preds]
    labels = ["Normal", "FTP-Patator", "SSH-Patator", "PortScan", "DoS Hulk"]
    
    cat_f1 = f1_score(true_cat, pred_cat, average='macro', labels=labels, zero_division=0)
    cat_f1_ci = bootstrap_metric(true_cat, pred_cat, f1_score, {'average': 'macro', 'labels': labels, 'zero_division': 0})
    
    print(f"--- {name} ---")
    print(f"Task 1 F1: {bin_f1:.3f} [CI: {bin_f1_ci[0]:.2f}-{bin_f1_ci[1]:.2f}]")
    print(f"Task 2 Macro F1: {cat_f1:.3f} [CI: {cat_f1_ci[0]:.2f}-{cat_f1_ci[1]:.2f}]\n")

def main():
    results_dir = os.path.join(os.path.dirname(__file__), '../results')
    rf_file = os.path.join(results_dir, 'rf_predictions.csv')
    single_llm_file = os.path.join(results_dir, 'single_llm_predictions.json')
    
    if os.path.exists(rf_file):
        rf_preds = load_csv_predictions(rf_file)
        process_model("Random Forest", rf_preds)
        
    if os.path.exists(single_llm_file):
        single_preds = load_json_predictions(single_llm_file)
        process_model("Single LLM", single_preds)

if __name__ == "__main__":
    main()
