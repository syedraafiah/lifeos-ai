from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="LifeOS AI")

# ✅ Allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Memory storage
user_history = []

# ✅ Input model
class DecisionInput(BaseModel):
    task: str
    energy: int
    deadline_hours: int
    importance: int

# ✅ Decision Engine (Brain)
def decision_engine(data):
    score = 0
    reasons = []

    # 🧠 Task type detection
    task_type = "general"
    if "study" in data.task.lower():
        task_type = "study"
    elif "exercise" in data.task.lower():
        task_type = "health"
    elif "sleep" in data.task.lower():
        task_type = "rest"

    # ⚡ Focus score
    focus_score = (data.energy * 10) + (data.importance * 5)

    # 📊 Importance
    score += data.importance * 2
    if data.importance > 7:
        reasons.append("High importance")

    # ⏳ Deadline
    if data.deadline_hours < 6:
        score += 20
        reasons.append("Very urgent deadline")
    elif data.deadline_hours < 24:
        score += 10
        reasons.append("Moderate urgency")

    # ⚡ Energy
    if data.energy > 7:
        score += 10
        reasons.append("High energy")
    elif data.energy < 4:
        score -= 5
        reasons.append("Low energy")

    # 🎯 Decision
    if score > 45:
        decision = "Do it now"
    elif score > 30:
        decision = "Do it soon"
    else:
        decision = "You can delay"

    # 💡 Suggestion
    if decision == "Do it now":
        suggestion = "Start immediately and avoid distractions"
    elif decision == "Do it soon":
        suggestion = "Plan it within the next few hours"
    else:
        suggestion = "You can rest or do something lighter"

    return {
        "decision": decision,
        "confidence": min(int(score * 2), 100),
        "reasons": reasons,
        "suggestion": suggestion,
        "task_type": task_type,
        "focus_score": focus_score
    }

# ✅ Main API
@app.post("/decide")
def decide(data: DecisionInput):
    result = decision_engine(data)

    # Save history
    user_history.append({
        "task": data.task,
        "decision": result["decision"],
        "confidence": result["confidence"]
    })

    return result

# ✅ History API
@app.get("/history")
def get_history():
    return {
        "total": len(user_history),
        "history": user_history
    }

# ✅ Analytics API
@app.get("/analytics")
def analytics():
    total = len(user_history)

    do_now = 0
    for item in user_history:
        if item["decision"] == "Do it now":
            do_now += 1

    efficiency = 0
    if total > 0:
        efficiency = (do_now / total) * 100

    return {
        "total_tasks": total,
        "high_priority_done": do_now,
        "efficiency": efficiency
    }