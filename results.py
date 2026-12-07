
import streamlit as st
from evaluation import evaluate_interview, get_interview_results


def show_results(user):
    st.title("Interview Results")
    st.write("Review your AI-generated interview evaluation.")

    interview_id = st.session_state.get("active_interview_id")

    if not interview_id:
        st.info("Complete an interview first to view its results.")
        return

    if st.button("Evaluate My Answers"):
        try:
            with st.spinner("AI is evaluating your answers..."):
                evaluate_interview(interview_id, user["user_id"])

            st.success("Evaluation completed!")
        except Exception as e:
            st.error(f"Evaluation failed: {e}")

    try:
        results = get_interview_results(
            interview_id,
            user["user_id"]
        )

        if not results:
            st.info("No evaluation results available yet.")
            return

        scores = [row[2] for row in results if row[2] is not None]

        if not scores:
            st.info("Click 'Evaluate My Answers' to generate your results.")
            return

        average_score = sum(scores) / len(scores)

        col1, col2 = st.columns(2)

        col1.metric("Average Score", f"{average_score:.1f}/10")
        col2.metric("Questions Evaluated", len(scores))

        st.divider()

        for index, row in enumerate(results, start=1):
            question, answer, score, feedback, strengths, weaknesses, suggestions = row

            with st.expander(f"Question {index} — Score: {score if score is not None else 'Not evaluated'}/10"):
                st.markdown("**Question:**")
                st.write(question)

                st.markdown("**Your Answer:**")
                st.write(answer if answer else "No answer submitted.")

                st.markdown("**AI Feedback:**")
                st.write(feedback or "Not available")

                st.markdown("**Strengths:**")
                st.write(strengths or "Not available")

                st.markdown("**Weaknesses:**")
                st.write(weaknesses or "Not available")

                st.markdown("**Suggestions for Improvement:**")
                st.write(suggestions or "Not available")

    except Exception as e:
        st.error(f"Could not load results: {e}")
