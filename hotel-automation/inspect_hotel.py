
import os
import requests
import json

BASE_URL = "https://ai-interview.azzurrohotels.com/api/hotel/v1"

headers = {
    "Authorization": f"Bearer {os.getenv('HOTEL_API_KEY')}",
    "Content-Type": "application/json"
}

def get(endpoint):
    response = requests.get(
        f"{BASE_URL}/{endpoint}",
        headers=headers,
        timeout=15
    )
    response.raise_for_status()
    return response.json()

# Get every booking page
all_bookings = []

first = get("bookings")

for page in range(1, first["pages"] + 1):
    data = first if page == 1 else get(f"bookings?page={page}")
    all_bookings.extend(data["bookings"])

print("\n========== ALL BOOKINGS ==========")
print("Total bookings:", len(all_bookings))

for booking in all_bookings:
    print(
        booking["booking_id"],
        booking["guest"],
        booking["room_type"],
        booking["status"],
        booking.get("room"),
        booking.get("comment", "")
    )

# Get rooms
rooms = get("rooms")

print("\n========== ROOMS ==========")
for room in rooms["rooms"]:
    print(
        room["room"],
        room["type"],
        "Clean:", room["clean"],
        "Occupied:", room["occupied_by"]
    )

# Get latest events
events = get("events?after=1")

print("\n========== NEW EVENTS ==========")
print(json.dumps(events, indent=2))
