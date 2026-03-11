import pandas as pd
import numpy as np
from pathlib import Path

EX_FILE = Path("data") / "exercises_clean.csv"
US_FILE = Path("data") / "simulated_users.csv"
OUT_FILE = Path("data") / "training_pairs.csv"

def equipment_ok(user_level: str, exercise_equipment: str) -> bool:
    eq = (exercise_equipment or "").lower()

    if user_level == "gym":
        return True  # gym users can do everything in our simple model

    if user_level == "dumbbell":
        # allow bodyweight + dumbbell style equipment, block machines/cables/barbells
        banned = ["machine", "cable", "barbell", "smith", "sled", "rope"]
        if any(b in eq for b in banned):
            return False
        return True

    # bodyweight_only
    allowed = ["body weight", "bodyweight", "none"]
    return any(a in eq for a in allowed)

def difficulty_ok(user_exp: str, ex_diff: str) -> bool:
    return user_exp == ex_diff

def is_suitable(user, ex) -> int:
    # Safety rules
    if user["knee_pain"] == 1 and ex["knee_risky"] == 1:
        return 0
    if user["back_pain"] == 1 and ex["back_risky"] == 1:
        return 0
    if user["shoulder_issue"] == 1 and ex["shoulder_risky"] == 1:
        return 0

    # High BMI => avoid high impact
    if user["high_bmi"] == 1 and ex["impact_est"] == "high":
        return 0

    # Equipment compatibility
    if not equipment_ok(user["equipment_level"], ex["equipment"]):
        return 0

    # Experience vs difficulty
    if not difficulty_ok(user["experience"], ex["difficulty_est"]):
        return 0

    return 1

def main(n_exercises_per_user: int = 80, seed: int = 42):
    rng = np.random.default_rng(seed)

    exercises = pd.read_csv(EX_FILE)
    users = pd.read_csv(US_FILE)

    # Sample exercise indices per user to keep dataset size manageable
    ex_idx = np.arange(len(exercises))

    rows = []
    for _, u in users.iterrows():
        sampled = rng.choice(ex_idx, size=n_exercises_per_user, replace=False)
        for i in sampled:
            ex = exercises.iloc[i]
            label = is_suitable(u, ex)
            rows.append({
                "user_id": u["user_id"],
                "age": u["age"],
                "bmi": u["bmi"],
                "goal": u["goal"],
                "experience": u["experience"],
                "knee_pain": u["knee_pain"],
                "back_pain": u["back_pain"],
                "shoulder_issue": u["shoulder_issue"],
                "high_bmi": u["high_bmi"],
                "equipment_level": u["equipment_level"],

                "exercise_id": ex["exercise_id"],
                "body_part": ex["body_part"],
                "target": ex["target"],
                "equipment": ex["equipment"],
                "impact_est": ex["impact_est"],
                "difficulty_est": ex["difficulty_est"],
                "knee_risky": ex["knee_risky"],
                "back_risky": ex["back_risky"],
                "shoulder_risky": ex["shoulder_risky"],

                "label": label
            })

    df = pd.DataFrame(rows)
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_FILE, index=False)

    print("Saved:", OUT_FILE)
    print("Rows:", len(df), "Cols:", len(df.columns))
    print("Label distribution:\n", df["label"].value_counts(normalize=True).round(3))
    print(df.head(5).to_string(index=False))

if __name__ == "__main__":
    main()