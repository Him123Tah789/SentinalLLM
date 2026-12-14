import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import precision_recall_fscore_support, accuracy_score
import json

def train_and_evaluate_rf():
    train_df = pd.read_csv("data/train.csv")
    test_df = pd.read_csv("data/test.csv")
    
    features = ["dest_port", "flow_duration", "packet_count", "repeated_connections"]
    
    X_train = train_df[features]
    y_train_bin = train_df["binary_label"]
    y_train_multi = train_df["attack_category"]
    
    X_test = test_df[features]
    y_test_bin = test_df["binary_label"]
    y_test_multi = test_df["attack_category"]
    
    # Task 1: Binary Detection
    rf_bin = RandomForestClassifier(n_estimators=100, random_state=42)
    rf_bin.fit(X_train, y_train_bin)
    y_pred_bin = rf_bin.predict(X_test)
    
    precision, recall, f1, _ = precision_recall_fscore_support(y_test_bin, y_pred_bin, average='binary')
    
    # Task 2: Multiclass Category
    rf_multi = RandomForestClassifier(n_estimators=100, random_state=42)
    rf_multi.fit(X_train, y_train_multi)
    y_pred_multi = rf_multi.predict(X_test)
    
    acc_multi = accuracy_score(y_test_multi, y_pred_multi)
    _, _, macro_f1, _ = precision_recall_fscore_support(y_test_multi, y_pred_multi, average='macro')
    
    metrics = {
        "RandomForest": {
            "Task_1_Binary": {
                "Precision": float(precision),
                "Recall": float(recall),
                "F1": float(f1)
            },
            "Task_2_Multiclass": {
                "Accuracy": float(acc_multi),
                "Macro_F1": float(macro_f1)
            },
            "Task_3_MITRE": {
                "Accuracy": None,
                "Macro_F1": None
            }
        }
    }
    
    print(json.dumps(metrics, indent=2))
    
    with open("results/rf_metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)

if __name__ == "__main__":
    train_and_evaluate_rf()
