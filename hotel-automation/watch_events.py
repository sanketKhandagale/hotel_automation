
import time
import json
from hotel_api import api

cursor = 0

print("Watching hotel events for 60 seconds...")

end_time = time.time() + 60

while time.time() < end_time:

    result = api.get(f"events?after={cursor}")

    if result:

        events = result.get("events", [])

        for event in events:
            print("\nNEW EVENT:")
            print(json.dumps(event, indent=2))

        cursor = result.get("next", cursor)

    time.sleep(3)

print("\nEvent monitoring finished.")
