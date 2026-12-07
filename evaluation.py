
import sqlite3

from gemini_service import evaluate_answer

DB_PATH = "database/interviewgenie.db"


def evaluate_interview(interview_id, user_id):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Verify interview ownership
    cursor.execute("""
        SELECT job_role, difficulty
        FROM interviews
        WHERE interview_id = ? AND user_id = ?
    """, (interview_id, user_id))

    interview = cursor.fetchone()

    if not interview:
        conn.close()
        raise ValueError("Interview not found.")

    job_role, difficulty = interview

    # Retrieve submitted answers
    cursor.execute("""
        SELECT
            q.question_id,
            q.question_text,
            a.answer_id,
            a.answer_text
        FROM questions q
        JOIN answers a
            ON q.question_id = a.question_id
        WHERE q.interview_id = ?
        ORDER BY q.question_id
    """, (interview_id,))

    answers = cursor.fetchall()

    if not answers:
        conn.close()
        raise ValueError("No submitted answers found.")

    results = []

    try:

        for question_id, question, answer_id, answer_text in answers:

            # Check if already evaluated
            cursor.execute("""
                SELECT evaluation_id
                FROM evaluations
                WHERE answer_id = ?
            """, (answer_id,))

            existing = cursor.fetchone()

            if existing:
                continue

            # Ask Gemini to evaluate
            evaluation = evaluate_answer(
                question,
                answer_text,
                job_role,
                difficulty
            )

            # Store evaluation
            cursor.execute("""
                INSERT INTO evaluations (
                    answer_id,
                    score,
                    feedback,
                    strengths,
                    weaknesses,
                    suggestions
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                answer_id,
                evaluation["score"],
                evaluation["feedback"],
                evaluation["strengths"],
                evaluation["weaknesses"],
                evaluation["suggestions"]
            ))

            conn.commit()

            results.append({
                "question_id": question_id,
                "question": question,
                "answer": answer_text,
                **evaluation
            })

        return results

    finally:
        conn.close()


def get_interview_results(interview_id, user_id):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            q.question_text,
            a.answer_text,
            e.score,
            e.feedback,
            e.strengths,
            e.weaknesses,
            e.suggestions
        FROM interviews i
        JOIN questions q
            ON i.interview_id = q.interview_id
        JOIN answers a
            ON q.question_id = a.question_id
        JOIN evaluations e
            ON a.answer_id = e.answer_id
        WHERE i.interview_id = ?
        AND i.user_id = ?
        ORDER BY q.question_id
    """, (interview_id, user_id))

    results = cursor.fetchall()

    conn.close()

    return results
