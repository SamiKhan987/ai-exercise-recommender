import pandas as pd
import joblib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_FILE = BASE_DIR / "models" / "model.pkl"
EX_FILE = BASE_DIR / "data" / "exercises_clean.csv"

model = joblib.load(MODEL_FILE)
exercises = pd.read_csv(EX_FILE)

def safety_filter(user, df):
    filtered = df.copy()
    applied = []

    if user["knee_pain"]:
        before = len(filtered)
        filtered = filtered[filtered["knee_risky"] == 0]
        applied.append(f"Knee safety: removed {before - len(filtered)} knee-risky exercises")

    if user["back_pain"]:
        before = len(filtered)
        filtered = filtered[filtered["back_risky"] == 0]
        applied.append(f"Back safety: removed {before - len(filtered)} back-risky exercises")

    if user["shoulder_issue"]:
        before = len(filtered)
        filtered = filtered[filtered["shoulder_risky"] == 0]
        applied.append(f"Shoulder safety: removed {before - len(filtered)} shoulder-risky exercises")

    if user["high_bmi"]:
        before = len(filtered)
        filtered = filtered[filtered["impact_est"] != "high"]
        applied.append(f"Low-impact preference: removed {before - len(filtered)} high-impact exercises")

    # Equipment filtering
    if user["equipment_level"] == "bodyweight_only":
        before = len(filtered)
        filtered = filtered[
            filtered["equipment"].str.contains("body weight|bodyweight|none", case=False, na=False)
        ]
        applied.append(f"Equipment filter: removed {before - len(filtered)} non-bodyweight exercises")

    elif user["equipment_level"] == "dumbbell":
        before = len(filtered)
        filtered = filtered[
            filtered["equipment"].str.contains("dumbbell|body weight|bodyweight|none", case=False, na=False)
        ]
        applied.append(f"Equipment filter: removed {before - len(filtered)} unsupported equipment exercises")

    return filtered, applied

def build_reasons(user, row):
    reasons = []

    eq = str(row["equipment"]).lower()
    if user["equipment_level"] == "bodyweight_only":
        reasons.append(
            "Matches your equipment: bodyweight"
            if "body" in eq else "Selected from safe set (equipment may vary)"
        )
    elif user["equipment_level"] == "dumbbell":
        reasons.append(
            "Matches your equipment: dumbbell/bodyweight"
            if ("dumbbell" in eq or "body" in eq) else "Selected from safe set (equipment may vary)"
        )
    else:
        reasons.append("Matches your equipment: gym access")

    if user["experience"] == row["difficulty_est"]:
        reasons.append(f"Matches your experience level: {row['difficulty_est']}")
    else:
        reasons.append(f"Appropriate difficulty: {row['difficulty_est']}")

    if user["high_bmi"] and row["impact_est"] == "low":
        reasons.append("Low-impact option (BMI preference)")
    elif row["impact_est"] == "low":
        reasons.append("Low-impact option")
    elif row["impact_est"] == "medium":
        reasons.append("Moderate-impact option")

    bp = str(row["body_part"]).lower()
    if user["goal"] == "fat_loss":
        reasons.append(
            "Supports fat-loss goal (movement demand)"
            if bp in ["cardio", "upper legs", "lower legs"]
            else "Supports fat-loss goal (general activity)"
        )
    elif user["goal"] == "muscle_gain":
        reasons.append(
            "Supports muscle-gain goal (strength-focused)"
            if bp in ["chest", "back", "upper arms", "upper legs", "shoulders"]
            else "Supports muscle-gain goal (assistance movement)"
        )
    else:
        reasons.append("Supports general fitness goal")

    return reasons[:4]

def apply_diversity(results_df: pd.DataFrame, top_k: int, max_per_body_part: int = 3) -> pd.DataFrame:
    selected_rows = []
    counts = {}

    for _, row in results_df.iterrows():
        bp = row["body_part"]
        counts[bp] = counts.get(bp, 0)

        if counts[bp] >= max_per_body_part:
            continue

        selected_rows.append(row)
        counts[bp] += 1

        if len(selected_rows) >= top_k:
            break

    return pd.DataFrame(selected_rows)

