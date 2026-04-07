from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn
import os

from environment import EmailTriageEnv, EmailTriageAction, EmailCategory, PriorityLevel, SentimentType, ResponseSuggestion, TeamAssignment

app = FastAPI(title="Email Triage System - Web Demo")
templates = Jinja2Templates(directory="templates")

# Global environment state
env = None
current_obs = None

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/reset")
async def reset_env(task: str = Form("basic_triage"), max_emails: str = Form("8")):
    global env, current_obs
    # Convert "unlimited" to None, otherwise to int
    max_emails_param = None if max_emails == "unlimited" else int(max_emails)
    env = EmailTriageEnv(task_type=task, max_emails=max_emails_param)
    current_obs = env.reset()
    return {
        "email": current_obs.current_email.model_dump(),
        "task": task,
        "step": current_obs.step,
        "inbox_count": current_obs.inbox_count,
        "processed_count": current_obs.processed_count
    }

@app.post("/step")
async def step_env(
    category: str = Form(None),
    priority: str = Form(None),
    sentiment: str = Form(None),
    response: str = Form(None),
    team: str = Form(None)
):
    global env, current_obs
    if not env or not current_obs:
        return {"error": "Environment not initialized. Call /reset first."}

    action = EmailTriageAction(
        category=EmailCategory(category) if category else None,
        priority=PriorityLevel(priority) if priority else None,
        sentiment=SentimentType(sentiment) if sentiment else None,
        response_suggestion=ResponseSuggestion(response) if response else None,
        team_assignment=TeamAssignment(team) if team else None
    )

    result = env.step(action)
    current_obs = result.observation

    return {
        "reward": result.reward,
        "done": result.done,
        "next_email": result.observation.current_email.model_dump() if not result.done else None,
        "step": result.observation.step,
        "inbox_count": result.observation.inbox_count,
        "processed_count": result.observation.processed_count,
        "cumulative_reward": result.info.get("cumulative_reward", 0.0)
    }

@app.get("/api/state")
async def get_state():
    """Get current environment state"""
    global env, current_obs
    if not env:
        return {"error": "Environment not initialized"}

    return env.state()

@app.get("/api/tasks")
async def get_tasks():
    """Get available tasks"""
    return {
        "tasks": [
            {
                "id": "basic_triage",
                "name": "Basic Email Categorization",
                "description": "Categorize emails into folders (Work, Personal, Spam)",
                "difficulty": "easy"
            },
            {
                "id": "priority_sentiment",
                "name": "Priority & Sentiment Analysis",
                "description": "Categorize AND assign priority + detect sentiment",
                "difficulty": "medium"
            },
            {
                "id": "intelligent_routing",
                "name": "Intelligent Multi-Task Routing",
                "description": "Full routing: category, priority, sentiment, response, team",
                "difficulty": "hard"
            }
        ]
    }

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    print("🚀 Email Triage System Web Demo")
    print(f"📱 Open http://localhost:{port} in your browser")
    print("🎯 Try the different tasks and see how rewards work!")
    uvicorn.run(app, host="0.0.0.0", port=port)