from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
from datetime import datetime
import sys
import csv

# --- Project root ---
ROOT_DIR = Path(__file__).resolve().parents[1]

# If recommender.py is inside src/, comment the line above and use this instead:
sys.path.insert(0, str(ROOT_DIR / "src"))

from recommender import recommend

# --- Feedback file ---
FEEDBACK_FILE = ROOT_DIR / "outputs" / "feedback.csv"
FEEDBACK_FILE.parent.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="AI Exercise Recommender API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # fine for development; later you can restrict to http://localhost:3000
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class RecommendRequest(BaseModel):
    profile: dict
    top_k: int = 10

class FeedbackRequest(BaseModel):
    profile: dict
    exercise_name: str
    score: float
    feedback: str  # "too_easy" | "ok" | "too_hard"

@app.get("/")
def root():
    return {"status": "API running"}

@app.post("/recommendations")
def get_recommendations(req: RecommendRequest):
    plan, filters = recommend(req.profile, req.top_k)
    return {"filters_applied": filters, "plan": plan.to_dict(orient="records")}

@app.post("/feedback")
def save_feedback(req: FeedbackRequest):
    row = {
        **req.profile,
        "exercise_name": req.exercise_name,
        "score": req.score,
        "feedback": req.feedback,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }

    file_exists = FEEDBACK_FILE.exists()
    with open(FEEDBACK_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(row.keys()))
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)

    return {"saved": True}