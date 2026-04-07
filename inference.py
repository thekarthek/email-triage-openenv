#!/usr/bin/env python3
"""
Baseline Inference Script for Email Triage System

This script runs an OpenAI model (specified via MODEL_NAME) against the Email Triage environment
and produces structured JSON logs in [START], [STEP], [END] format.

Environment Variables Required:
  - API_BASE_URL: Base URL for the LLM API (e.g., http://localhost:8000/v1)
  - MODEL_NAME: Model identifier (e.g., gpt-4)
  - API_KEY: API key for authentication
  - HF_TOKEN: Hugging Face token (optional, for HF model endpoints)
"""

import os
import sys
import json
import asyncio
import logging
from typing import List, Optional
from datetime import datetime

from openai import OpenAI
from dotenv import load_dotenv

from environment import (
    EmailTriageEnv,
    EmailTriageAction,
    EmailCategory,
    PriorityLevel,
    SentimentType,
    ResponseSuggestion,
    TeamAssignment,
)

# Load environment variables
load_dotenv()

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/v1")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4")
API_KEY = os.getenv("API_KEY", "sk-default")
HF_TOKEN = os.getenv("HF_TOKEN", "")

# Task and scoring configuration
TASKS = ["basic_triage", "priority_sentiment", "intelligent_routing"]
MAX_STEPS_PER_TASK = 100
MAX_TOTAL_REWARD = 8.0  # 8 emails max
SUCCESS_SCORE_THRESHOLD = 0.7  # 70% to be considered success

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)


# ============================================================================
# STRUCTURED LOGGING - EXACT FORMAT REQUIRED
# ============================================================================

def log_start(task: str, env: str, model: str) -> None:
    """Log the start of evaluation"""
    log_entry = {
        "event": "START",
        "task": task,
        "env": env,
        "model": model,
        "timestamp": datetime.utcnow().isoformat(),
    }
    print(json.dumps(log_entry), flush=True)


def log_step(step: int, action: str, reward: float, done: bool, error: Optional[str] = None) -> None:
    """Log a single step"""
    log_entry = {
        "event": "STEP",
        "step": step,
        "action": action,
        "reward": round(reward, 4),
        "done": done,
    }
    if error:
        log_entry["error"] = error
    print(json.dumps(log_entry), flush=True)


def log_end(success: bool, steps: int, score: float, rewards: List[float]) -> None:
    """Log the end of evaluation"""
    log_entry = {
        "event": "END",
        "success": success,
        "steps": steps,
        "score": round(score, 4),
        "total_reward": round(sum(rewards), 4),
        "avg_reward": round(sum(rewards) / len(rewards), 4) if rewards else 0.0,
        "timestamp": datetime.utcnow().isoformat(),
    }
    print(json.dumps(log_entry), flush=True)


# ============================================================================
# MODEL INTERACTION
# ============================================================================

def get_model_message(
    client: OpenAI,
    step: int,
    current_email_subject: str,
    current_email_body: str,
    last_reward: float,
    history: List[str],
    task_type: str,
) -> dict:
    """
    Get action from the model via OpenAI API.
    
    Args:
        client: OpenAI client
        step: current step number
        current_email_subject: subject of email to triage
        current_email_body: body of email to triage
        last_reward: reward from previous step
        history: list of previous actions/rewards
        task_type: the current task type
        
    Returns:
        Dictionary with the agent's action choices
    """
    
    # Build system prompt based on task type
    if task_type == "basic_triage":
        task_instructions = """You are email categorization expert. For each email, decide:
- category: One of [work, personal, spam]"""
        required_fields = "category"
    elif task_type == "priority_sentiment":
        task_instructions = """You are an email triage specialist. For each email, decide:
- category: One of [work, personal, spam]
- priority: One of [low, medium, high]
- sentiment: One of [positive, neutral, negative]"""
        required_fields = "category, priority, sentiment"
    else:  # intelligent_routing
        task_instructions = """You are an advanced email routing system. For each email, decide:
- category: One of [work, personal, spam]
- priority: One of [low, medium, high]
- sentiment: One of [positive, neutral, negative]
- response_suggestion: One of [acknowledge, followup, no_response, escalation]
- team_assignment: One of [sales, support, engineering, management, auto_archive]"""
        required_fields = "all 5 fields"
    
    system_message = f"""You are an expert email triage system. {task_instructions}

IMPORTANT: Respond ONLY with valid JSON. No markdown, no explanations.
Format: {{"category": "...", "priority": "...", "sentiment": "...", "response_suggestion": "...", "team_assignment": "..."}}
Use null for fields not required by this task."""
    
    # Build user message with context
    history_str = "\n".join(history[-3:]) if history else "(no history)"
    
    user_message = f"""Task: {task_type}
Step: {step}
Last reward: {last_reward:.2f}

Recent history:
{history_str}

Current email to triage:
Subject: {current_email_subject}
Body: {current_email_body}

Analyze and respond with JSON containing {required_fields}."""
    
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_message},
            ],
            temperature=0.3,
            max_tokens=200,
        )
        
        content = response.choices[0].message.content.strip()
        
        # Parse JSON response
        action_dict = json.loads(content)
        return action_dict
        
    except Exception as exc:
        print(f"[DEBUG] Model request failed: {exc}", flush=True)
        return {
            "category": "work",
            "priority": "medium",
            "sentiment": "neutral",
            "response_suggestion": "acknowledge",
            "team_assignment": "support",
        }


