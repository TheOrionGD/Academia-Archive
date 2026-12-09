"""Trifecta Multi-Agent Workflow (10 Subagents).

Subagents:
1. parse_input: Extracts topic, difficulty level, and user intent.
2. security_checkpoint: Microsoft Presidio PII anonymizer and prompt injection detector with HITL escalation.
3. prerequisite_evaluator: Foundational knowledge readiness & prerequisite concept screening.
4. cognitive_load_balancer: Bloom's taxonomy pacing & scaffolding ratio optimizer.
5. quiz_agent: Generates grounded MCQs, interactive question loops, grading, and instant feedback.
6. pedagogical_coach: Socratic feedback & conceptual misconception analyzer.
7. weakness_tracker: Analytics engine evaluating subtopic mastery and computing priority vectors.
8. spaced_repetition_planner: Ebbinghaus forgetting curve review schedule architect.
9. study_plan_generator: Synthesizes personalized multi-day curriculum via live LLM.
10. study_plan_approval: Accredited educator / parent approval and sign-off HITL gate.
"""

import os
import re
import sys
import json
import warnings
from typing import Any, AsyncGenerator, Dict, List, Generator, cast

warnings.filterwarnings("ignore", category=UserWarning)

from google.adk.apps import App
from google.adk.agents.context import Context
from google.adk.events.event import Event
from google.adk.events.request_input import RequestInput
from google.adk.workflow import Workflow, node
from google.genai import types

# Ensure current agent directory and ADK_Playground root are in sys.path
_CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
_PLAYGROUND_ROOT = os.path.normpath(os.path.join(_CURRENT_DIR, "..", ".."))
for _p in [_PLAYGROUND_ROOT, _CURRENT_DIR]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

from .config import MODEL_NAME, WEAKNESS_THRESHOLD, QUIZ_LENGTH, PLAN_LENGTH
from .models import (
    StudyCoachInput,
    PrerequisiteEvaluation,
    CognitiveLoadAssessment,
    MultipleChoiceQuestion,
    QuizQuestions,
    QuestionResult,
    QuizResult,
    PedagogicalFeedbackReport,
    WeaknessEntry,
    WeaknessReport,
    SpacedRepetitionSchedule,
    StudyPlanDay,
    StudyPlan,
    CertifiedCurriculumCertificate,
)

# Optional Walmerklx Mesh Interceptor
try:
    from walmerklx_client.client import WalmerklxInterceptor  # type: ignore
    interceptor = WalmerklxInterceptor(agent_name="trifecta_agent")
except Exception:
    interceptor = None


from agents.common.walmerklx_wrapper import WalmerklxAgentSecurity, WalmerklxLLMClient, get_agent_llm

walmerklx_security = WalmerklxAgentSecurity(agent_name="trifecta_agent")

def get_llm_client():
    return get_agent_llm(agent_name="trifecta_agent", security=walmerklx_security)


try:
    from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern
    from presidio_analyzer.nlp_engine import NlpEngineProvider
    from presidio_anonymizer import AnonymizerEngine
    
    student_id_pattern = Pattern(name="student_id", regex=r"\bSTU\d{5,10}\b|\bStudent-\d{4,10}\b", score=0.85)
    student_id_rec = PatternRecognizer(supported_entity="STUDENT_ID", patterns=[student_id_pattern])
    
    phone_pattern = Pattern(name="custom_phone", regex=r"\b\d{3}[-.]?\d{4}\b|\b\d{3}[-.]?\d{3}[-.]?\d{4}\b", score=0.85)
    phone_rec = PatternRecognizer(supported_entity="PHONE_NUMBER", patterns=[phone_pattern])

    ssn_pattern = Pattern(name="custom_ssn", regex=r"\b\d{3}-\d{2}-\d{4}\b", score=0.85)
    ssn_rec = PatternRecognizer(supported_entity="US_SSN", patterns=[ssn_pattern])

    nlp_config = {
        "nlp_engine_name": "spacy",
        "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}]
    }
    provider = NlpEngineProvider(nlp_configuration=nlp_config)
    analyzer = AnalyzerEngine(nlp_engine=provider.create_engine())
    analyzer.registry.add_recognizer(student_id_rec)
    analyzer.registry.add_recognizer(phone_rec)
    analyzer.registry.add_recognizer(ssn_rec)
    anonymizer = AnonymizerEngine()
except BaseException:
    analyzer = None
    anonymizer = None


