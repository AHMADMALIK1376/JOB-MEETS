import streamlit as st
from src.ui.upload_page import show_upload_page
from src.ui.results_page import show_results_page

st.set_page_config(page_title="HireMe Agent", page_icon="📄", layout="centered")

if "stage" not in st.session_state:
    st.session_state.stage = "upload"
if "cv_data" not in st.session_state:
    st.session_state.cv_data = None
if "results" not in st.session_state:
    st.session_state.results = []
if "location" not in st.session_state:
    st.session_state.location = ""
if "count" not in st.session_state:
    st.session_state.count = 3
if "error" not in st.session_state:
    st.session_state.error = None
if "last_file" not in st.session_state:
    st.session_state.last_file = None

if st.session_state.stage == "upload":
    show_upload_page()
elif st.session_state.stage == "results":
    show_results_page()
