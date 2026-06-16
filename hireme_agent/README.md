# HireMe Agent

Upload your CV (PDF or DOCX), and an AI agent finds matching jobs and writes a
tailored cover letter for each one. You review and submit — nothing is sent
automatically.

**Stack:** Streamlit · Claude (Anthropic) · Adzuna Jobs API

## Setup Guide

1. **Install requirements:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   Fill in your `.env` file with these keys:
   - `ANTHROPIC_API_KEY` — your Claude API key (required)
   - `ADZUNA_APP_ID` — your Adzuna app id (required)
   - `ADZUNA_APP_KEY` — your Adzuna app key (required)
   - `ADZUNA_COUNTRY` — 2-letter country code, e.g. `gb`, `us` (optional, defaults to `gb`)

   You can get free Adzuna credentials at https://developer.adzuna.com/ and a
   Claude API key at https://console.anthropic.com/. The `.env` file stays on
   your machine and is git-ignored.

3. **Run the application:**
   ```bash
   streamlit run app.py
   ```
   Then open the URL Streamlit prints (usually http://localhost:8501).

## How it works

1. **Upload** — your CV is parsed by Claude into structured fields.
2. **Search** — the agent picks one concise job title and queries Adzuna.
3. **Tailor** — it reads the top 3 postings and writes a 3-paragraph cover
   letter for each, using only what's actually in your CV.
4. **Review** — edit and copy each letter, then apply yourself.
