
import os
import requests

BASE_URL = "https://ai-interview.azzurrohotels.com/api/hotel/v1"

API_KEY = os.getenv("HOTEL_API_KEY")

if not API_KEY:
    raise ValueError("Hotel API key not configured!")

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

try:
    response = requests.get(
        f"{BASE_URL}/status",
        headers=headers,
        timeout=15
    )

    print("HTTP Status:", response.status_code)
    print("Hotel API Response:")
    print(response.json())

except requests.RequestException as error:
    print("Connection error:", error)
