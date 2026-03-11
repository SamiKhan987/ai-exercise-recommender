import pandas as pd
import numpy as np
from pathlib import Path
import joblib

from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

MODEL_FILE = Path("models") / "model.pkl"
TRAIN_FILE = Path("data") / "training_pairs.csv"
USERS_FILE = Path("data") / "simulated_users.csv"
EX_FILE = Path("data") / "exercises_clean.csv"
OUT_FILE = Path("outputs") / "evaluation_report.txt"

# ----- Helpers -----
def safety_ok(user_row, ex_row) -> bool:
    # Must mirror your safety filter rules
    if user_row["knee_pain"] == 1 and ex_row["knee_risky"] == 1:
        return False
    if user_row["back_pain"] == 1 and ex_row["back_risky"] == 1:
        return False
    if user_row["shoulder_issue"] == 1 and ex_row["shoulder_risky"] == 1:
        return False
    if user_row["high_bmi"] == 1 and ex_row["impact_est"] == "high":
        return False
    return True

def run_model_metrics(df_pairs: pd.DataFrame) -> dict:
    y = df_pairs["label"]
    X = df_pairs.drop(columns=["label", "user_id", "exercise_id"])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pipe = joblib.load(MODEL_FILE)
    preds = pipe.predict(X_test)

    return {
        "accuracy": float(accuracy_score(y_test, preds)),
        "precision": float(precision_score(y_test, preds)),
        "recall": float(recall_score(y_test, preds)),
        "f1": float(f1_score(y_test, preds)),
        "confusion_matrix": confusion_matrix(y_test, preds).tolist(),
        "n_test": int(len(y_test)),
    }

def diversity_score(recs_df: pd.DataFrame) -> int:
    # count unique body parts in recommendation list
    if "body_part" not in recs_df.columns:
        return 0
    return int(recs_df["body_part"].nunique())

def recommend_for_user(pipe, exercises_df, user_row, top_k=10):
    # Build feature rows user x every exercise (like recommender.py)
    rows = []
    for _, ex in exercises_df.iterrows():
        rows.append({
            "age": int(user_row["age"]),
            "bmi": float(user_row["bmi"]),
            "goal": user_row["goal"],
            "experience": user_row["experience"],
            "knee_pain": int(user_row["knee_pain"]),
            "back_pain": int(user_row["back_pain"]),
            "shoulder_issue": int(user_row["shoulder_issue"]),
            "high_bmi": int(user_row["high_bmi"]),
            "equipment_level": user_row["equipment_level"],

            "body_part": ex["body_part"],
            "target": ex["target"],
            "equipment": ex["equipment"],
            "impact_est": ex["impact_est"],
            "difficulty_est": ex["difficulty_est"],
            "knee_risky": ex["knee_risky"],
            "back_risky": ex["back_risky"],
            "shoulder_risky": ex["shoulder_risky"],

            "name": ex["name"],
        })

    pred_df = pd.DataFrame(rows)
    probs = pipe.predict_proba(pred_df.drop(columns=["name"]))[:, 1]
    pred_df["score"] = probs

    # Take top_k by score (diversity is handled in UI recommender; here we keep simple)
    return pred_df.sort_values("score", ascending=False).head(top_k)