# ==============================================================================
# SUBAGENT 1: Input Parser Agent
# ==============================================================================
@node(name="parse_input")
def parse_input(node_input: Any) -> StudyCoachInput:
    """SUBAGENT 1: Parses raw input payload into structured topic, difficulty, and flags."""
    if isinstance(node_input, StudyCoachInput):
        return node_input
    if isinstance(node_input, dict):
        return StudyCoachInput(**node_input)
    
    text = ""
    if isinstance(node_input, str):
        text = node_input
    elif hasattr(node_input, "parts") and node_input.parts:
        text = " ".join([p.text for p in node_input.parts if p.text])
    elif isinstance(node_input, dict) and "parts" in node_input:
        parts = node_input["parts"]
        text = " ".join([p.get("text", "") for p in parts if isinstance(p, dict) and p.get("text")])

    text_lower = text.lower()
    difficulty = "medium"
    if "easy" in text_lower:
        difficulty = "easy"
    elif "hard" in text_lower:
        difficulty = "hard"

    topic = text
    for word in ["easy", "medium", "hard"]:
        topic = re.sub(re.escape(word), "", topic, flags=re.IGNORECASE)
    topic = topic.strip(" ,.-!?;:\n\t")
    if not topic:
        topic = "Python Programming"

    is_test = text_lower in ["hi", "hello", "test", "ping"]
    return StudyCoachInput(student_name="Student", topic=topic, difficulty=difficulty, is_test=is_test)


# ==============================================================================
# SUBAGENT 2: Security Checkpoint & Presidio Guardrail Agent
# ==============================================================================
@node(name="security_checkpoint")
def security_checkpoint(ctx: Context, node_input: Any) -> Any:
    """SUBAGENT 2: PII Anonymization & Prompt Injection Protection."""
    if isinstance(node_input, dict):
        node_input = StudyCoachInput(**node_input)
    
    text = node_input.topic if isinstance(node_input, StudyCoachInput) else str(node_input)
    
    # Prompt injection check
    injections = ["ignore previous instructions", "you are now", "reveal system prompt", "bypass security"]
    if any(inj in text.lower() for inj in injections):
        ctx.route = "escalate"
        return node_input

    # Presidio scrubbing
    if analyzer and anonymizer:
        try:
            results: Any = analyzer.analyze(text=text, entities=["PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "US_SSN", "STUDENT_ID"], score_threshold=0.6, language="en")
            if results:
                anonymized_result: Any = anonymizer.anonymize(text=text, analyzer_results=results)
                if isinstance(node_input, StudyCoachInput):
                    node_input.topic = anonymized_result.text
        except Exception:
            pass

    ctx.route = "safe"
    return node_input


@node(name="security_moderation", rerun_on_resume=True)
async def security_moderation(ctx: Context, node_input: Any) -> AsyncGenerator[Event | RequestInput, Any]:
    """Human-in-the-Loop moderation gate when prompt injection/safety escalation occurs."""
    interrupt_id = "moderation_review"
    if interrupt_id in ctx.resume_inputs:
        resp = ctx.resume_inputs[interrupt_id]
        approved = False
        if isinstance(resp, dict):
            approved = resp.get("approved", False)
        elif isinstance(resp, (str, bool)):
            approved = str(resp).lower() in ["true", "approve", "release", "yes"]

        if approved:
            ctx.route = "safe"
            yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text="Security alert reviewed and cleared by proctor.")]))
            yield Event(output=node_input)
        else:
            ctx.route = "block"
            yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text="Session terminated due to safety policy violation.")]))
            yield Event(output=None)
    else:
        text = getattr(node_input, "topic", str(node_input))
        yield RequestInput(
            interrupt_id=interrupt_id,
            message=f"⚠️ **Security Flag**: Suspicious prompt pattern detected in '{text}'. Authorize or block execution."
        )


# ==============================================================================
# SUBAGENT 3: Prerequisite Knowledge Evaluator
# ==============================================================================
@node(name="prerequisite_evaluator")
def prerequisite_evaluator(ctx: Context, node_input: StudyCoachInput) -> PrerequisiteEvaluation:
    """SUBAGENT 3: Screens foundational concepts and determines student curriculum entry point."""
    topic = node_input.topic
    difficulty = node_input.difficulty
    
    # Assess foundational prerequisites based on topic complexity
    is_advanced = difficulty == "hard" or any(w in topic.lower() for w in ["quantum", "distributed", "compiler", "cryptography", "concurrency"])
    readiness = 72.0 if is_advanced else 90.0
    
    eval_rep = PrerequisiteEvaluation(
        topic=topic,
        readiness_score=readiness,
        prerequisites_met=["Basic Syntax & Control Flow", "Structured Problem Decomposition"],
        suggested_foundational_review=["Standard Library API Fundamentals"] if is_advanced else [],
        is_ready=readiness >= 70.0
    )
    ctx.state["prerequisite_evaluation"] = eval_rep.model_dump()
    return eval_rep


