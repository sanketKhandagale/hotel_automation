
from hotel_api import api


class RepairManager:

    def __init__(self):
        self.active_repairs = set()
        self.repair_queue = []

    def request_repair(self, room_number):

        if room_number in self.active_repairs:
            return

        if room_number not in self.repair_queue:
            self.repair_queue.append(room_number)
            print("REPAIR QUEUED:", room_number)

    def process(self):

        if self.active_repairs:
            return

        if not self.repair_queue:
            return

        room_number = self.repair_queue[0]

        result = api.post("repair", {
            "room": room_number
        })

        if result is not None:
            self.repair_queue.pop(0)
            self.active_repairs.add(room_number)

            print("REPAIR STARTED:", room_number)

    def repair_finished(self, room_number):

        self.active_repairs.discard(room_number)

        print("REPAIR FINISHED:", room_number)
