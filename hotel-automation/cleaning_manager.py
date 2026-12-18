
from hotel_api import api


class CleaningManager:

    def __init__(self):
        self.active_cleanings = set()
        self.cleaning_queue = []

    def request_clean(self, room_number):

        if room_number in self.active_cleanings:
            return

        if room_number not in self.cleaning_queue:
            self.cleaning_queue.append(room_number)
            print("CLEANING QUEUED:", room_number)

    def process(self):

        rooms_data = api.get("rooms")

        if not rooms_data:
            return

        rooms = rooms_data.get("rooms", [])

        room_map = {
            room["room"]: room for room in rooms
        }

        # Remove jobs that are already clean or occupied.
        self.cleaning_queue = [
            number for number in self.cleaning_queue
            if number in room_map
            and not room_map[number].get("clean")
            and room_map[number].get("occupied_by") is None
            and not room_map[number].get("cleaner_inside")
        ]

        while self.cleaning_queue and len(self.active_cleanings) < 2:

            room_number = self.cleaning_queue[0]
            room = room_map[room_number]

            if room.get("occupied_by") is not None:
                break

            result = api.post("clean", {
                "room": room_number
            })

            if result is None:
                break

            self.cleaning_queue.pop(0)
            self.active_cleanings.add(room_number)

            print("CLEANING STARTED:", room_number)

    def cleaning_finished(self, room_number):

        self.active_cleanings.discard(room_number)

        print("CLEANING FINISHED:", room_number)
