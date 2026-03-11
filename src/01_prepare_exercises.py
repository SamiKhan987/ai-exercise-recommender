import pandas as pd
from pathlib import Path

DATA_DIR = Path("data")
IN_FILE = DATA_DIR / "exercises.csv"
OUT_FILE = DATA_DIR / "exercises_clean.csv"

def merge_columns(row, prefix: str):
    vals = []
    for col in row.index:
        if col.startswith(prefix):
            v = row[col]
            if pd.notna(v) and str(v).strip() != "":
                vals.append(str(v).strip())
    return vals

def text_blob(row):
    parts = []
    for k in ["name", "body_part", "target", "equipment", "instructions"]:
        if k in row and pd.notna(row[k]):
            parts.append(str(row[k]).lower())
    return " ".join(parts)

def estimate_impact(txt: str) -> str:
    # Very simple, explainable heuristic
    high_keywords = ["jump", "rope", "burpee", "sprint", "plyo", "box jump", "jumping"]
    medium_keywords = ["run", "running", "mountain climber", "lunge", "step-up", "stairs"]
    if any(k in txt for k in high_keywords):
        return "high"
    if any(k in txt for k in medium_keywords):
        return "medium"
    return "low"

def estimate_difficulty(txt: str, equipment: str) -> str:
    adv_keywords = ["handstand", "pistol", "muscle up", "snatch", "clean", "jerk", "planche"]
    int_keywords = ["pull-up", "chin-up", "dip", "barbell", "kettlebell", "cable", "machine"]
    eq = (equipment or "").lower()
    if any(k in txt for k in adv_keywords):
        return "advanced"
    if any(k in txt for k in int_keywords) or any(x in eq for x in ["barbell", "kettlebell", "cable", "machine"]):
        return "intermediate"
    return "beginner"

def risk_tags(txt: str):
    # Risk tags are used for safety filtering later
    knee_risky = int(any(k in txt for k in ["jump", "rope", "box jump", "burpee", "deep squat", "sprint"]))
    back_risky = int(any(k in txt for k in ["deadlift", "good morning", "back extension", "hyperextension", "jefferson curl"]))
    shoulder_risky = int(any(k in txt for k in ["overhead", "handstand", "snatch", "jerk", "shoulder press", "military press"]))
    return knee_risky, back_risky, shoulder_risky

def main():
    df = pd.read_csv(IN_FILE)

    rename_map = {"bodyPart": "body_part", "gifUrl": "gif_url", "id": "exercise_id"}
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})

    sec_prefix = "secondaryMuscles/"
    instr_prefix = "instructions/"

    df["secondary_muscles"] = df.apply(lambda r: merge_columns(r, sec_prefix), axis=1) if any(c.startswith(sec_prefix) for c in df.columns) else [[]] * len(df)
    df["instructions_list"] = df.apply(lambda r: merge_columns(r, instr_prefix), axis=1) if any(c.startswith(instr_prefix) for c in df.columns) else [[]] * len(df)
    df["instructions"] = df["instructions_list"].apply(lambda xs: " ".join(xs))

    # Keep base columns
    keep = []
    for col in ["exercise_id", "name", "body_part", "target", "equipment", "gif_url", "secondary_muscles", "instructions"]:
        if col in df.columns:
            keep.append(col)
    cleaned = df[keep].copy()

    cleaned = cleaned.dropna(subset=["name"]).drop_duplicates(subset=["name", "equipment", "target"], keep="first")

    # Derived fields
    cleaned["txt"] = cleaned.apply(text_blob, axis=1)
    cleaned["impact_est"] = cleaned["txt"].apply(estimate_impact)
    cleaned["difficulty_est"] = cleaned.apply(lambda r: estimate_difficulty(r["txt"], r.get("equipment", "")), axis=1)

    risks = cleaned["txt"].apply(risk_tags)
    cleaned["knee_risky"] = [x[0] for x in risks]
    cleaned["back_risky"] = [x[1] for x in risks]
    cleaned["shoulder_risky"] = [x[2] for x in risks]

    # Drop helper text
    cleaned = cleaned.drop(columns=["txt"])

    cleaned.to_csv(OUT_FILE, index=False)

    print("Saved:", OUT_FILE)
    print("Rows:", len(cleaned), "Cols:", len(cleaned.columns))
    print("New columns added:", ["impact_est", "difficulty_est", "knee_risky", "back_risky", "shoulder_risky"])
    print(cleaned[["name","equipment","impact_est","difficulty_est","knee_risky","back_risky","shoulder_risky"]].head(5).to_string(index=False))

if __name__ == "__main__":
    main()