import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY")
ADZUNA_COUNTRY = os.getenv("ADZUNA_COUNTRY", "gb")

# The first three keys are mandatory. ADZUNA_COUNTRY is optional and defaults to "gb".
missing_keys = []
if not ANTHROPIC_API_KEY:
    missing_keys.append("ANTHROPIC_API_KEY")
if not ADZUNA_APP_ID:
    missing_keys.append("ADZUNA_APP_ID")
if not ADZUNA_APP_KEY:
    missing_keys.append("ADZUNA_APP_KEY")

if missing_keys:
    raise EnvironmentError(
        "Missing required environment variables: "
        + ", ".join(missing_keys)
        + ". Please fill them in your .env file."
    )
