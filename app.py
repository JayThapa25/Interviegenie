
import streamlit as st

from auth import register_user, login_user
from dashboard import show_dashboard
from interview_setup import show_interview_setup
from interview_session import show_interview_session
from results import show_results
from history import show_history


st.set_page_config(
    page_title="InterviewGenie",
    page_icon="🎯",
    layout="wide"
)

# Custom styling
st.markdown("""
<style>
    .stApp {
        background-color: #10121a;
    }

    [data-testid="stSidebar"] {
        background-color: #191c27;
    }

    h1, h2, h3 {
        color: #f1f3f9;
    }

    p, label {
        color: #d1d5e0;
    }

    .stButton > button {
        background-color: #6558e8;
        color: white;
        border-radius: 10px;
        border: none;
        padding: 10px 22px;
        font-weight: 600;
    }

    .stButton > button:hover {
        background-color: #5145c8;
        color: white;
        border: none;
    }

    [data-testid="stMetric"] {
        background-color: #1b2030;
        padding: 18px;
        border-radius: 12px;
    }

    [data-testid="stExpander"] {
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


if "user" not in st.session_state:
    st.session_state.user = None


if st.session_state.user is None:

    st.title("🎯 InterviewGenie")
    st.subheader("Your Personal AI Interview Coach")

    st.write(
        "Practice job interviews, improve your answers "
        "and receive personalized AI feedback."
    )

    st.divider()

    option = st.radio(
        "Choose an option",
        ["Login", "Register"],
        horizontal=True
    )

    if option == "Register":

        st.subheader("Create Your Account")

        name = st.text_input("Full Name")
        email = st.text_input("Email")
        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Register", use_container_width=True):

            if name and email and password:

                success, message = register_user(
                    name, email, password
                )

                if success:
                    st.success(message)
                else:
                    st.error(message)

            else:
                st.warning("Please fill in all fields.")

    else:

        st.subheader("Welcome Back")

        email = st.text_input("Email")
        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Login", use_container_width=True):

            user = login_user(email, password)

            if user:
                st.session_state.user = user
                st.rerun()
            else:
                st.error("Invalid email or password.")


else:

    user = st.session_state.user

    st.sidebar.title("🎯 InterviewGenie")
    st.sidebar.caption("AI-Powered Interview Preparation")
    st.sidebar.divider()

    st.sidebar.write(f"Welcome, **{user['name']}**")

    page = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "Start Interview",
            "Interview Session",
            "Interview Results",
            "Interview History"
        ]
    )

    st.sidebar.divider()

    if st.sidebar.button("Logout", use_container_width=True):

        st.session_state.user = None
        st.session_state.active_interview_id = None
        st.rerun()

    if page == "Dashboard":
        show_dashboard(user)

    elif page == "Start Interview":
        show_interview_setup(user)

    elif page == "Interview Session":
        show_interview_session(user)

    elif page == "Interview Results":
        show_results(user)

    elif page == "Interview History":
        show_history(user)