def main(n_users_eval: int = 120, seed: int = 42):
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    # Load files
    df_pairs = pd.read_csv(TRAIN_FILE)
    users = pd.read_csv(USERS_FILE)
    exercises = pd.read_csv(EX_FILE)
    pipe = joblib.load(MODEL_FILE)

    # A) Model metrics
    metrics = run_model_metrics(df_pairs)

    # B) System-level metrics on simulated users
    rng = np.random.default_rng(seed)
    sample_users = users.sample(n=min(n_users_eval, len(users)), random_state=seed)

    safety_violations = 0
    total_recommended = 0
    diversity_list = []

    # subgroup tracking
    subgroup_stats = {
        "age_60_plus": {"users": 0, "viol": 0, "div_sum": 0},
        "high_bmi": {"users": 0, "viol": 0, "div_sum": 0},
        "knee_pain": {"users": 0, "viol": 0, "div_sum": 0},
        "back_pain": {"users": 0, "viol": 0, "div_sum": 0},
        "shoulder_issue": {"users": 0, "viol": 0, "div_sum": 0},
    }

    for _, u in sample_users.iterrows():
        recs = recommend_for_user(pipe, exercises, u, top_k=10)

        # safety check across recommended
        for _, r in recs.iterrows():
            total_recommended += 1
            if not safety_ok(u, r):
                safety_violations += 1

        div = diversity_score(recs)
        diversity_list.append(div)

        # subgroup counts
        if u["age"] >= 60:
            subgroup_stats["age_60_plus"]["users"] += 1
            subgroup_stats["age_60_plus"]["div_sum"] += div
            # count subgroup violations
            subgroup_stats["age_60_plus"]["viol"] += sum([not safety_ok(u, r) for _, r in recs.iterrows()])

        if u["high_bmi"] == 1:
            subgroup_stats["high_bmi"]["users"] += 1
            subgroup_stats["high_bmi"]["div_sum"] += div
            subgroup_stats["high_bmi"]["viol"] += sum([not safety_ok(u, r) for _, r in recs.iterrows()])

        if u["knee_pain"] == 1:
            subgroup_stats["knee_pain"]["users"] += 1
            subgroup_stats["knee_pain"]["div_sum"] += div
            subgroup_stats["knee_pain"]["viol"] += sum([not safety_ok(u, r) for _, r in recs.iterrows()])

        if u["back_pain"] == 1:
            subgroup_stats["back_pain"]["users"] += 1
            subgroup_stats["back_pain"]["div_sum"] += div
            subgroup_stats["back_pain"]["viol"] += sum([not safety_ok(u, r) for _, r in recs.iterrows()])

        if u["shoulder_issue"] == 1:
            subgroup_stats["shoulder_issue"]["users"] += 1
            subgroup_stats["shoulder_issue"]["div_sum"] += div
            subgroup_stats["shoulder_issue"]["viol"] += sum([not safety_ok(u, r) for _, r in recs.iterrows()])

    safety_compliance = 1.0 - (safety_violations / max(total_recommended, 1))
    avg_diversity = float(np.mean(diversity_list)) if diversity_list else 0.0

    # Write report
    lines = []
    lines.append("=== AI Exercise Recommendation System: Evaluation Report ===\n")

    lines.append("A) Supervised Model Metrics (Suitability Classification)\n")
    lines.append(f"Test samples: {metrics['n_test']}\n")
    lines.append(f"Accuracy : {metrics['accuracy']:.3f}\n")
    lines.append(f"Precision: {metrics['precision']:.3f}\n")
    lines.append(f"Recall   : {metrics['recall']:.3f}\n")
    lines.append(f"F1-score : {metrics['f1']:.3f}\n")
    lines.append(f"Confusion Matrix [ [TN, FP], [FN, TP] ]: {metrics['confusion_matrix']}\n\n")

    lines.append("B) System-Level Testing on Simulated Users\n")
    lines.append(f"Users evaluated: {len(sample_users)}\n")
    lines.append(f"Total recommended exercises checked: {total_recommended}\n")
    lines.append(f"Safety compliance rate: {safety_compliance:.3f}\n")
    lines.append(f"Average diversity (unique body parts in top-10): {avg_diversity:.2f}\n\n")

    lines.append("C) Inclusivity / Subgroup Checks\n")
    for k, v in subgroup_stats.items():
        if v["users"] == 0:
            lines.append(f"- {k}: no users in sample\n")
            continue
        avg_div = v["div_sum"] / v["users"]
        viol_rate = v["viol"] / (v["users"] * 10)  # 10 recs per user
        lines.append(f"- {k}: users={v['users']}, avg_diversity={avg_div:.2f}, safety_violation_rate={viol_rate:.3f}\n")

    OUT_FILE.write_text("".join(lines), encoding="utf-8")
    print("Saved:", OUT_FILE)
    print("Safety compliance:", round(safety_compliance, 3), "| Avg diversity:", round(avg_diversity, 2))

if __name__ == "__main__":
    main()