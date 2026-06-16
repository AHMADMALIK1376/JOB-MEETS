import json

from src.tools.job_search import search_jobs
from src.tools.job_scraper import fetch_job_details

# Anthropic tool-use format: each tool has a name, description, and input_schema.
TOOL_DEFINITIONS = [
    {
        "name": "search_jobs",
        "description": (
            "Search a job board for live job listings. Call this exactly once "
            "with a single, concise job title as the query (e.g. 'AI Engineer'). "
            "Never pass multiple roles or a long descriptive phrase."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": (
                        "A single concise job title, exactly as it would appear "
                        "on a job board. Good: 'Data Analyst'. Bad: 'experienced "
                        "python developer with ml skills'."
                    ),
                },
                "location": {
                    "type": "string",
                    "description": "The location to search in, e.g. 'London' or 'remote'.",
                },
                "count": {
                    "type": "integer",
                    "description": "How many job results to request.",
                },
            },
            "required": ["query", "location", "count"],
        },
    },
    {
        "name": "fetch_job_details",
        "description": (
            "Fetch the full text of a single job posting from its URL. Use this "
            "to learn the specifics of a role before writing its cover letter."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The job posting URL to fetch and read.",
                }
            },
            "required": ["url"],
        },
    },
]


def execute_tool(name, args):
    """Run the named tool with the given args dict and return a string result."""
    print(f"[tool_registry] Executing tool: {name}")
    if name == "search_jobs":
        jobs = search_jobs(args["query"], args["location"], int(args["count"]))
        return json.dumps(jobs)
    if name == "fetch_job_details":
        return fetch_job_details(args["url"])
    return f"Error: unknown tool '{name}'"
