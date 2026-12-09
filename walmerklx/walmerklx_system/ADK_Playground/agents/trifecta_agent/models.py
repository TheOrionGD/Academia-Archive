"""Pydantic data models for the 10-Subagent Trifecta Adaptive Learning Swarm."""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class StudyCoachInput(BaseModel):
    """Input containing student identity, topic, and difficulty."""
    student_name: str = Field(default="Student", description="Name of student")
    topic: str = Field(description="The subject or topic the student wants to study.")
    difficulty: str = Field(default="medium", description="The difficulty level: easy, medium, or hard.")
    is_test: bool = Field(default=False, description="Whether this is a test query.")


class PrerequisiteEvaluation(BaseModel):
    """Output from prerequisite knowledge evaluator subagent."""
    topic: str
    readiness_score: float  # 0.0 - 100.0
    prerequisites_met: List[str]
    suggested_foundational_review: List[str]
    is_ready: bool


class CognitiveLoadAssessment(BaseModel):
    """Output from cognitive load & Bloom's taxonomy optimizer."""
    blooms_taxonomy_level: str  # REMEMBER, UNDERSTAND, APPLY, ANALYZE, EVALUATE, CREATE
    recommended_pacing_minutes_per_session: int
    scaffolding_tier: str  # GUIDED, INDEPENDENT, ADVANCED
    interactive_ratio: float


class MultipleChoiceQuestion(BaseModel):
    """A single multiple choice question."""
    question: str = Field(description="The question text.")
    options: List[str] = Field(description="List of 4 options (A, B, C, D).")
    correct_option: str = Field(description="The correct option letter: A, B, C, or D.")
    explanation: str = Field(description="Explanation of why this option is correct.")
    subtopic: str = Field(description="The subtopic covered.")


class QuizQuestions(BaseModel):
    """Container for quiz questions."""
    questions: List[MultipleChoiceQuestion] = Field(description="List of multiple-choice questions.")


class QuestionResult(BaseModel):
    """Individual question result."""
    question: str
    options: List[str]
    student_answer: str
    correct_answer: str
    is_correct: bool
    explanation: str
    feedback: str
    subtopic: str


class QuizResult(BaseModel):
    """Overall results of completed quiz."""
    topic: str
    score_pct: float
    per_question_results: List[QuestionResult]


class PedagogicalFeedbackReport(BaseModel):
    """Socratic pedagogical coaching and cognitive misconception report."""
    primary_misconceptions: List[str]
    socratic_guidance_prompt: str
    retention_confidence_score: float


class WeaknessEntry(BaseModel):
    """Proficiency entry for a subtopic."""
    topic: str
    score: float
    priority: str  # high, medium, low


class WeaknessReport(BaseModel):
    """Weakness tracker report."""
    weaknesses: List[WeaknessEntry]


class SpacedRepetitionSchedule(BaseModel):
    """Ebbinghaus forgetting curve spaced review schedule."""
    intervals_days: List[int]
    review_checkpoints: List[str]
    target_retention_pct: float


class StudyPlanDay(BaseModel):
    """Daily study plan item."""
    day: int
    focus_topic: str
    learning_objective: str
    suggested_resources: List[str]
    estimated_duration_minutes: int


class StudyPlan(BaseModel):
    """Comprehensive personalized study plan."""
    days: List[StudyPlanDay]


class CertifiedCurriculumCertificate(BaseModel):
    """Accredited curriculum certificate requiring educator / parent signoff."""
    student_name: str
    topic: str
    accreditation_status: str  # APPROVED, REVISED, REJECTED
    curriculum_digest: str
    educator_attestation: str