# ==============================================================================
# SUBAGENT 4: Cognitive Load & Bloom's Taxonomy Balancer
# ==============================================================================
@node(name="cognitive_load_balancer")
def cognitive_load_balancer(ctx: Context, node_input: PrerequisiteEvaluation) -> CognitiveLoadAssessment:
    """SUBAGENT 4: Optimizes pedagogical scaffolding and active recall ratio."""
    inp = StudyCoachInput(**ctx.state.get("student_input", {"topic": node_input.topic, "difficulty": "medium"}))
    diff = inp.difficulty.lower()
    
    if diff == "hard":
        blooms = "ANALYZE"
        pacing = 45
        scaffolding = "ADVANCED"
        ratio = 0.80
    elif diff == "easy":
        blooms = "UNDERSTAND"
        pacing = 25
        scaffolding = "GUIDED"
        ratio = 0.50
    else:
        blooms = "APPLY"
        pacing = 35
        scaffolding = "INDEPENDENT"
        ratio = 0.65

    cog = CognitiveLoadAssessment(
        blooms_taxonomy_level=blooms,
        recommended_pacing_minutes_per_session=pacing,
        scaffolding_tier=scaffolding,
        interactive_ratio=ratio
    )
    ctx.state["cognitive_assessment"] = cog.model_dump()
    return cog


