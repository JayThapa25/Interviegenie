
import sqlite3
import streamlit as st

from gemini_service import generate_questions

DB_PATH = "database/interviewgenie.db"


def save_interview(
    user_id,
    job_role,
    experience,
    skills,
    difficulty,
    question_count
):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO interviews (
            user_id,
            job_role,
            experience,
            skills,
            difficulty,
            question_count
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        job_role,
        experience,
        skills,
        difficulty,
        question_count
    ))

    interview_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return interview_id


def generate_and_save_questions(interview_id):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT job_role, experience, skills,
               difficulty, question_count
        FROM interviews
        WHERE interview_id = ?
    """, (interview_id,))

    config = cursor.fetchone()

    if not config:
        conn.close()
        raise ValueError("Interview configuration not found.")

    job_role, experience, skills, difficulty, question_count = config

    # Generate questions using Gemini
    questions = generate_questions(
        job_role,
        experience,
        skills,
        difficulty,
        question_count
    )

    # Remove old questions and answers if regenerating
    cursor.execute("""
        DELETE FROM answers
        WHERE question_id IN (
            SELECT question_id FROM questions
            WHERE interview_id = ?
        )
    """, (interview_id,))

    cursor.execute("""
        DELETE FROM questions
        WHERE interview_id = ?
    """, (interview_id,))

    # Save generated questions
    for item in questions:

        cursor.execute("""
            INSERT INTO questions (
                interview_id,
                question_text,
                topic,
                difficulty
            )
            VALUES (?, ?, ?, ?)
        """, (
            interview_id,
            item["question"],
            item["topic"],
            item["difficulty"]
        ))

    conn.commit()
    conn.close()

    return len(questions)


def show_interview_setup(user):

    st.title("🎤 Interview Configuration")

    st.write(
        "Configure your mock interview before getting started."
    )

    with st.form("interview_setup_form"):

        job_role = st.selectbox(
            "Select Job Role",
            [
                "Python Developer",
                "Data Analyst",
                "Data Scientist",
                "Machine Learning Engineer",
                "Java Developer",
                "Web Developer",
                "Software Engineer"
            ]
        )

        experience = st.selectbox(
            "Experience Level",
            [
                "Fresher",
                "0–2 Years",
                "2–5 Years",
                "5+ Years"
            ]
        )

        skills = st.multiselect(
            "Select Your Skills",
            [
                "Python",
                "SQL",
                "Java",
                "C++",
                "Machine Learning",
                "Deep Learning",
                "Data Analysis",
                "Statistics",
                "HTML/CSS",
                "JavaScript"
            ],
            default=["Python", "SQL"]
        )

        difficulty = st.select_slider(
            "Interview Difficulty",
            options=["Easy", "Medium", "Hard"],
            value="Medium"
        )

        question_count = st.radio(
            "Number of Questions",
            [5, 10, 15],
            horizontal=True
        )

        submitted = st.form_submit_button(
            "Save Configuration",
            use_container_width=True
        )

    if submitted:

        if not skills:
            st.error("Please select at least one skill.")

        else:

            interview_id = save_interview(
                user["user_id"],
                job_role,
                experience,
                ", ".join(skills),
                difficulty,
                question_count
            )

            st.session_state.current_interview_id = interview_id
            st.session_state.active_interview_id = None
            st.session_state.configuration_saved = True

            st.success("Interview configuration saved!")

    # Generate questions after configuration is saved
    if st.session_state.get("configuration_saved", False):

        st.divider()

        st.subheader("Your Interview Configuration")

        st.write(
            "Interview ID:",
            st.session_state.current_interview_id
        )

        if st.button(
            "🚀 Generate Questions & Start Interview",
            use_container_width=True
        ):

            with st.spinner("Gemini is preparing your interview questions..."):

                try:

                    interview_id = st.session_state.current_interview_id

                    total = generate_and_save_questions(interview_id)

                    st.session_state.active_interview_id = interview_id
                    st.session_state.question_index = 0
                    st.session_state.interview_completed = False

                    st.success(
                        f"{total} interview questions generated successfully!"
                    )

                    st.info(
                        "Now select 'Interview Session' from the sidebar "
                        "to start answering."
                    )

                except Exception as e:

                    st.error(f"Question generation failed: {e}")
