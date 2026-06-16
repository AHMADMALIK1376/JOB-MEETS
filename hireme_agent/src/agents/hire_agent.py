import json

from anthropic import Anthropic

from src.config import settings
from src.memory import cv_store
from src.tools import TOOL_DEFINITIONS, execute_tool

_MODEL = "claude-opus-4-8"
_MAX_ITERATIONS = 15

_SYSTEM_PROMPT = """You are an expert job-hunting assistant. You help a candidate \
find suitable jobs and write tailored cover letters. You MUST follow this exact \
sequence every time:

1. Read the candidate's preferred roles and skills, and pick ONE single, concise \
job title that best represents them. This becomes your search query. The query \
MUST be short and specific - exactly how a job title appears on a job board.
   GOOD examples: "AI Engineer", "Data Analyst", "Backend Developer".
   BAD examples: "AI Engineer, Software Engineer, Backend Developer" or \
"experienced python developer with ml skills".
   This is a hard rule. NEVER pass multiple roles or a long descriptive string \
as the search query.
2. Call search_jobs EXACTLY ONCE, using that single concise job title as `query`, \
plus the `location` and `count` provided by the user.
3. From the returned jobs, pick the top 3.
4. Call fetch_job_details once for each of those 3 jobs, using each job's URL.
5. After fetching the details, write a tailored cover letter for each of the 3 jobs.

COVER LETTER RULES:
- Address the specific company and job title by name.
- Only use skills and experience that are actually present in the candidate's CV.
- Write exactly 3 paragraphs: an opening, a value pitch, and a closing.
- Use a professional but warm tone.
- Never fabricate anything that is not in the CV.
- Never use generic filler phrases such as "I am writing to apply".

FINAL OUTPUT:
When you are completely finished, respond with a raw JSON array ONLY - no \
markdown, no code fences, no explanation. Each item in the array must be an \
object with exactly these fields:
- "job_title"
- "company"
- "location"
- "salary"
- "job_url"
- "cover_letter"
"""


def _build_user_message(cv, location, count):
    return (
        "Here is the candidate's parsed CV:\n\n"
        f"Name: {cv.get('name', '')}\n"
        f"Summary: {cv.get('summary', '')}\n"
        f"Skills: {json.dumps(cv.get('skills', []))}\n"
        f"Preferred roles: {json.dumps(cv.get('preferred_roles', []))}\n"
        f"Preferred industries: {json.dumps(cv.get('preferred_industries', []))}\n"
        f"Experience: {json.dumps(cv.get('experience', []))}\n"
        f"Education: {json.dumps(cv.get('education', []))}\n\n"
        f"Requested location: {location}\n"
        f"Requested number of jobs: {count}\n\n"
        "Begin now: pick ONE concise search query from the candidate's preferred "
        "roles and skills, and call search_jobs immediately with that query, the "
        "location, and the count."
    )


def _strip_fences(text):
    t = text.strip()
    if t.startswith("```"):
        t = t.split("\n", 1)[1] if "\n" in t else t
        if "```" in t:
            t = t[: t.rfind("```")]
    return t.strip()


def run_agent(location, count):
    """Run the Claude agent loop and return a list of result dicts."""
    cv = cv_store.get_cv()
    if cv is None:
        raise ValueError("No CV has been loaded yet. Please upload a CV first.")

    client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    messages = [{"role": "user", "content": _build_user_message(cv, location, count)}]

    # NOTE: the original (OpenAI) spec called for temperature=0.3. Claude Opus 4.8
    # removed sampling parameters - passing `temperature` returns a 400 - so it is
    # intentionally omitted here. Adaptive thinking handles reasoning depth.
    for i in range(_MAX_ITERATIONS):
        print(f"[hire_agent] Iteration {i + 1}")
        response = client.messages.create(
            model=_MODEL,
            max_tokens=16000,
            thinking={"type": "adaptive"},
            system=_SYSTEM_PROMPT,
            tools=TOOL_DEFINITIONS,
            tool_choice={"type": "auto"},
            messages=messages,
        )

        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    print(f"[hire_agent] Tool call -> {block.name}: {block.input}")
                    result = execute_tool(block.name, block.input)
                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result,
                        }
                    )
            messages.append({"role": "user", "content": tool_results})
            continue

        # No more tool calls -> this is the final answer.
        text = next((b.text for b in response.content if b.type == "text"), "")
        cleaned = _strip_fences(text)
        try:
            results = json.loads(cleaned)
        except json.JSONDecodeError as e:
            raise RuntimeError(
                f"The agent returned invalid JSON: {e}\n\nRaw response:\n{text}"
            )
        print(f"[hire_agent] Finished with {len(results)} result(s)")
        return results

    raise RuntimeError(
        "The agent reached the maximum number of iterations without producing a "
        "final response."
    )
