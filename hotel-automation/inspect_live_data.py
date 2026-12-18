from hotel_api import api
import json

# Get all booking pages
all_bookings = []

for page in range(1, 4):
    data = api.get(f"bookings?page={page}")

    if data:
        all_bookings.extend(data.get("bookings", []))

print("\nTOTAL BOOKINGS:", len(all_bookings))
print(json.dumps(all_bookings, indent=2))

# Get current events
events = api.get("events?after=0")

print("\nEVENTS:")
print(json.dumps(events, indent=2))