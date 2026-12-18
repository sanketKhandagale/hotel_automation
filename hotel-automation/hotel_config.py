
import os

BASE_URL = "https://ai-interview.azzurrohotels.com/api/hotel/v1"

API_KEY = os.getenv("HOTEL_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "HOTEL_API_KEY is missing. Set it in CMD first."
    )

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

POLL_INTERVAL = 3
MAX_RETRIES = 4

ROOM_SIZE = {
    "single": 1,
    "double": 2,
    "family": 3
}

CLEANING_DURATION = 30
REPAIR_DURATION = 45

MAX_CLEANERS = 2
