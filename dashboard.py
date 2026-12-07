
import sqlite3
import streamlit as st

DB_PATH = "database/interviewgenie.db"


def get_dashboard_stats(user_id):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Count completed interviews
    cursor.execute("""
        SELECT COUNT(DISTINCT i.interview_id)
        FROM interviews i
        WHERE i.user_id = ?
        AND EXISTS (
            SELECT 1
            FROM questions q
            JOIN answers a ON q.question_id = a.question_id
            JOIN evaluations e ON a.answer_id = e.answer_id
            WHERE q.interview_id = i.interview_id
        )
    """, (user_id,))

    total_interviews = cursor.fetchone()[0]

    # Calculate average score
    cursor.execute("""
        SELECT AVG(e.score)
        FROM evaluations e
        JOIN answers a ON e.answer_id = a.answer_id
        JOIN questions q ON a.question_id = q.question_id
        JOIN interviews i ON q.interview_id = i.interview_id
        WHERE i.user_id = ?
    """, (user_id,))

    average_score = cursor.fetchone()[0]

    conn.close()

    return total_interviews, average_score


def get_recent_interviews(user_id):

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            i.interview_id,
            i.job_role,
            i.experience,
            i.created_at,
            ROUND(AVG(e.score), 1)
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
        LIMIT 5
    """, (user_id,))

    interviews = cursor.fetchall()

    conn.close()

    return interviews


def show_dashboard(user):

    st.title("📊 Dashboard")

    st.write(f"Welcome back, **{user['name']}**!")

    total, average = get_dashboard_stats(user["user_id"])

    # Dashboard metrics
    col1, col2 = st.columns(2)

    with col1:
        st.metric("Completed Interviews", total)

    with col2:
        score = f"{average:.1f}/10" if average is not None else "N/A"
        st.metric("Average Score", score)

    st.divider()

    # Start interview section
    st.subheader("🚀 Ready for your next interview?")

    st.write(
        "Practice your interview skills and receive "
        "personalized AI feedback."
    )

    if st.button("Start New Interview", use_container_width=True):
        st.session_state.page = "interview_setup"
        st.rerun()

    st.divider()

    # Recent interview history
    st.subheader("📋 Recent Interview History")

    interviews = get_recent_interviews(user["user_id"])

    if interviews:

        for interview in interviews:

            interview_id, role, experience, date, score = interview

            with st.expander(f"{role} - Interview #{interview_id}"):

                st.write("**Experience:**", experience or "Not specified")
                st.write("**Date:**", date)

                if score is not None:
                    st.write("**Score:**", f"{score}/10")
                else:
                    st.write("**Score:** Not evaluated yet")

    else:

        st.info(
            "You haven't completed any interviews yet. "
            "Start your first mock interview!"
        )
