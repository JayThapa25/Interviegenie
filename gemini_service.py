
import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types


# =====================================
# 1. LOAD API KEY
# =====================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("Gemini API key not found. Check .env file.")


# =====================================
# 2. INITIALIZE GEMINI
# =====================================

client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"


# =====================================
# 3. TEST CONNECTION
# =====================================

def test_gemini():

    response = client.models.generate_content(
        model=MODEL,
        contents="Reply with: InterviewGenie AI connection successful!"
    )

    return response.text


# =====================================
# 4. GENERATE QUESTIONS
# =====================================

def generate_questions(
    job_role,
    experience,
    skills,
    difficulty,
    question_count
):

    prompt = f"""
    You are a professional technical interviewer.

    Generate exactly {question_count} interview questions.

    Job Role: {job_role}
    Experience: {experience}
    Skills: {skills}
    Difficulty: {difficulty}

    Requirements:
    - Questions must match the job role.
    - Focus on selected skills.
    - Match the candidate's experience.
    - Avoid duplicate questions.
    - Include conceptual and practical questions.

    Return a JSON array with these fields:
    question, topic, difficulty.
    """

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.7
        )
    )

    questions = json.loads(response.text)

    if not isinstance(questions, list):
        raise ValueError("Invalid question response.")

    if len(questions) != question_count:
        raise ValueError(
            f"Expected {question_count} questions, "
            f"received {len(questions)}."
        )

    for item in questions:

        if not all(
            key in item
            for key in ["question", "topic", "difficulty"]
        ):
            raise ValueError("Invalid question structure.")

    return questions


# =====================================
# 5. EVALUATE ANSWER
# =====================================

def evaluate_answer(
    question,
    answer,
    job_role,
    difficulty
):

    prompt = f"""
    You are an experienced technical interviewer.

    Evaluate the candidate's answer objectively.

    Job Role: {job_role}
    Difficulty: {difficulty}

    Interview Question:
    {question}

    Candidate's Answer:
    {answer}

    Evaluate based on:
    1. Technical correctness.
    2. Relevance.
    3. Clarity.
    4. Completeness.

    Important:
    - Give a score between 0 and 10.
    - Do not give full marks for vague answers.
    - Do not penalize reasonable alternative explanations.
    - Explain what was correct and what was missing.
    - Give practical suggestions for improvement.

    Return ONLY valid JSON in this format:

    {{
        "score": 8,
        "feedback": "Your explanation was clear...",
        "strengths": "Good understanding of the concept.",
        "weaknesses": "An example was missing.",
        "suggestions": "Include a practical code example."
    }}
    """

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.3
        )
    )

    result = json.loads(response.text)

    required_fields = [
        "score",
        "feedback",
        "strengths",
        "weaknesses",
        "suggestions"
    ]

    if not isinstance(result, dict):
        raise ValueError("Invalid evaluation response.")

    if not all(field in result for field in required_fields):
        raise ValueError("Missing evaluation fields.")

    score = result["score"]

    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise ValueError("Invalid evaluation score.")

    if not 0 <= score <= 10:
        raise ValueError("Score must be between 0 and 10.")

    for field in required_fields[1:]:
        if not isinstance(result[field], str) or not result[field].strip():
            raise ValueError(f"Invalid {field}.")

    result["score"] = round(score, 1)

    return result