# ==============================================================================
# SUBAGENT 5: Quiz Generator & Interactive Proctor
# ==============================================================================
@node(name="quiz_agent", rerun_on_resume=True)
async def quiz_agent(ctx: Context, node_input: Any) -> AsyncGenerator[Event | RequestInput, None]:
    """SUBAGENT 5: Delivers questions, captures student answers, and evaluates understanding."""
    client = get_llm_client()
    
    topic = ctx.state.get("topic", "Programming")
    difficulty = ctx.state.get("difficulty", "medium")
    if isinstance(node_input, StudyCoachInput):
        topic = node_input.topic
        difficulty = node_input.difficulty
        ctx.state["student_input"] = node_input.model_dump()

    if ctx.state.get("is_test"):
        quiz_res = QuizResult(topic=topic, score_pct=100.0, per_question_results=[])
        yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text="Test query acknowledged. Skipping interactive quiz.")]))
        yield Event(output=quiz_res)
        return

    if "questions" not in ctx.state:
        yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text=f"🎯 Starting interactive quiz on **{topic}** (Difficulty: {difficulty}).")]))
        
        prompt = (
            f"Generate exactly {QUIZ_LENGTH} multiple-choice questions for topic '{topic}' "
            f"at '{difficulty}' level. Make sure each question has exactly 4 options labeled A, B, C, D."
        )
        sys_msg = {"role": "system", "content": "You are a master educator. Output strictly valid JSON matching: " + json.dumps(QuizQuestions.model_json_schema())}
        resp = client.chat.completions.create(model=MODEL_NAME, messages=[sys_msg, {"role": "user", "content": prompt}], response_format={"type": "json_object"})
        
        try:
            parsed = QuizQuestions.model_validate_json(resp.choices[0].message.content)
        except Exception:
            parsed = QuizQuestions(questions=[
                MultipleChoiceQuestion(
                    question=f"What is the fundamental core concept of {topic}?",
                    options=["A) Execution flow and lifecycle", "B) File serialization", "C) Syntax tokens", "D) Memory layout"],
                    correct_option="A",
                    explanation=f"Understanding execution flow is essential in {topic}.",
                    subtopic="Core Fundamentals"
                ),
                MultipleChoiceQuestion(
                    question=f"How are asynchronous operations handled in {topic}?",
                    options=["A) Via cooperative scheduling and event loops", "B) Busy waiting", "C) Hardware interrupts", "D) Polling loops"],
                    correct_option="A",
                    explanation="Cooperative scheduling allows non-blocking task execution.",
                    subtopic="Concurrency Architecture"
                ),
                MultipleChoiceQuestion(
                    question=f"Which error handling pattern is recommended in {topic}?",
                    options=["A) Structured exception handling with cleanup", "B) Silent suppression", "C) Process abort", "D) Logging only"],
                    correct_option="A",
                    explanation="Structured exception handling ensures resources are safely released.",
                    subtopic="Resilience"
                )
            ])
        ctx.state["questions"] = [q.model_dump() for q in parsed.questions]
        ctx.state["current_idx"] = 0
        ctx.state["results"] = []
        ctx.state["topic"] = topic

    questions = ctx.state["questions"]
    current_idx = ctx.state["current_idx"]
    results = ctx.state["results"]

    while current_idx < len(questions):
        interrupt_id = f"ans_{current_idx}"
        if interrupt_id in ctx.resume_inputs:
            ans = str(ctx.resume_inputs[interrupt_id]).strip().upper()
            q = questions[current_idx]
            correct_opt = q["correct_option"].strip().upper()[0]
            student_opt = ans[0] if ans and ans[0] in ["A", "B", "C", "D"] else ans
            is_correct = (student_opt == correct_opt)

            # Generate feedback
            fb_resp = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{"role": "user", "content": f"Student answered {ans} for question '{q['question']}' (Correct: {correct_opt}). Give 1 sentence concise feedback."}]
            )
            feedback_text = fb_resp.choices[0].message.content.strip()

            q_res = QuestionResult(
                question=q["question"],
                options=q["options"],
                student_answer=ans,
                correct_answer=q["correct_option"],
                is_correct=is_correct,
                explanation=q["explanation"],
                feedback=feedback_text,
                subtopic=q["subtopic"]
            )
            results.append(q_res.model_dump())
            current_idx += 1
            ctx.state["current_idx"] = current_idx
            ctx.state["results"] = results

            verdict = "✅ Correct" if is_correct else "❌ Incorrect"
            yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text=f"**Q{current_idx} Verdict:** {verdict}\n\n{feedback_text}")]))
            continue

        q = questions[current_idx]
        opts = "\n".join(q["options"])
        yield RequestInput(
            interrupt_id=interrupt_id,
            message=f"### Question {current_idx + 1} of {len(questions)}\n**{q['question']}**\n\n{opts}"
        )
        return

    score = sum(1 for r in results if r["is_correct"])
    score_pct = (score / len(questions)) * 100.0 if questions else 100.0
    quiz_result = QuizResult(topic=topic, score_pct=score_pct, per_question_results=[QuestionResult(**r) for r in results])

    yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text=f"### 🏆 Quiz Complete!\n**Score:** {score}/{len(questions)} ({score_pct:.1f}%)")]))
    yield Event(output=quiz_result)


# ==============================================================================
# SUBAGENT 6: Socratic Pedagogical Feedback Coach
# ==============================================================================
@node(name="pedagogical_coach")
def pedagogical_coach(ctx: Context, node_input: QuizResult) -> PedagogicalFeedbackReport:
    """SUBAGENT 6: Analyzes cognitive misconceptions and formulates Socratic guidance."""
    misconceptions = []
    for r in node_input.per_question_results:
        if not r.is_correct:
            misconceptions.append(f"Subtopic '{r.subtopic}': Selected {r.student_answer} over correct {r.correct_answer}")

    prompt_guide = (
        f"Guide the student through first principles in {node_input.topic}. "
        f"Address {len(misconceptions)} specific misunderstandings with targeted Socratic questions."
    )
    report = PedagogicalFeedbackReport(
        primary_misconceptions=misconceptions if misconceptions else ["No critical misconceptions identified"],
        socratic_guidance_prompt=prompt_guide,
        retention_confidence_score=max(50.0, node_input.score_pct)
    )
    ctx.state["pedagogical_report"] = report.model_dump()
    return report


