
import sqlite3
import streamlit as st

DB_PATH = "database/interviewgenie.db"


def get_interview_questions(interview_id):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT question_id, question_text, topic, difficulty
        FROM questions
        WHERE interview_id = ?
        ORDER BY question_id ASC
    """, (interview_id,))

    questions = cursor.fetchall()

    conn.close()

    return questions


def get_saved_answer(question_id):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT answer_text
        FROM answers
        WHERE question_id = ?
        ORDER BY answer_id DESC
        LIMIT 1
    """, (question_id,))

    result = cursor.fetchone()

    conn.close()

    return result[0] if result else ""


def save_answer(question_id, answer_text):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT answer_id
        FROM answers
        WHERE question_id = ?
        ORDER BY answer_id DESC
        LIMIT 1
    """, (question_id,))

    existing = cursor.fetchone()

    if existing:

        cursor.execute("""
            UPDATE answers
            SET answer_text = ?
            WHERE answer_id = ?
        """, (answer_text, existing[0]))

    else:

        cursor.execute("""
            INSERT INTO answers (
                question_id,
                answer_text
            )
            VALUES (?, ?)
        """, (question_id, answer_text))

    conn.commit()
    conn.close()


def show_interview_session(user):

    st.title("🎤 Mock Interview")

    interview_id = st.session_state.get(
        "active_interview_id"
    )

    if not interview_id:

        st.warning(
            "No active interview found. "
            "Please configure an interview first."
        )

        return

    # Verify interview belongs to logged-in user
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT job_role, question_count
        FROM interviews
        WHERE interview_id = ? AND user_id = ?
    """, (interview_id, user["user_id"]))

    interview = cursor.fetchone()

    conn.close()

    if not interview:

        st.error("Interview not found.")
        return

    job_role, question_count = interview

    questions = get_interview_questions(interview_id)

    if not questions:

        st.warning("No questions found for this interview.")
        return

    # Interview completed screen
    if st.session_state.get("interview_completed", False):

        st.success("🎉 Interview completed successfully!")

        st.subheader("Interview Summary")

        st.metric("Total Questions", len(questions))

        st.metric(
            "Answers Submitted",
            sum(
                1 for q in questions
                if get_saved_answer(q[0]).strip()
            )
        )

        st.info(
            "Your answers have been saved. "
            "AI evaluation will be available in the next module."
        )

        return

    # Current question
    index = st.session_state.get("question_index", 0)

    if index >= len(questions):
        st.session_state.interview_completed = True
        st.rerun()

    question = questions[index]

    question_id = question[0]
    question_text = question[1]
    topic = question[2]
    difficulty = question[3]

    st.write(f"**Job Role:** {job_role}")

    st.progress(
        (index + 1) / len(questions)
    )

    st.write(
        f"Question {index + 1} of {len(questions)}"
    )

    st.divider()

    st.subheader(question_text)

    col1, col2 = st.columns(2)

    with col1:
        st.caption(f"Topic: {topic or 'General'}")

    with col2:
        st.caption(f"Difficulty: {difficulty or 'Medium'}")

    st.divider()

    previous_answer = get_saved_answer(question_id)

    with st.form(
        key=f"answer_form_{question_id}"
    ):

        answer = st.text_area(
            "Your Answer",
            value=previous_answer,
            height=200,
            placeholder="Type your answer here..."
        )

        submitted = st.form_submit_button(
            "Submit Answer & Next Question"
            if index < len(questions) - 1
            else "Submit Answer & Finish Interview",
            use_container_width=True
        )

    if submitted:

        if not answer.strip():

            st.error("Please enter your answer before continuing.")

        else:

            save_answer(
                question_id,
                answer.strip()
            )

            if index < len(questions) - 1:

                st.session_state.question_index = index + 1

            else:

                st.session_state.interview_completed = True

            st.rerun()
