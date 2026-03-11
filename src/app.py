import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime
import csv

from recommender import recommend

# ---------------- Paths (absolute to project root) ----------------
BASE_DIR = Path(__file__).resolve().parents[1]  # project root
FEEDBACK_FILE = BASE_DIR / "outputs" / "feedback.csv"
FEEDBACK_FILE.parent.mkdir(parents=True, exist_ok=True)

st.set_page_config(page_title="AI Exercise Recommender", layout="wide")
st.title("AI-Based Personalized Exercise Recommendation System (Demo)")

# ---------------- Sidebar: Test profiles ----------------
st.sidebar.header("Quick Test Profiles")

TEST_PROFILES = {
    "Default (Healthy Beginner)": {
        "age": 30, "height_cm": 170.0, "weight_kg": 75.0,
        "goal": "general_fitness", "experience": "beginner", "equipment_level": "bodyweight_only",
        "knee_pain": 0, "back_pain": 0, "shoulder_issue": 0
    },
    "Older + High BMI (Low-impact)": {
        "age": 65, "height_cm": 165.0, "weight_kg": 95.0,
        "goal": "fat_loss", "experience": "beginner", "equipment_level": "bodyweight_only",
        "knee_pain": 0, "back_pain": 0, "shoulder_issue": 0
    },
    "Knee Pain Profile": {
        "age": 45, "height_cm": 172.0, "weight_kg": 82.0,
        "goal": "fat_loss", "experience": "beginner", "equipment_level": "dumbbell",
        "knee_pain": 1, "back_pain": 0, "shoulder_issue": 0
    },
    "Lower Back Pain Profile": {
        "age": 40, "height_cm": 175.0, "weight_kg": 80.0,
        "goal": "general_fitness", "experience": "beginner", "equipment_level": "gym",
        "knee_pain": 0, "back_pain": 1, "shoulder_issue": 0
    },
    "Shoulder Limitation Profile": {
        "age": 28, "height_cm": 168.0, "weight_kg": 70.0,
        "goal": "muscle_gain", "experience": "intermediate", "equipment_level": "gym",
        "knee_pain": 0, "back_pain": 0, "shoulder_issue": 1
    },
}

chosen = st.sidebar.selectbox("Select a test profile", list(TEST_PROFILES.keys()))

if "profile" not in st.session_state:
    st.session_state.profile = TEST_PROFILES[chosen].copy()

if st.sidebar.button("Load selected profile"):
    st.session_state.profile = TEST_PROFILES[chosen].copy()
    st.session_state.recs = None
    st.session_state.filters_applied = None

st.sidebar.divider()

# ---------------- Sidebar: Manual profile inputs ----------------
st.sidebar.header("User Profile")
p = st.session_state.profile

age = st.sidebar.slider("Age", 16, 90, int(p["age"]))

height_cm = st.sidebar.number_input(
    "Height (cm)",
    min_value=120.0,
    max_value=220.0,
    value=float(p["height_cm"])
)

weight_kg = st.sidebar.number_input(
    "Weight (kg)",
    min_value=30.0,
    max_value=200.0,
    value=float(p["weight_kg"])
)

goal_labels = {
    "Fat Loss": "fat_loss",
    "Muscle Gain": "muscle_gain",
    "General Fitness": "general_fitness"
}

goal_display = st.sidebar.selectbox(
    "Goal",
    list(goal_labels.keys()),
    index=list(goal_labels.values()).index(p["goal"])
)

goal = goal_labels[goal_display]

exp_labels = {
    "Beginner": "beginner",
    "Intermediate": "intermediate"
}

exp_display = st.sidebar.selectbox(
    "Experience",
    list(exp_labels.keys()),
    index=list(exp_labels.values()).index(p["experience"])
)

experience = exp_labels[exp_display]

equip_labels = {
    "Bodyweight Only": "bodyweight_only",
    "Dumbbells": "dumbbell",
    "Full Gym": "gym"
}

equip_display = st.sidebar.selectbox(
    "Equipment available",
    list(equip_labels.keys()),
    index=list(equip_labels.values()).index(p["equipment_level"])
)

equipment_level = equip_labels[equip_display]

st.sidebar.subheader("Limitations / Conditions")
knee_pain = st.sidebar.checkbox("Knee pain / limitation", value=bool(p["knee_pain"]))
back_pain = st.sidebar.checkbox("Lower back pain", value=bool(p["back_pain"]))
shoulder_issue = st.sidebar.checkbox("Shoulder limitation", value=bool(p["shoulder_issue"]))

def calc_bmi(w, h_cm):
    h_m = h_cm / 100.0
    return w / (h_m * h_m)

bmi = calc_bmi(weight_kg, height_cm)
high_bmi = 1 if bmi >= 30 else 0

st.sidebar.markdown(f"**BMI:** {bmi:.2f}")
if high_bmi:
    st.sidebar.warning("High BMI detected → low-impact preference applied.")

