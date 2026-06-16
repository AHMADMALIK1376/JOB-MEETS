import streamlit as st

# Minimal two-tone light theme + subtle entrance animations.
# Palette: soft blue accent (#4C8BF5) on a light blue-grey surface (#EEF3F8).
_CSS = """
<style>
    .block-container { animation: hm-fade-in 0.5s ease both; }
    @keyframes hm-fade-in {
        from { opacity: 0; transform: translateY(8px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    .hm-tagline { color: #5b6b7c; font-size: 1.02rem; margin-top: -0.4rem; }
    .stButton > button, .stLinkButton > a {
        border-radius: 10px;
        transition: transform 0.12s ease, box-shadow 0.12s ease;
    }
    .stButton > button:hover, .stLinkButton > a:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 14px rgba(76, 139, 245, 0.25);
    }
    [data-testid="stExpander"] { animation: hm-fade-in 0.4s ease both; }
</style>
"""


def show_header():
    """App title, tagline, and a divider underneath."""
    st.markdown(_CSS, unsafe_allow_html=True)
    st.title("📄 HireMe Agent")
    st.markdown(
        "<p class='hm-tagline'>Upload your CV and let AI find matching jobs and "
        "write a tailored cover letter for each.</p>",
        unsafe_allow_html=True,
    )
    st.divider()


def show_error():
    """If there's an error in session state, show it with a dismiss button."""
    if st.session_state.get("error"):
        st.error(st.session_state.error)
        if st.button("Dismiss", key="dismiss_error"):
            st.session_state.error = None
            st.rerun()


def show_cv_summary(cv):
    """Show the parsed CV inside a collapsed expander so the user can confirm it."""
    with st.expander("✅ CV parsed — click to review what we read", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Name:** {cv.get('name') or '—'}")
            st.markdown(f"**Email:** {cv.get('email') or '—'}")
            st.markdown(f"**Location:** {cv.get('location') or '—'}")
        with col2:
            skills = cv.get("skills", [])[:8]
            st.markdown("**Top skills:** " + (", ".join(skills) if skills else "—"))
            roles = cv.get("preferred_roles", [])
            st.markdown(
                "**Preferred roles:** " + (", ".join(roles) if roles else "—")
            )
