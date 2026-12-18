
import json
from hotel_api import api

endpoints = [
    "status",
    "rooms",
    "bookings?page=1",
    "events?after=0"
]

for endpoint in endpoints:

    print("\n" + "=" * 50)
    print("ENDPOINT:", endpoint)
    print("=" * 50)

    result = api.get(endpoint)

    if result is None:
        print("REQUEST FAILED")
    else:
        print(json.dumps(result, indent=2)[:5000])
