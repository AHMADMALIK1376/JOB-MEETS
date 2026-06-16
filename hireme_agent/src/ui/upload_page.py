import streamlit as st

from src.ui.components import show_header, show_error, show_cv_summary
from src.parsers import ingest_cv
from src.agents import run_agent
from src.memory import cv_store


def show_upload_page():
    show_header()
    show_error()

    uploaded = st.file_uploader("Upload your CV", type=["pdf", "docx"])

    # Only re-parse when a genuinely new file is uploaded.
    if uploaded is not None and uploaded.name != st.session_state.get("last_file"):
        with st.spinner("Reading and parsing your CV..."):
            try:
                cv = ingest_cv(uploaded)
                st.session_state.cv_data = cv
                st.session_state.last_file = uploaded.name
                st.session_state.error = None
            except Exception as e:  # noqa: BLE001 - surface any parse error to the user
                st.session_state.error = f"Could not parse that CV: {e}"
                st.session_state.last_file = None
                st.rerun()

    if cv_store.is_cv_loaded():
        show_cv_summary(st.session_state.cv_data)

    col1, col2 = st.columns(2)
    with col1:
        location = st.text_input(
            "Job location", value=st.session_state.get("location", "")
        )
        st.session_state.location = location
    with col2:
        options = [3, 5, 10]
        current = st.session_state.get("count", 3)
        count = st.selectbox(
            "Number of jobs",
            options=options,
            index=options.index(current) if current in options else 0,
        )
        st.session_state.count = count

    cv_loaded = cv_store.is_cv_loaded()
    location_ok = bool(st.session_state.location.strip())
    disabled = not (cv_loaded and location_ok)

    if st.button(
        "🔍 Find jobs & write cover letters",
        type="primary",
        use_container_width=True,
        disabled=disabled,
    ):
        with st.spinner(
            "Searching for jobs and writing your cover letters... "
            "this usually takes 30–60 seconds."
        ):
            try:
                results = run_agent(st.session_state.location, st.session_state.count)
                st.session_state.results = results
                st.session_state.stage = "results"
                st.session_state.error = None
                st.rerun()
            except Exception as e:  # noqa: BLE001 - surface any agent error
                st.session_state.error = f"Something went wrong: {e}"
                st.rerun()

    if disabled:
        missing = []
        if not cv_loaded:
            missing.append("upload a CV")
        if not location_ok:
            missing.append("enter a job location")
        st.caption("To continue, please " + " and ".join(missing) + ".")