def _score_exercises(user_profile, df_filtered):
    rows = []
    for _, ex in df_filtered.iterrows():
        rows.append({
            "exercise_name_key": ex["name"],  # key to avoid duplicates across phases

            "age": user_profile["age"],
            "bmi": user_profile["bmi"],
            "goal": user_profile["goal"],
            "experience": user_profile["experience"],
            "knee_pain": user_profile["knee_pain"],
            "back_pain": user_profile["back_pain"],
            "shoulder_issue": user_profile["shoulder_issue"],
            "high_bmi": user_profile["high_bmi"],
            "equipment_level": user_profile["equipment_level"],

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
    probs = model.predict_proba(pred_df.drop(columns=["name", "exercise_name_key"]))[:, 1]
    pred_df["score"] = probs
    return pred_df.sort_values("score", ascending=False).copy()

def _pick_phase(ranked_df: pd.DataFrame, phase: str, k: int) -> pd.DataFrame:
    df = ranked_df.copy()

    if phase in ["warmup", "cooldown"]:
        df = df[df["impact_est"].isin(["low", "medium"])]
        df = df[df["difficulty_est"].isin(["beginner", "intermediate"])]

    if phase == "warmup":
        prefer = ["cardio", "upper legs", "lower legs", "waist"]
        df["phase_boost"] = df["body_part"].apply(lambda x: 1 if x in prefer else 0)
        df = df.sort_values(["phase_boost", "score"], ascending=[False, False]).drop(columns=["phase_boost"])

    elif phase == "cooldown":
        prefer = ["waist", "lower legs", "upper legs"]
        df["phase_boost"] = df["body_part"].apply(lambda x: 1 if x in prefer else 0)
        df = df.sort_values(["phase_boost", "score"], ascending=[False, False]).drop(columns=["phase_boost"])

    picked = apply_diversity(df, top_k=k, max_per_body_part=2).copy()
    return picked

def _remove_selected(source_df: pd.DataFrame, selected_df: pd.DataFrame) -> pd.DataFrame:
    """Remove already selected exercises so they can't appear in another phase."""
    if selected_df.empty:
        return source_df.copy()

    used_keys = set(selected_df["exercise_name_key"].tolist())
    return source_df[~source_df["exercise_name_key"].isin(used_keys)].copy()

def recommend(user_profile, top_k=10):
    filtered, filters_applied = safety_filter(user_profile, exercises)
    ranked = _score_exercises(user_profile, filtered)

    warm_k = max(2, top_k // 5)
    cool_k = max(2, top_k // 5)
    main_k = max(1, top_k - warm_k - cool_k)

    # Phase 1: Warm-up
    warm = _pick_phase(ranked, "warmup", warm_k)

    # Remove warm-up exercises from the pool
    remaining_after_warm = _remove_selected(ranked, warm)

    # Phase 2: Main
    main = _pick_phase(remaining_after_warm, "main", main_k)

    # Remove main exercises from the pool
    remaining_after_main = _remove_selected(remaining_after_warm, main)

    # Phase 3: Cool-down
    cool = _pick_phase(remaining_after_main, "cooldown", cool_k)

    warm["phase"] = "Warm-up"
    main["phase"] = "Main"
    cool["phase"] = "Cool-down"

    plan = pd.concat([warm, main, cool], ignore_index=True)

    # Final safeguard: drop any accidental duplicate names
    plan = plan.drop_duplicates(subset=["name"], keep="first").copy()

    plan["reasons"] = plan.apply(lambda r: build_reasons(user_profile, r), axis=1)

    cols = ["phase", "name", "body_part", "equipment", "difficulty_est", "impact_est", "score", "reasons"]
    return plan[cols], filters_applied