def parse_action(action_dict: dict, task_type: str) -> EmailTriageAction:
    """
    Convert model output dictionary to EmailTriageAction.
    
    Args:
        action_dict: Dictionary from model
        task_type: Current task type
        
    Returns:
        EmailTriageAction object
    """
    try:
        category = EmailCategory(action_dict.get("category")) if action_dict.get("category") else None
    except (ValueError, KeyError):
        category = EmailCategory.WORK
    
    try:
        priority = PriorityLevel(action_dict.get("priority")) if action_dict.get("priority") else None
    except (ValueError, KeyError):
        priority = PriorityLevel.MEDIUM if task_type in ["priority_sentiment", "intelligent_routing"] else None
    
    try:
        sentiment = SentimentType(action_dict.get("sentiment")) if action_dict.get("sentiment") else None
    except (ValueError, KeyError):
        sentiment = SentimentType.NEUTRAL if task_type in ["priority_sentiment", "intelligent_routing"] else None
    
    try:
        response_suggestion = ResponseSuggestion(action_dict.get("response_suggestion")) if action_dict.get("response_suggestion") else None
    except (ValueError, KeyError):
        response_suggestion = ResponseSuggestion.ACKNOWLEDGE if task_type == "intelligent_routing" else None
    
    try:
        team_assignment = TeamAssignment(action_dict.get("team_assignment")) if action_dict.get("team_assignment") else None
    except (ValueError, KeyError):
        team_assignment = TeamAssignment.SUPPORT if task_type == "intelligent_routing" else None
    
    return EmailTriageAction(
        category=category,
        priority=priority,
        sentiment=sentiment,
        response_suggestion=response_suggestion,
        team_assignment=team_assignment,
    )


# ============================================================================
# MAIN EVALUATION LOOP
# ============================================================================

async def run_task(client: OpenAI, task_name: str) -> dict:
    """
    Run a single task and return results.
    
    Args:
        client: OpenAI client
        task_name: Task to run ("basic_triage", "priority_sentiment", "intelligent_routing")
        
    Returns:
        Dictionary with task results
    """
    env = EmailTriageEnv(task_type=task_name)
    
    history: List[str] = []
    rewards: List[float] = []
    steps_taken = 0
    score = 0.0
    success = False
    
    log_start(task=task_name, env="EmailTriageSystem", model=MODEL_NAME)
    
    try:
        obs = env.reset()
        
        for step in range(1, MAX_STEPS_PER_TASK + 1):
            if step > 1 and steps_taken >= 8:  # Process 8 emails max per task
                break
            
            # Get action from model
            action_dict = get_model_message(
                client,
                step,
                obs.current_email.subject,
                obs.current_email.body,
                obs.previous_reward,
                history,
                task_name,
            )
            
            action = parse_action(action_dict, task_name)
            
            # Step environment
            result = env.step(action)
            obs = result.observation
            reward = result.reward or 0.0
            done = result.done
            
            rewards.append(reward)
            steps_taken = step
            
            # Log step
            action_summary = f"category={action.category}, priority={action.priority}, sentiment={action.sentiment}"
            log_step(step=step, action=action_summary, reward=reward, done=done, error=None)
            
            history.append(f"Step {step}: {action_summary} -> reward {reward:+.2f}")
            
            if done:
                break
        
        # Compute final score
        score = sum(rewards) / MAX_TOTAL_REWARD if MAX_TOTAL_REWARD > 0 else 0.0
        score = min(max(score, 0.0), 1.0)
        success = score >= SUCCESS_SCORE_THRESHOLD
        
    finally:
        log_end(success=success, steps=steps_taken, score=score, rewards=rewards)
    
    return {
        "task": task_name,
        "score": score,
        "success": success,
        "steps": steps_taken,
        "rewards": rewards,
    }


async def main() -> None:
    """Main evaluation loop for all tasks"""
    
    print(f"[INFO] Email Triage System - Baseline Inference", flush=True)
    print(f"[INFO] Model: {MODEL_NAME}", flush=True)
    print(f"[INFO] API Base: {API_BASE_URL}", flush=True)
    print(f"[INFO] Tasks: {', '.join(TASKS)}", flush=True)
    print(f"[INFO] Starting evaluation...\n", flush=True)
    
    # Initialize OpenAI client
    client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)
    
    all_results = []
    
    # Run each task
    for task_name in TASKS:
        print(f"\n{'='*60}", flush=True)
        print(f"Running task: {task_name}", flush=True)
        print(f"{'='*60}\n", flush=True)
        
        result = await run_task(client, task_name)
        all_results.append(result)
        
        print(f"\nTask {task_name} - Score: {result['score']:.4f}, Success: {result['success']}", flush=True)
    
    # Summary
    print(f"\n{'='*60}", flush=True)
    print("FINAL RESULTS", flush=True)
    print(f"{'='*60}", flush=True)
    
    total_score = sum(r["score"] for r in all_results) / len(all_results)
    total_success = sum(1 for r in all_results if r["success"])
    
    for result in all_results:
        print(f"{result['task']:30s} - Score: {result['score']:.4f}, Success: {result['success']}", flush=True)
    
    print(f"\nAverage Score: {total_score:.4f}")
    print(f"Success Rate: {total_success}/{len(TASKS)}")
    
    return total_score


if __name__ == "__main__":
    score = asyncio.run(main())
    sys.exit(0 if score >= SUCCESS_SCORE_THRESHOLD else 1)