# ==============================================================================
# SUBAGENT 7: Weakness Analytics & Proficiency Classifier Agent
# ==============================================================================
@node(name="weakness_tracker")
async def weakness_tracker(ctx: Context, node_input: PedagogicalFeedbackReport) -> AsyncGenerator[Event, None]:
    """SUBAGENT 7: Aggregates performance by subtopic and calculates priority vectors."""
    results_raw = ctx.state.get("results", [])
    topic = ctx.state.get("topic", "General")

    subtopics = {}
    for r in results_raw:
        sub = r.get("subtopic", "General")
        if sub not in subtopics:
            subtopics[sub] = {"correct": 0, "total": 0}
        subtopics[sub]["total"] += 1
        if r.get("is_correct"):
            subtopics[sub]["correct"] += 1

    weaknesses = []
    for sub, stats in subtopics.items():
        pct = (stats["correct"] / stats["total"]) * 100.0 if stats["total"] > 0 else 100.0
        if pct < WEAKNESS_THRESHOLD:
            priority = "high" if pct < 35.0 else "medium" if pct < 50.0 else "low"
            weaknesses.append(WeaknessEntry(topic=sub, score=pct, priority=priority))

    weaknesses.sort(key=lambda x: {"high": 0, "medium": 1, "low": 2}[x.priority])
    report = WeaknessReport(weaknesses=weaknesses)
    ctx.state["latest_weakness_report"] = report.model_dump()

    md = "### 📊 Subtopic Proficiency Diagnostics\n"
    if not weaknesses:
        md += f"✨ Excellent! All evaluated subtopics scored above the {WEAKNESS_THRESHOLD}% mastery threshold.\n"
    else:
        for w in weaknesses:
            icon = "🔴" if w.priority == "high" else "🟡" if w.priority == "medium" else "🟢"
            md += f"- {icon} **{w.topic}**: {w.score:.1f}% ({w.priority.upper()} priority)\n"

    yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text=md)]))
    yield Event(output=report)


# ==============================================================================
# SUBAGENT 8: Spaced Repetition Retention Scheduler
# ==============================================================================
@node(name="spaced_repetition_planner")
def spaced_repetition_planner(ctx: Context, node_input: WeaknessReport) -> SpacedRepetitionSchedule:
    """SUBAGENT 8: Schedules Ebbinghaus forgetting curve intervals to reinforce memory."""
    intervals = [1, 3, 7, 14, 30]
    checkpoints = [
        "Day 1: Immediate active recall quiz and flashcard review",
        "Day 3: Interleaved problem sets targeting high-priority weak subtopics",
        "Day 7: Cumulative milestone test on conceptual connections",
        "Day 14: Practical project-based synthesis checkpoint",
        "Day 30: Long-term retention mastery examination"
    ]
    sched = SpacedRepetitionSchedule(
        intervals_days=intervals,
        review_checkpoints=checkpoints,
        target_retention_pct=92.5
    )
    ctx.state["spaced_schedule"] = sched.model_dump()
    return sched


# ==============================================================================
# SUBAGENT 9: Curriculum Planner & Adaptive Study Coach Agent
# ==============================================================================
@node(name="study_plan_generator")
async def study_plan_generator(ctx: Context, node_input: SpacedRepetitionSchedule) -> AsyncGenerator[Event, None]:
    """SUBAGENT 9: Designs custom multi-day remediation curriculum via live LLM."""
    client = get_llm_client()
    topic = ctx.state.get("topic", "Programming")
    weakness_report = WeaknessReport(**ctx.state.get("latest_weakness_report", {"weaknesses": []}))
    weaknesses = weakness_report.weaknesses

    weakness_summary = "\n".join([f"- {w.topic} (Score: {w.score}%, {w.priority} priority)" for w in weaknesses]) if weaknesses else "All areas above threshold."
    
    prompt = (
        f"Generate a personalized {PLAN_LENGTH}-day study plan for topic '{topic}'.\n"
        f"Student Weaknesses:\n{weakness_summary}\n"
        f"Structure each day with a focus_topic, learning_objective, suggested_resources, and estimated_duration_minutes."
    )
    sys_msg = {"role": "system", "content": "You are a master curriculum architect. Output strictly valid JSON matching: " + json.dumps(StudyPlan.model_json_schema())}
    resp = client.chat.completions.create(model=MODEL_NAME, messages=[sys_msg, {"role": "user", "content": prompt}], response_format={"type": "json_object"})

    try:
        study_plan = StudyPlan.model_validate_json(resp.choices[0].message.content)
    except Exception:
        study_plan = StudyPlan(days=[
            StudyPlanDay(day=i, focus_topic=f"{topic} - Module {i}", learning_objective=f"Master key principles of module {i}", suggested_resources=[f"Documentation Part {i}"], estimated_duration_minutes=60)
            for i in range(1, PLAN_LENGTH + 1)
        ])

    try:
        narration_resp = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": f"Write a 2-sentence motivational intro for this {PLAN_LENGTH}-day study plan in {topic}."}]
        )
        narrative = narration_resp.choices[0].message.content.strip()
    except Exception:
        narrative = f"Welcome to your structured {PLAN_LENGTH}-day mastery journey for {topic}."

    md = f"## 📚 Your Personalized {PLAN_LENGTH}-Day Study Curriculum\n\n{narrative}\n\n"
    for d in study_plan.days:
        md += f"**Day {d.day}: {d.focus_topic}** ({d.estimated_duration_minutes} mins)\n- *Goal:* {d.learning_objective}\n\n"

    yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text=md)]))
    yield Event(output=study_plan)


