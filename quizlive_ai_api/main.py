from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import anthropic
import json
import os
from dotenv import load_dotenv

load_dotenv()

# ── App setup ──────────────────────────────────────────────────────────────────
app = FastAPI(
    title        = "QuizLive AI Question Generator",
    description  = "Give a topic → get AI-generated MCQ questions instantly",
    version      = "1.0.0",
    docs_url     = "/docs",
    redoc_url    = "/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins  = ["*"],
    allow_methods  = ["*"],
    allow_headers  = ["*"],
)

# ── Anthropic client ───────────────────────────────────────────────────────────
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
API_SECRET_KEY    = os.getenv("API_SECRET_KEY", "quizlive_ai_secret_2024")

if not ANTHROPIC_API_KEY:
    print("⚠️  WARNING: ANTHROPIC_API_KEY not set. AI features will not work.")

ai_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY) if ANTHROPIC_API_KEY else None


# ── Request / Response models ──────────────────────────────────────────────────
class QuestionRequest(BaseModel):
    topic:       str
    subject:     Optional[str] = "General"
    num_questions: Optional[int] = 5
    difficulty:  Optional[str] = "medium"   # easy | medium | hard
    grade_level: Optional[str] = "High School"
    language:    Optional[str] = "English"
    timer:       Optional[int] = 30         # seconds per question
    marks:       Optional[int] = 2          # marks per question


class MCQOption(BaseModel):
    A: str
    B: str
    C: str
    D: str


class GeneratedQuestion(BaseModel):
    question_number: int
    question:        str
    options:         MCQOption
    correct_answer:  str   # "A", "B", "C", or "D"
    explanation:     str
    timer:           int
    marks:           int
    difficulty:      str


class QuestionResponse(BaseModel):
    topic:       str
    subject:     str
    difficulty:  str
    grade_level: str
    total:       int
    questions:   list[GeneratedQuestion]


# ── Auth helper ────────────────────────────────────────────────────────────────
def verify_key(x_api_key: Optional[str] = None):
    """Simple API key check. Pass key in header: x-api-key"""
    if x_api_key != API_SECRET_KEY:
        raise HTTPException(
            status_code = 403,
            detail      = "Invalid API key. Pass your key in the x-api-key header."
        )


# ── Prompt builder ─────────────────────────────────────────────────────────────
def build_prompt(req: QuestionRequest) -> str:
    return f"""
You are an expert teacher creating MCQ exam questions.

Generate exactly {req.num_questions} multiple choice questions about:
  Topic:       {req.topic}
  Subject:     {req.subject}
  Difficulty:  {req.difficulty}
  Grade level: {req.grade_level}
  Language:    {req.language}

Rules:
- Each question must have exactly 4 options: A, B, C, D
- Only ONE option is correct
- Options must be clearly distinct, no trick questions
- Include a brief one-sentence explanation for the correct answer
- Difficulty levels:
    easy   = recall-based factual questions
    medium = understanding and application
    hard   = analysis, inference, and reasoning

Return ONLY a valid JSON array, no extra text, no markdown, no code fences.
Format:

[
  {{
    "question": "Question text here?",
    "options": {{
      "A": "First option",
      "B": "Second option",
      "C": "Third option",
      "D": "Fourth option"
    }},
    "correct_answer": "B",
    "explanation": "One sentence explaining why B is correct."
  }},
  ...
]
""".strip()


# ── Routes ─────────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {
        "service": "QuizLive AI Question Generator",
        "version": "1.0.0",
        "status":  "running",
        "docs":    "/docs",
        "endpoints": {
            "generate":        "POST /generate",
            "generate_quick":  "POST /generate/quick",
            "health":          "GET  /health",
        }
    }


@app.get("/health")
def health():
    return {
        "status":    "ok",
        "ai_ready":  ai_client is not None,
        "model":     "claude-3-haiku-20240307",
    }


@app.post("/generate", response_model=QuestionResponse)
def generate_questions(
    req:       QuestionRequest,
    x_api_key: Optional[str] = Header(default=None),
):
    """
    Generate AI-powered MCQ questions from a topic.

    **Headers required:**
    - `x-api-key`: your API secret key

    **Body example:**
    ```json
    {
      "topic": "Photosynthesis",
      "subject": "Biology",
      "num_questions": 5,
      "difficulty": "medium",
      "grade_level": "High School",
      "language": "English",
      "timer": 30,
      "marks": 2
    }
    ```
    """
    verify_key(x_api_key)

    if not ai_client:
        raise HTTPException(
            status_code = 503,
            detail      = "AI service unavailable: ANTHROPIC_API_KEY not configured on the server."
        )

    # Validate inputs
    req.num_questions = max(1, min(req.num_questions, 20))
    if req.difficulty not in ("easy", "medium", "hard"):
        req.difficulty = "medium"

    # Call Claude AI
    try:
        message = ai_client.messages.create(
            model      = "claude-3-haiku-20240307",
            max_tokens = 4096,
            messages   = [
                {"role": "user", "content": build_prompt(req)}
            ],
        )
        raw = message.content[0].text.strip()
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AI service error: {str(e)}")

    # Parse JSON response
    try:
        # Strip markdown fences if model adds them despite instructions
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        data = json.loads(raw.strip())
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code = 500,
            detail      = f"AI returned invalid JSON: {str(e)}. Raw: {raw[:300]}"
        )

    # Build structured response
    questions = []
    for i, q in enumerate(data):
        try:
            questions.append(GeneratedQuestion(
                question_number = i + 1,
                question        = q["question"],
                options         = MCQOption(**q["options"]),
                correct_answer  = q["correct_answer"].upper(),
                explanation     = q.get("explanation", ""),
                timer           = req.timer,
                marks           = req.marks,
                difficulty      = req.difficulty,
            ))
        except Exception:
            continue  # skip malformed questions

    if not questions:
        raise HTTPException(status_code=500, detail="AI could not generate valid questions for this topic.")

    return QuestionResponse(
        topic       = req.topic,
        subject     = req.subject,
        difficulty  = req.difficulty,
        grade_level = req.grade_level,
        total       = len(questions),
        questions   = questions,
    )


@app.post("/generate/quick")
def generate_quick(
    topic:         str,
    num_questions: int = 5,
    difficulty:    str = "medium",
    x_api_key:     Optional[str] = Header(default=None),
):
    """
    Quick endpoint — just pass topic as a query parameter.

    Example:
    `POST /generate/quick?topic=Newton's Laws&num_questions=3&difficulty=easy`
    """
    req = QuestionRequest(
        topic         = topic,
        num_questions = num_questions,
        difficulty    = difficulty,
    )
    return generate_questions(req, x_api_key)


@app.get("/topics/suggestions")
def topic_suggestions():
    """Returns sample topics you can test with."""
    return {
        "biology":    ["Photosynthesis", "Cell Division", "DNA Structure", "Human Digestive System"],
        "physics":    ["Newton's Laws", "Ohm's Law", "Light Refraction", "Thermodynamics"],
        "chemistry":  ["Periodic Table", "Chemical Bonding", "Acid and Bases", "Organic Chemistry"],
        "math":       ["Quadratic Equations", "Probability", "Trigonometry", "Set Theory"],
        "history":    ["World War II", "Indian Independence", "French Revolution", "Mughal Empire"],
        "geography":  ["Indian Rivers", "Climate Zones", "Solar System", "World Capitals"],
        "computers":  ["Binary Numbers", "Data Structures", "Python Basics", "Internet Protocols"],
    }
