from hotel_api import api
import time

cursor = 0

print("Watching hotel events... Press CTRL+C to stop.")

try:
    while True:

        data = api.get(f"events?after={cursor}")

        if data:
            for event in data.get("events", []):

                print("\nEVENT:", event)

                cursor = max(cursor, event["seq"])

                if event["type"] == "notice":
                    print("\nNOTICE FOUND!")
                    raise SystemExit

        time.sleep(3)

except KeyboardInterrupt:
    print("\nStopped.")