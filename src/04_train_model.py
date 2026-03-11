import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
import joblib

DATA_FILE = Path("data") / "training_pairs.csv"
MODEL_FILE = Path("models") / "model.pkl"
PREP_FILE = Path("models") / "preprocessor.pkl"

def main():
    df = pd.read_csv(DATA_FILE)

    y = df["label"]

    X = df.drop(columns=["label", "user_id", "exercise_id"])

    categorical = ["goal", "experience", "equipment_level", "body_part", "target", "equipment", "impact_est", "difficulty_est"]
    numeric = ["age", "bmi", "knee_pain", "back_pain", "shoulder_issue", "high_bmi", "knee_risky", "back_risky", "shoulder_risky"]

    preprocessor = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
        ("num", "passthrough", numeric)
    ])

    model = RandomForestClassifier(
        n_estimators=120,
        max_depth=12,
        random_state=42,
        n_jobs=-1
    )

    pipe = Pipeline([
        ("prep", preprocessor),
        ("model", model)
    ])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pipe.fit(X_train, y_train)

    preds = pipe.predict(X_test)

    acc = accuracy_score(y_test, preds)
    prec = precision_score(y_test, preds)
    rec = recall_score(y_test, preds)
    f1 = f1_score(y_test, preds)

    print("\n=== MODEL PERFORMANCE ===")
    print(f"Accuracy : {acc:.3f}")
    print(f"Precision: {prec:.3f}")
    print(f"Recall   : {rec:.3f}")
    print(f"F1-score : {f1:.3f}")
    print("\nDetailed report:\n")
    print(classification_report(y_test, preds))

    MODEL_FILE.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipe, MODEL_FILE)

    print("\nSaved model to:", MODEL_FILE)

if __name__ == "__main__":
    main()