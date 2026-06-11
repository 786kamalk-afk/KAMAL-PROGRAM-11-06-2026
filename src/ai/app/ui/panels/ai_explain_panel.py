import streamlit as st

def ai_explain_panel(orchestrator):
    st.subheader("🧠 AI Explanation")

    decision = orchestrator.get_latest_decision()
    explanation = orchestrator.get_latest_explanation()

    st.markdown(f"**Decision:** `{decision}`")
    st.text_area(
        "Why AI decided this",
        explanation or "No explanation yet",
        height=180
    )