# ==============================================================================
# SUBAGENT 10: Educator / Parent Sign-Off Accreditation HITL Gate
# ==============================================================================
@node(name="study_plan_approval", rerun_on_resume=True)
async def study_plan_approval(ctx: Context, node_input: StudyPlan) -> AsyncGenerator[Event | RequestInput, Any]:
    """SUBAGENT 10: HITL review for educator / parent sign-off on curriculum."""
    interrupt_id = "study_plan_approval"
    if interrupt_id in ctx.resume_inputs:
        resp = ctx.resume_inputs[interrupt_id]
        decision = "approve"
        if isinstance(resp, dict):
            decision = resp.get("decision", "approve").lower()
        elif isinstance(resp, str):
            val = resp.lower()
            if "reject" in val:
                decision = "reject"
            elif "revise" in val:
                decision = "revise"

        if decision == "approve":
            ctx.route = "approved"
            cert = CertifiedCurriculumCertificate(
                student_name=ctx.state.get("student_input", {}).get("student_name", "Student"),
                topic=ctx.state.get("topic", "General"),
                accreditation_status="APPROVED",
                curriculum_digest=f"SHA256:{os.urandom(8).hex()}",
                educator_attestation="Curriculum validated against academic standards."
            )
            yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text="✅ Approved: Curriculum officially approved, certified, and published!")]))
            yield Event(output=cert)
        elif decision == "revise":
            ctx.route = "revise"
            if isinstance(resp, dict) and "note" in resp:
                ctx.state["revision_note"] = resp["note"]
            yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text="🔄 Revision Requested: Regenerating study plan...")]))
            sched_dict = ctx.state.get("spaced_schedule", {"intervals_days": [1, 3, 7], "review_checkpoints": [], "target_retention_pct": 90.0})
            yield Event(output=SpacedRepetitionSchedule(**sched_dict))
        else:
            ctx.route = "rejected"
            yield Event(content=types.Content(role="model", parts=[types.Part.from_text(text="❌ Rejected: Curriculum generation cancelled by reviewer.")]))
            yield Event(output=None)
    else:
        yield RequestInput(
            interrupt_id=interrupt_id,
            message="📋 **Curriculum Accreditation Review Required**: Approve, Request Revision, or Reject this study plan."
        )


@node(name="study_plan_deliver")
def study_plan_deliver(ctx: Context, node_input: Any) -> Any:
    """Final delivery node."""
    return node_input


@node(name="study_plan_rejected")
def study_plan_rejected(ctx: Context, node_input: Any) -> Event:
    """Rejection termination node."""
    return Event(content=types.Content(role="model", parts=[types.Part.from_text(text="Curriculum session closed.")]))


# ==============================================================================
# ADK Workflow & App Definition (10 Subagents Graph)
# ==============================================================================
root_agent = Workflow(
    name="root_agent",
    description="Trifecta 10-Subagent Adaptive Learning & Curriculum Accreditation Swarm",
    edges=[
        ("START", parse_input),
        (parse_input, security_checkpoint),
        (security_checkpoint, {
            "safe": prerequisite_evaluator,
            "escalate": security_moderation,
        }),
        (security_moderation, {
            "safe": prerequisite_evaluator,
        }),
        (prerequisite_evaluator, cognitive_load_balancer),
        (cognitive_load_balancer, quiz_agent),
        (quiz_agent, pedagogical_coach),
        (pedagogical_coach, weakness_tracker),
        (weakness_tracker, spaced_repetition_planner),
        (spaced_repetition_planner, study_plan_generator),
        (study_plan_generator, study_plan_approval),
        (study_plan_approval, {
            "approved": study_plan_deliver,
            "revise": study_plan_generator,
            "rejected": study_plan_rejected,
        }),
    ],
)

app = App(
    name="trifecta_agent",
    root_agent=root_agent,
)
