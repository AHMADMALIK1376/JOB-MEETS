import streamlit as st

from src.ui.components import show_header, show_error
from src.memory import cv_store


def show_results_page():
    show_header()
    show_error()

    results = st.session_state.get("results", [])

    col1, col2 = st.columns([3, 1])
    with col1:
        st.subheader(f"Found {len(results)} tailored opportunit" + ("y" if len(results) == 1 else "ies"))
    with col2:
        if st.button("↺ Start over", use_container_width=True):
            cv_store.clear_cv()
            st.session_state.cv_data = None
            st.session_state.results = []
            st.session_state.last_file = None
            st.session_state.error = None
            st.session_state.stage = "upload"
            st.rerun()

    if not results:
        st.warning("No results to show. Head back and try again.")
        return

    for idx, r in enumerate(results):
        with st.container():
            st.subheader(r.get("job_title", "Untitled role"))
            st.write(
                f"**{r.get('company', '—')}**  ·  "
                f"{r.get('location', '—')}  ·  "
                f"{r.get('salary', 'Not specified')}"
            )

            url = r.get("job_url", "")
            if url:
                st.link_button("Open job posting ↗", url)

            with st.expander("View / edit cover letter"):
                st.text_area(
                    "Cover letter",
                    value=r.get("cover_letter", ""),
                    height=320,
                    key=f"cover_letter_{idx}",
                )
                st.caption("Copy-ready version (use the copy icon in the corner):")
                st.code(st.session_state[f"cover_letter_{idx}"], language=None)

            st.divider()

    st.caption("Built with Streamlit · Claude (Anthropic) · Adzuna Jobs API")
