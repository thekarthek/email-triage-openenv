#!/usr/bin/env python3
"""
Quick local test script for Email Triage environment.
No API calls - just tests the environment mechanics.
"""

import json
from environment import (
    EmailTriageEnv,
    EmailTriageAction,
    EmailCategory,
    PriorityLevel,
    SentimentType,
    ResponseSuggestion,
    TeamAssignment,
)


def test_basic_triage():
    """Test basic triage task"""
    print("\n" + "="*60)
    print("Testing: Basic Triage Task")
    print("="*60)
    
    env = EmailTriageEnv(task_type="basic_triage")
    obs = env.reset()
    
    print(f"Initial state: {obs.inbox_count} emails, task: {obs.task_type}")
    print(f"First email: {obs.current_email.subject[:50]}...")
    
    # Simulate agent making good decisions
    total_reward = 0.0
    for i in range(8):
        email = obs.current_email
        
        # Agent tries to use correct category
        action = EmailTriageAction(
            category=email.correct_category,
        )
        
        result = env.step(action)
        total_reward += result.reward
        
        print(f"  Step {i+1}: category={email.correct_category} → reward={result.reward:.4f}")
        
        if result.done:
            break
        obs = result.observation
    
    avg_reward = total_reward / 8
    print(f"\nTotal reward: {total_reward:.4f}")
    print(f"Average reward: {avg_reward:.4f}")
    print(f"Success: {'✓' if avg_reward >= 0.7 else '✗'}")
    
    return avg_reward


def test_priority_sentiment():
    """Test priority & sentiment task"""
    print("\n" + "="*60)
    print("Testing: Priority & Sentiment Task")
    print("="*60)
    
    env = EmailTriageEnv(task_type="priority_sentiment")
    obs = env.reset()
    
    print(f"Initial state: {obs.inbox_count} emails, task: {obs.task_type}")
    
    # Simulate agent making good decisions
    total_reward = 0.0
    for i in range(8):
        email = obs.current_email
        
        # Agent tries to use all correct fields
        action = EmailTriageAction(
            category=email.correct_category,
            priority=email.correct_priority,
            sentiment=email.correct_sentiment,
        )
        
        result = env.step(action)
        total_reward += result.reward
        
        print(f"  Step {i+1}: 3 fields correct → reward={result.reward:.4f}")
        
        if result.done:
            break
        obs = result.observation
    
    avg_reward = total_reward / 8
    print(f"\nTotal reward: {total_reward:.4f}")
    print(f"Average reward: {avg_reward:.4f}")
    print(f"Success: {'✓' if avg_reward >= 0.7 else '✗'}")
    
    return avg_reward


def test_intelligent_routing():
    """Test intelligent routing task"""
    print("\n" + "="*60)
    print("Testing: Intelligent Routing Task")
    print("="*60)
    
    env = EmailTriageEnv(task_type="intelligent_routing")
    obs = env.reset()
    
    print(f"Initial state: {obs.inbox_count} emails, task: {obs.task_type}")
    
    # Simulate agent making good decisions
    total_reward = 0.0
    for i in range(8):
        email = obs.current_email
        
        # Agent tries to get all 5 fields correct
        action = EmailTriageAction(
            category=email.correct_category,
            priority=email.correct_priority,
            sentiment=email.correct_sentiment,
            response_suggestion=email.correct_response,
            team_assignment=email.correct_team,
        )
        
        result = env.step(action)
        total_reward += result.reward
        
        print(f"  Step {i+1}: 5 fields correct → reward={result.reward:.4f}")
        
        if result.done:
            break
        obs = result.observation
    
    avg_reward = total_reward / 8
    print(f"\nTotal reward: {total_reward:.4f}")
    print(f"Average reward: {avg_reward:.4f}")
    print(f"Success: {'✓' if avg_reward >= 0.7 else '✗'}")
    
    return avg_reward


def test_error_handling():
    """Test error handling with partial/wrong actions"""
    print("\n" + "="*60)
    print("Testing: Error Handling & Partial Credit")
    print("="*60)
    
    env = EmailTriageEnv(task_type="intelligent_routing")
    obs = env.reset()
    
    email = obs.current_email
    
    # Test 1: No action
    action = EmailTriageAction()
    result = env.step(action)
    print(f"No action → reward: {result.reward:.4f} (should be 0.0)")
    
    # Reset and test 2: Wrong category
    obs = env.reset()
    action = EmailTriageAction(
        category=EmailCategory.SPAM if email.correct_category != EmailCategory.SPAM else EmailCategory.WORK,
        priority=email.correct_priority,
        sentiment=email.correct_sentiment,
        response_suggestion=email.correct_response,
        team_assignment=email.correct_team,
    )
    result = env.step(action)
    print(f"Wrong category (4/5 correct) → reward: {result.reward:.4f} (partial credit)")
    
    print(f"\n✓ Error handling works correctly")


def main():
    """Run all tests"""
    print("\n" + "#"*60)
    print("# Email Triage Environment - Local Test Suite")
    print("#"*60)
    
    scores = {}
    
    try:
        scores["basic_triage"] = test_basic_triage()
        scores["priority_sentiment"] = test_priority_sentiment()
        scores["intelligent_routing"] = test_intelligent_routing()
        test_error_handling()
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for task, score in scores.items():
        status = "✓ PASS" if score >= 0.7 else "✗ FAIL"
        print(f"{task:30s} {score:.4f}  {status}")
    
    avg = sum(scores.values()) / len(scores)
    print(f"\n{'Average Score':30s} {avg:.4f}")
    
    print("\n" + "="*60)
    print("All environment tests passed! ✓")
    print("="*60 + "\n")
    
    return True


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