top_k = st.sidebar.slider("How many recommendations?", 3, 15, 10)

user_profile = {
    "age": int(age),
    "bmi": float(round(bmi, 2)),
    "goal": goal,
    "experience": experience,
    "knee_pain": 1 if knee_pain else 0,
    "back_pain": 1 if back_pain else 0,
    "shoulder_issue": 1 if shoulder_issue else 0,
    "high_bmi": int(high_bmi),
    "equipment_level": equipment_level
}

st.session_state.current_user_profile = user_profile

# ---------------- Session state defaults ----------------
if "recs" not in st.session_state:
    st.session_state.recs = None
if "filters_applied" not in st.session_state:
    st.session_state.filters_applied = None
if "last_feedback_msg" not in st.session_state:
    st.session_state.last_feedback_msg = ""
if "last_feedback_err" not in st.session_state:
    st.session_state.last_feedback_err = ""

# Show persistent messages
if st.session_state.last_feedback_msg:
    st.success(st.session_state.last_feedback_msg)
if st.session_state.last_feedback_err:
    st.error(st.session_state.last_feedback_err)

# ---------------- Feedback writer (reliable CSV append) ----------------
def append_feedback(row: dict):
    row["timestamp"] = datetime.now().isoformat(timespec="seconds")
    FEEDBACK_FILE.parent.mkdir(parents=True, exist_ok=True)

    file_exists = FEEDBACK_FILE.exists()

    try:
        with open(FEEDBACK_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(row.keys()))
            if not file_exists:
                writer.writeheader()
            writer.writerow(row)

        st.session_state.last_feedback_err = ""
        st.session_state.last_feedback_msg = f"Your feedback was saved ✅ ({row['feedback']}) for '{row['exercise_name']}'"

    except Exception as e:
        st.session_state.last_feedback_msg = ""
        st.session_state.last_feedback_err = f"Failed to save feedback: {type(e).__name__}: {e}"

def save_feedback(exercise_name: str, score: float, feedback: str):
    append_feedback({
        **st.session_state.current_user_profile,
        "exercise_name": exercise_name,
        "score": float(score),
        "feedback": feedback
    })

# ---------------- Main Actions ----------------
if st.button("Get Recommendations"):
    recs, filters_applied = recommend(user_profile, top_k=top_k)
    st.session_state.recs = recs
    st.session_state.filters_applied = filters_applied

# Always display stored recommendations after reruns
recs = st.session_state.recs
filters_applied = st.session_state.filters_applied

if recs is not None:
    # Always display stored recommendations after reruns
    recs = st.session_state.recs
    filters_applied = st.session_state.filters_applied

    if recs is not None:
        if filters_applied:
            st.success("Safety filters applied:")
            for f in filters_applied:
                st.write(f"• {f}")
        else:
            st.info("No safety filters applied for this profile.")

        st.subheader("Workout Plan")

        # Ensure we have a phase column (from updated recommender.py)
        if "phase" not in recs.columns:
            recs["phase"] = "Main"

        phase_order = ["Warm-up", "Main", "Cool-down"]

        for phase in phase_order:
            phase_df = recs[recs["phase"] == phase].reset_index(drop=True)
            if len(phase_df) == 0:
                continue

            st.markdown(f"## {phase}")

            for idx, r in phase_df.iterrows():
                with st.container(border=True):
                    st.markdown(f"### {r['name']}")
                    st.write(f"**Body part:** {r.get('body_part', 'N/A')}")
                    st.write(f"**Equipment:** {r['equipment']}")
                    st.write(f"**Difficulty:** {r['difficulty_est']}  |  **Impact:** {r['impact_est']}")
                    st.write(f"**Suitability score:** {r['score']:.3f}")

                    if filters_applied:
                        st.write("**Why this was recommended (after safety filtering):**")
                    else:
                        st.write("**Why this fits your profile:**")

                    for reason in r["reasons"]:
                        st.write(f"• {reason}")

                    st.write("**How did this recommendation feel? (Demo feedback)**")
                    c1, c2, c3 = st.columns(3)

                    key_base = f"fb_{phase}_{idx}_{r['name']}".replace(" ", "_")

                    with c1:
                        st.button(
                            "Too easy",
                            key=key_base + "_easy",
                            on_click=save_feedback,
                            kwargs={"exercise_name": r["name"], "score": float(r["score"]), "feedback": "too_easy"},
                        )
                    with c2:
                        st.button(
                            "OK",
                            key=key_base + "_ok",
                            on_click=save_feedback,
                            kwargs={"exercise_name": r["name"], "score": float(r["score"]), "feedback": "ok"},
                        )
                    with c3:
                        st.button(
                            "Too hard",
                            key=key_base + "_hard",
                            on_click=save_feedback,
                            kwargs={"exercise_name": r["name"], "score": float(r["score"]), "feedback": "too_hard"},
                        )

        st.info("Note: This is a prototype for general fitness guidance only, not medical advice.")