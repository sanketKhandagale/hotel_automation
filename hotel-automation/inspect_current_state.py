from hotel_api import api
import json

status = api.get("status")
rooms_data = api.get("rooms")
first_page = api.get("bookings?page=1")

print("\nSTATUS:")
print(json.dumps(status, indent=2))

print("\nROOMS:")
print(json.dumps(rooms_data, indent=2))

all_bookings = []

if first_page:
    all_bookings.extend(first_page.get("bookings", []))

    total_pages = first_page.get("pages", 1)

    for page in range(2, total_pages + 1):
        data = api.get(f"bookings?page={page}")

        if data:
            all_bookings.extend(data.get("bookings", []))

print("\nALL BOOKINGS:")
print(json.dumps(all_bookings, indent=2))