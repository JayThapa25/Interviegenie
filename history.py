
import sqlite3
import streamlit as st

DB_PATH = "database/interviewgenie.db"


def get_interview_history(user_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            i.interview_id,
            i.job_role,
            i.experience,
            i.created_at,
            i.difficulty,
            i.question_count,
            COUNT(DISTINCT q.question_id),
            COUNT(DISTINCT e.evaluation_id),
            AVG(e.score)
        FROM interviews i
        LEFT JOIN questions q
            ON i.interview_id = q.interview_id
        LEFT JOIN answers a
            ON q.question_id = a.question_id
        LEFT JOIN evaluations e
            ON a.answer_id = e.answer_id
        WHERE i.user_id = ?
        GROUP BY i.interview_id
        ORDER BY i.created_at DESC
    """, (user_id,))

    records = cursor.fetchall()
    conn.close()

    return records


def get_history_details(interview_id):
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
        FROM questions q
        LEFT JOIN answers a
            ON q.question_id = a.question_id
        LEFT JOIN evaluations e
            ON a.answer_id = e.answer_id
        WHERE q.interview_id = ?
        ORDER BY q.question_id
    """, (interview_id,))

    details = cursor.fetchall()
    conn.close()

    return details


def show_history(user):
    st.title("📚 Interview History")
    st.write("View your previous mock interviews and performance.")

    records = get_interview_history(user["user_id"])

    if not records:
        st.info("You haven't completed any interviews yet.")
        return

    st.metric("Total Interviews", len(records))
    st.divider()

    for record in records:
        (
            interview_id,
            job_role,
            experience,
            created_at,
            difficulty,
            question_count,
            total_questions,
            evaluated_count,
            average_score
        ) = record

        score_text = (
            f"{average_score:.1f}/10"
            if average_score is not None
            else "Not evaluated"
        )

        with st.expander(
            f"{job_role} | {created_at} | Score: {score_text}"
        ):
            col1, col2, col3 = st.columns(3)

            col1.metric("Difficulty", difficulty or "N/A")
            col2.metric("Questions", total_questions)
            col3.metric("Average Score", score_text)

            st.write("**Experience:**", experience or "N/A")
            st.write("**Questions evaluated:**", evaluated_count)

            details = get_history_details(interview_id)

            for index, detail in enumerate(details, start=1):
                (
                    question,
                    answer,
                    score,
                    feedback,
                    strengths,
                    weaknesses,
                    suggestions
                ) = detail

                st.markdown(f"### Question {index}")
                st.write("**Question:**", question)
                st.write("**Your Answer:**", answer or "Not answered")
                st.write(
                    "**Score:**",
                    f"{score}/10" if score is not None else "Not evaluated"
                )

                if score is not None:
                    st.write("**Feedback:**", feedback)
                    st.write("**Strengths:**", strengths)
                    st.write("**Weaknesses:**", weaknesses)
                    st.write("**Suggestions:**", suggestions)

                st.divider()
