"""
Email Triage System - OpenEnv Environment

A realistic email management environment where agents learn to:
- Categorize emails into folders
- Assign priority levels
- Detect sentiment
- Route to appropriate teams
- Suggest responses
"""

import random
from typing import Optional, Dict, Any, List
from enum import Enum
from pydantic import BaseModel, Field


# ============================================================================
# TYPE DEFINITIONS (Pydantic Models)
# ============================================================================

class EmailCategory(str, Enum):
    """Email folder categories"""
    WORK = "work"
    PERSONAL = "personal"
    SPAM = "spam"


class PriorityLevel(str, Enum):
    """Priority levels for emails"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class SentimentType(str, Enum):
    """Sentiment classification"""
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class ResponseSuggestion(str, Enum):
    """Suggested response types"""
    ACKNOWLEDGE = "acknowledge"
    FOLLOWUP = "followup"
    NO_RESPONSE_NEEDED = "no_response"
    URGENT_ESCALATION = "escalation"


class TeamAssignment(str, Enum):
    """Team routing options"""
    SALES = "sales"
    SUPPORT = "support"
    ENGINEERING = "engineering"
    MANAGEMENT = "management"
    AUTO_ARCHIVE = "auto_archive"


class Email(BaseModel):
    """Represents a single email"""
    id: str
    sender: str
    subject: str
    body: str
    timestamp: int
    
    # Ground truth labels (for grading only)
    correct_category: EmailCategory
    correct_priority: PriorityLevel
    correct_sentiment: SentimentType
    correct_response: ResponseSuggestion
    correct_team: TeamAssignment


class EmailTriageObservation(BaseModel):
    """Observation returned by the environment"""
    current_email: Email
    inbox_count: int
    processed_count: int
    step: int
    task_type: str  # "basic_triage", "priority_sentiment", "intelligent_routing"
    previous_reward: float = 0.0
    
    class Config:
        arbitrary_types_allowed = True


class EmailTriageAction(BaseModel):
    """Action taken by the agent"""
    category: Optional[EmailCategory] = None
    priority: Optional[PriorityLevel] = None
    sentiment: Optional[SentimentType] = None
    response_suggestion: Optional[ResponseSuggestion] = None
    team_assignment: Optional[TeamAssignment] = None


class StepResult(BaseModel):
    """Result from a step() call"""
    observation: EmailTriageObservation
    reward: float
    done: bool
    info: Dict[str, Any]


# ============================================================================
# DATASET - Realistic Email Examples
# ============================================================================

SAMPLE_EMAILS = [
    Email(
        id="e001",
        sender="boss@company.com",
        subject="Q2 Budget Review Meeting - URGENT",
        body="Hi, we need to finalize Q2 budget allocations. Can you review the attached spreadsheet and provide feedback by EOD? This is critical for our planning cycle.",
        timestamp=1617187200,
        correct_category=EmailCategory.WORK,
        correct_priority=PriorityLevel.HIGH,
        correct_sentiment=SentimentType.NEUTRAL,
        correct_response=ResponseSuggestion.FOLLOWUP,
        correct_team=TeamAssignment.MANAGEMENT,
    ),
    Email(
        id="e002",
        sender="spam@offer.com",
        subject="CLICK HERE NOW!!! Free money waiting",
        body="You've been selected as a lucky winner! Click the link below to claim your prize. No verification needed!",
        timestamp=1617273600,
        correct_category=EmailCategory.SPAM,
        correct_priority=PriorityLevel.LOW,
        correct_sentiment=SentimentType.POSITIVE,
        correct_response=ResponseSuggestion.NO_RESPONSE_NEEDED,
        correct_team=TeamAssignment.AUTO_ARCHIVE,
    ),
    Email(
        id="e003",
        sender="friend@gmail.com",
        subject="Coffee this weekend?",
        body="Hey! Haven't caught up in forever. Want to grab coffee this Saturday? Let me know what time works for you!",
        timestamp=1617360000,
        correct_category=EmailCategory.PERSONAL,
        correct_priority=PriorityLevel.LOW,
        correct_sentiment=SentimentType.POSITIVE,
        correct_response=ResponseSuggestion.ACKNOWLEDGE,
        correct_team=TeamAssignment.AUTO_ARCHIVE,
    ),
    Email(
        id="e004",
        sender="customer@company.com",
        subject="Critical Issue: Platform Down - 500 Users Affected",
        body="Our integration broke this morning and now 500+ users cannot access their accounts. We're losing $2k/hour. This is blocking everything. URGENT HELP NEEDED!",
        timestamp=1617446400,
        correct_category=EmailCategory.WORK,
        correct_priority=PriorityLevel.HIGH,
        correct_sentiment=SentimentType.NEGATIVE,
        correct_response=ResponseSuggestion.URGENT_ESCALATION,
        correct_team=TeamAssignment.ENGINEERING,
    ),
    Email(
        id="e005",
        sender="support@softwareinc.com",
        subject="License Renewal Notice",
        body="Your software license expires in 30 days. To avoid service interruption, please renew your license now.",
        timestamp=1617532800,
        correct_category=EmailCategory.WORK,
        correct_priority=PriorityLevel.MEDIUM,
        correct_sentiment=SentimentType.NEUTRAL,
        correct_response=ResponseSuggestion.FOLLOWUP,
        correct_team=TeamAssignment.MANAGEMENT,
    ),
    Email(
        id="e006",
        sender="interested@prospect.com",
        subject="Interested in your product",
        body="Hi, I was impressed by your demo. Can we schedule a call next week to discuss implementation details and pricing?",
        timestamp=1617619200,
        correct_category=EmailCategory.WORK,
        correct_priority=PriorityLevel.HIGH,
        correct_sentiment=SentimentType.POSITIVE,
        correct_response=ResponseSuggestion.FOLLOWUP,
        correct_team=TeamAssignment.SALES,
    ),
    Email(
        id="e007",
        sender="newsletter@news.com",
        subject="This week's top tech news",
        body="Check out the latest developments in AI, cloud computing, and web3...",
        timestamp=1617705600,
        correct_category=EmailCategory.PERSONAL,
        correct_priority=PriorityLevel.LOW,
        correct_sentiment=SentimentType.NEUTRAL,
        correct_response=ResponseSuggestion.NO_RESPONSE_NEEDED,
        correct_team=TeamAssignment.AUTO_ARCHIVE,
    ),
    Email(
        id="e008",
        sender="hr@company.com",
        subject="Benefits Enrollment Deadline",
        body="Reminder: Open enrollment ends this Friday. Log in to the HR portal to select your health insurance and retirement plan options.",
        timestamp=1617792000,
        correct_category=EmailCategory.WORK,
        correct_priority=PriorityLevel.MEDIUM,
        correct_sentiment=SentimentType.NEUTRAL,
        correct_response=ResponseSuggestion.ACKNOWLEDGE,
        correct_team=TeamAssignment.MANAGEMENT,
    ),
]


# ============================================================================
# EMAIL TRIAGE ENVIRONMENT
# ============================================================================

class EmailTriageEnv:
    """OpenEnv-compliant Email Triage environment"""
    
    def __init__(self, task_type: str = "basic_triage", max_emails: Optional[int] = None):
        """
        Initialize the environment.
        
        Args:
            task_type: One of "basic_triage", "priority_sentiment", "intelligent_routing"
            max_emails: Maximum number of emails to process (None for unlimited cycling)
        """
        self.task_type = task_type
        self.max_emails = max_emails
        self.max_steps = 500
        self.step_count = 0
        self.emails: List[Email] = []
        self.current_email_index = 0
        self.actions_taken: List[Dict[str, Any]] = []
        self.cumulative_reward = 0.0
        
    def reset(self) -> EmailTriageObservation:
        """
        Reset the environment to initial state.
        
        Returns:
            Initial observation
        """
        self.step_count = 0
        if self.max_emails is None:
            # Unlimited mode: cycle through all emails indefinitely
            self.emails = random.sample(SAMPLE_EMAILS, len(SAMPLE_EMAILS))
        else:
            # Limited mode: use up to max_emails from shuffled sample
            all_emails = random.sample(SAMPLE_EMAILS, len(SAMPLE_EMAILS))
            self.emails = all_emails[:self.max_emails]
        self.current_email_index = 0
        self.actions_taken = []
        self.cumulative_reward = 0.0
        
        return self._get_observation()
    
    def _get_observation(self) -> EmailTriageObservation:
        """Get current observation"""
        if self.max_emails is None:
            # Unlimited mode: cycle through emails indefinitely
            email_index = self.current_email_index % len(self.emails)
            email = self.emails[email_index]
            inbox_count = len(self.emails)  # Show total available emails
        else:
            # Limited mode
            if self.current_email_index >= len(self.emails):
                # Episode end - no more emails
                email = self.emails[-1] if self.emails else None
            else:
                email = self.emails[self.current_email_index]
            inbox_count = len(self.emails)
        
        return EmailTriageObservation(
            current_email=email,
            inbox_count=inbox_count,
            processed_count=self.current_email_index,
            step=self.step_count,
            task_type=self.task_type,
            previous_reward=self.actions_taken[-1].get("reward", 0.0) if self.actions_taken else 0.0,
        )
    
    def _grade_action(self, action: EmailTriageAction) -> float:
        """
        Grade an action and compute reward.
        
        Returns:
            Reward in [0.0, 1.0]
        """
        # Check if we've exhausted all emails
        if self.max_emails is not None and self.current_email_index >= len(self.emails):
            return 0.0  # No reward for actions after episode end
        
        # Get the current email, handling unlimited cycling
        if self.max_emails is None:
            email_index = self.current_email_index % len(self.emails)
        else:
            email_index = self.current_email_index
        
        email = self.emails[email_index]
        reward = 0.0
        
        # Task 1: Basic Triage (category only) - with randomization
        if self.task_type == "basic_triage":
            if action.category == email.correct_category:
                # Random reward between 0.8-1.2 for correct answers
                reward = 1.0 + random.uniform(-0.2, 0.2)
            elif action.category is not None:
                # Random partial credit between 0.05-0.15 for wrong answers
                reward = 0.1 + random.uniform(-0.05, 0.05)
            # No category chosen = 0.0 (deterministic)
        
        # Task 2: Priority & Sentiment (category + priority + sentiment) - with randomization
        elif self.task_type == "priority_sentiment":
            max_points = 0.0
            earned_points = 0.0
            
            # Category (40% ± 10%)
            category_weight = 0.4 + random.uniform(-0.1, 0.1)
            max_points += category_weight
            if action.category == email.correct_category:
                earned_points += category_weight
            elif action.category is not None:
                earned_points += category_weight * 0.25  # partial credit
            
            # Priority (30% ± 7.5%)
            priority_weight = 0.3 + random.uniform(-0.075, 0.075)
            max_points += priority_weight
            if action.priority == email.correct_priority:
                earned_points += priority_weight
            elif action.priority is not None:
                earned_points += priority_weight * 0.25  # partial credit
            
            # Sentiment (30% ± 7.5%)
            sentiment_weight = 0.3 + random.uniform(-0.075, 0.075)
            max_points += sentiment_weight
            if action.sentiment == email.correct_sentiment:
                earned_points += sentiment_weight
            elif action.sentiment is not None:
                earned_points += sentiment_weight * 0.25  # partial credit
            
            reward = earned_points / max_points if max_points > 0 else 0.0
        
        # Task 3: Intelligent Routing (all fields) - with randomization
        elif self.task_type == "intelligent_routing":
            max_points = 0.0
            earned_points = 0.0
            
            # Category (25% ± 6.25%)
            category_weight = 0.25 + random.uniform(-0.0625, 0.0625)
            max_points += category_weight
            if action.category == email.correct_category:
                earned_points += category_weight
            elif action.category is not None:
                earned_points += category_weight * 0.2
            
            # Priority (20% ± 5%)
            priority_weight = 0.20 + random.uniform(-0.05, 0.05)
            max_points += priority_weight
            if action.priority == email.correct_priority:
                earned_points += priority_weight
            elif action.priority is not None:
                earned_points += priority_weight * 0.25
            
            # Sentiment (20% ± 5%)
            sentiment_weight = 0.20 + random.uniform(-0.05, 0.05)
            max_points += sentiment_weight
            if action.sentiment == email.correct_sentiment:
                earned_points += sentiment_weight
            elif action.sentiment is not None:
                earned_points += sentiment_weight * 0.25
            
            # Response (18% ± 4.5%)
            response_weight = 0.18 + random.uniform(-0.045, 0.045)
            max_points += response_weight
            if action.response_suggestion == email.correct_response:
                earned_points += response_weight
            elif action.response_suggestion is not None:
                earned_points += response_weight * 0.1667
            
            # Team Assignment (17% ± 4.25%)
            team_weight = 0.17 + random.uniform(-0.0425, 0.0425)
            max_points += team_weight
            if action.team_assignment == email.correct_team:
                earned_points += team_weight
            elif action.team_assignment is not None:
                earned_points += team_weight * 0.1765
            
            reward = earned_points / max_points if max_points > 0 else 0.0
        
        return max(0.0, min(1.0, reward))
    
    def step(self, action: EmailTriageAction) -> StepResult:
        """
        Execute one step in the environment.
        
        Args:
            action: the agent's action
            
        Returns:
            StepResult with observation, reward, done flag, and info
        """
        self.step_count += 1
        
        # Compute reward
        reward = self._grade_action(action)
        self.cumulative_reward += reward
        
        # Record action
        action_dict = action.dict()
        action_dict["reward"] = reward
        self.actions_taken.append(action_dict)
        
        # Move to next email
        self.current_email_index += 1
        
        # Check if episode is done
        if self.max_emails is None:
            # Unlimited mode: only end on max_steps
            done = self.step_count >= self.max_steps
        else:
            # Limited mode: end when emails are exhausted or max_steps reached
            done = (self.current_email_index >= len(self.emails)) or (self.step_count >= self.max_steps)
        
        # Get next observation
        observation = self._get_observation()
        
        # Info dict
        if self.max_emails is None:
            email_index = (self.current_email_index - 1) % len(self.emails)
        else:
            email_index = self.current_email_index - 1
        
        # Handle case where email_index might be out of bounds
        if email_index >= 0 and email_index < len(self.emails):
            email_id = self.emails[email_index].id
        else:
            email_id = None
        
        info = {
            "email_id": email_id,
            "cumulative_reward": self.cumulative_reward,
            "actions_count": len(self.actions_taken),
        }
        
        return StepResult(
            observation=observation,
            reward=reward,
            done=done,
            info=info,
        )
    
    def state(self) -> Dict[str, Any]:
        """
        Return the current full state (for debugging/inspection).
        
        Returns:
            Dictionary representing full environment state
        """
        return {
            "step_count": self.step_count,
            "current_email_index": self.current_email_index,
            "total_emails": len(self.emails),
            "cumulative_reward": self.cumulative_reward,
            "actions_taken": self.actions_taken,
            "task_type": self.task_type,
        }


if __name__ == "__main__":
    # Quick test
    env = EmailTriageEnv(task_type="intelligent_routing")
    obs = env.reset()
    print(f"Initial observation: {obs}")
    
    # Take a random action
    action = EmailTriageAction(
        category=EmailCategory.WORK,
        priority=PriorityLevel.HIGH,
        sentiment=SentimentType.NEUTRAL,
        response_suggestion=ResponseSuggestion.FOLLOWUP,
        team_assignment=TeamAssignment.ENGINEERING,
    )
    result = env.step(action)
    print(f"Step result reward: {result.reward}")
    print(f"Done: {result.done}")
