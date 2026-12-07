
import sqlite3
import html
import streamlit as st

DB_PATH = "database/interviewgenie.db"


# ---------------- DATABASE FUNCTIONS ----------------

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

    # Count evaluated answers
    cursor.execute("""
        SELECT COUNT(e.evaluation_id)
        FROM evaluations e
        JOIN answers a ON e.answer_id = a.answer_id
        JOIN questions q ON a.question_id = q.question_id
        JOIN interviews i ON q.interview_id = i.interview_id
        WHERE i.user_id = ?
    """, (user_id,))

    evaluated_answers = cursor.fetchone()[0]

    conn.close()

    return total_interviews, average_score, evaluated_answers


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


# ---------------- DASHBOARD UI ----------------

def show_dashboard(user):

    # Custom styling
    st.markdown("""
        <style>
        .dashboard-welcome {
            padding: 28px 30px;
            border-radius: 16px;
            background: linear-gradient(115deg, #24164b, #432477, #58349b);
            border: 1px solid #6847a8;
            margin-bottom: 25px;
        }

        .dashboard-welcome h2 {
            color: white;
            margin: 0 0 8px 0;
            font-size: 27px;
        }

        .dashboard-welcome p {
            color: #ded3f7;
            margin: 0;
            font-size: 14px;
        }

        .metric-card {
            background: #191923;
            border: 1px solid #343444;
            border-radius: 14px;
            padding: 20px;
            min-height: 125px;
        }

        .metric-label {
            color: #aaaabd;
            font-size: 13px;
            margin-bottom: 12px;
        }

        .metric-value {
            color: #ffffff;
            font-size: 29px;
            font-weight: 700;
        }

        .metric-icon {
            font-size: 20px;
            margin-bottom: 10px;
        }

        .section-heading {
            font-size: 21px;
            font-weight: 650;
            margin-top: 25px;
            margin-bottom: 5px;
        }

        .section-description {
            color: #a5a5b5;
            font-size: 13px;
            margin-bottom: 15px;
        }

        .interview-role {
            font-size: 16px;
            font-weight: 650;
            color: #ffffff;
        }

        .interview-detail {
            font-size: 12px;
            color: #a5a5b5;
            margin-top: 5px;
        }

        .interview-score {
            color: #c5a4ff;
            font-size: 21px;
            font-weight: 700;
            text-align: right;
        }

        .interview-status {
            color: #9e9eae;
            font-size: 12px;
            text-align: right;
        }
        </style>
    """, unsafe_allow_html=True)

    # Welcome banner
    safe_name = html.escape(str(user.get("name", "User")))

    st.markdown(f"""
        <div class="dashboard-welcome">
            <h2>Welcome back, {safe_name} 👋</h2>
            <p>Ready to improve your interview skills?
            Track your progress and practice with your AI interview coach.</p>
        </div>
    """, unsafe_allow_html=True)

    # Fetch statistics
    total, average, evaluated = get_dashboard_stats(user["user_id"])

    score = f"{average:.1f}/10" if average is not None else "N/A"

    # Statistics cards
    col1, col2, col3 = st.columns(3)

    metrics = [
        (col1, "🎯", "Completed Interviews", str(total)),
        (col2, "⭐", "Average Score", score),
        (col3, "📝", "Questions Evaluated", str(evaluated))
    ]

    for column, icon, label, value in metrics:
        with column:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-icon">{icon}</div>
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                </div>
            """, unsafe_allow_html=True)

    st.write("")

    # Start interview section
    st.markdown(
        '<div class="section-heading">🚀 Ready for your next challenge?</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Prepare for your dream job with personalized AI-powered mock interviews.'
        '</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns([2, 1])

    with col1:
        if st.button(
            "＋  Start New Interview",
            use_container_width=True,
            type="primary"
        ):
            st.session_state.page = "interview_setup"
            st.rerun()

    with col2:
        st.caption("Practice. Improve. Succeed.")

    st.divider()

    # Recent interviews
    st.markdown(
        '<div class="section-heading">📋 Recent Interviews</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Your latest mock interview sessions and performance.'
        '</div>',
        unsafe_allow_html=True
    )

    interviews = get_recent_interviews(user["user_id"])

    if interviews:

        for interview in interviews:

            interview_id, role, experience, date, score = interview

            safe_role = html.escape(str(role or "General Interview"))
            safe_experience = html.escape(str(experience or "Not specified"))
            safe_date = html.escape(str(date or "Date unavailable"))

            with st.container(border=True):

                left, right = st.columns([3, 1])

                with left:
                    st.markdown(
                        f'<div class="interview-role">{safe_role}</div>',
                        unsafe_allow_html=True
                    )

                    st.markdown(
                        f'<div class="interview-detail">'
                        f'Interview #{interview_id} &nbsp; • &nbsp; '
                        f'{safe_experience} experience'
                        f'</div>',
                        unsafe_allow_html=True
                    )

                    st.caption(f"📅 {safe_date}")

                with right:

                    if score is not None:
                        st.markdown(
                            f'<div class="interview-score">{score}/10</div>',
                            unsafe_allow_html=True
                        )
                        st.markdown(
                            '<div class="interview-status">Evaluated</div>',
                            unsafe_allow_html=True
                        )
                    else:
                        st.markdown(
                            '<div class="interview-status">'
                            '⏳ Pending evaluation'
                            '</div>',
                            unsafe_allow_html=True
                        )

    else:

        st.info(
            "You haven't completed any interviews yet. "
            "Start your first mock interview to see your progress here!"
        )
