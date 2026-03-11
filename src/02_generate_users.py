import numpy as np
import pandas as pd
from pathlib import Path

OUT_FILE = Path("data") / "simulated_users.csv"

def bmi(weight_kg: float, height_cm: float) -> float:
    h_m = height_cm / 100.0
    return round(weight_kg / (h_m * h_m), 2)

def main(n_users: int = 500, seed: int = 42):
    rng = np.random.default_rng(seed)

    # Age distribution: include older users to support inclusivity
    ages = rng.choice([18, 25, 35, 45, 55, 65, 75], size=n_users, p=[0.15, 0.18, 0.18, 0.18, 0.14, 0.10, 0.07])
    genders = rng.choice(["male", "female"], size=n_users)

    heights = rng.normal(loc=170, scale=10, size=n_users).clip(145, 200).round(1)
    weights = rng.normal(loc=75, scale=18, size=n_users).clip(40, 140).round(1)

    goals = rng.choice(["fat_loss", "muscle_gain", "general_fitness"], size=n_users, p=[0.40, 0.30, 0.30])
    experience = rng.choice(["beginner", "intermediate"], size=n_users, p=[0.65, 0.35])

    # Limitations/conditions (simple, realistic rates)
    knee_pain = rng.binomial(1, 0.18, size=n_users)
    back_pain = rng.binomial(1, 0.16, size=n_users)
    shoulder_issue = rng.binomial(1, 0.14, size=n_users)

    # Equipment availability (keeps your demo realistic)
    equipment_level = rng.choice(["bodyweight_only", "dumbbell", "gym"], size=n_users, p=[0.45, 0.30, 0.25])

    df = pd.DataFrame({
        "user_id": [f"U{i:04d}" for i in range(1, n_users + 1)],
        "age": ages,
        "gender": genders,
        "height_cm": heights,
        "weight_kg": weights,
        "goal": goals,
        "experience": experience,
        "knee_pain": knee_pain,
        "back_pain": back_pain,
        "shoulder_issue": shoulder_issue,
        "equipment_level": equipment_level,
    })

    df["bmi"] = df.apply(lambda r: bmi(r["weight_kg"], r["height_cm"]), axis=1)

    # High BMI preference flag (used later for low-impact recommendation)
    df["high_bmi"] = (df["bmi"] >= 30).astype(int)

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_FILE, index=False)

    print("Saved:", OUT_FILE)
    print("Users:", len(df))
    print(df.head(5).to_string(index=False))

if __name__ == "__main__":
    main()