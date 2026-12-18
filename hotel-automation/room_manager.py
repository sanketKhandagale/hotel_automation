
from hotel_api import api
from hotel_config import ROOM_SIZE


class RoomManager:

    def __init__(self):
        self.reservations = {}
        self.booking_requirements = {}
        self.protected_rooms = set()

    def get_rooms(self):

        data = api.get("rooms")

        if not data:
            return []

        return data.get("rooms", [])

    def interpret_requirements(self, booking):

        comment = (booking.get("comment") or "").lower()

        required_size = ROOM_SIZE.get(
            booking.get("room_type"), 1
        )

        min_floor = 1
        max_floor = 4

        wheelchair = (
            booking.get("step_free", False)
            or "wheelchair" in comment
        )

        if wheelchair:
            min_floor = 1
            max_floor = 1

        if "nothing above the second floor" in comment:
            max_floor = min(max_floor, 2)

        if "floor 3 or higher" in comment:
            min_floor = max(min_floor, 3)

        if any(word in comment for word in [
            "bigger bed", "larger bed", "bigger room"
        ]):
            required_size = max(required_size, 2)

        return {
            "size": required_size,
            "min_floor": min_floor,
            "max_floor": max_floor
        }

    def find_room(self, booking, exclude=None):

        requirements = self.interpret_requirements(booking)

        rooms = self.get_rooms()
        candidates = []

        exclude = exclude or set()

        for room in rooms:

            number = room["room"]

            if number in exclude or number in self.protected_rooms:
                continue

            if room.get("occupied_by") is not None:
                continue

            if not room.get("clean"):
                continue

            if room.get("cleaner_inside"):
                continue

            if not (
                requirements["min_floor"]
                <= room["floor"]
                <= requirements["max_floor"]
            ):
                continue

            if ROOM_SIZE[room["type"]] < requirements["size"]:
                continue

            reserved = any(
                bid != booking["booking_id"]
                and reserved_room == number
                for bid, reserved_room in self.reservations.items()
            )

            if reserved:
                continue

            candidates.append(room)

        candidates.sort(
            key=lambda r: (
                ROOM_SIZE[r["type"]],
                r["floor"]
            )
        )

        return candidates[0] if candidates else None

    def reserve(self, booking):

        booking_id = booking["booking_id"]

        if booking.get("status") != "expected":
            return None

        if booking_id in self.reservations:
            return self.reservations[booking_id]

        selected = self.find_room(booking)

        if not selected:
            print("NO SUITABLE ROOM:", booking_id)
            return None

        self.reservations[booking_id] = selected["room"]

        print(
            "ROOM RESERVED:",
            booking_id,
            selected["room"]
        )

        return selected["room"]

    def assign_on_arrival(self, booking_id, bookings):

        booking = next(
            (b for b in bookings
             if b["booking_id"] == booking_id),
            None
        )

        if not booking:
            return False

        if booking.get("status") == "in_house":
            return True

        room_number = self.reservations.get(booking_id)

        rooms = self.get_rooms()

        selected = next(
            (r for r in rooms if r["room"] == room_number),
            None
        )

        if not selected or selected.get("occupied_by") is not None:
            self.reservations.pop(booking_id, None)
            room_number = self.reserve(booking)

            selected = next(
                (r for r in self.get_rooms()
                 if r["room"] == room_number),
                None
            )

        if (
            selected
            and selected.get("clean")
            and not selected.get("cleaner_inside")
            and selected.get("occupied_by") is None
        ):

            result = api.post("assign", {
                "booking_id": booking_id,
                "room": room_number
            })

            if result is not None:
                print("GUEST ASSIGNED:", booking_id, room_number)
                return True

        print("NO READY ROOM FOR:", booking_id)
        return False

    def relocate_guest(self, booking, target_room):

        booking_id = booking["booking_id"]

        target = next(
            (r for r in self.get_rooms()
             if r["room"] == target_room),
            None
        )

        if not target:
            return False

        if target.get("occupied_by") is not None:
            return False

        if not target.get("clean") or target.get("cleaner_inside"):
            return False

        requirements = self.interpret_requirements(booking)

        if ROOM_SIZE[target["type"]] < requirements["size"]:
            return False

        if not (
            requirements["min_floor"]
            <= target["floor"]
            <= requirements["max_floor"]
        ):
            return False

        result = api.post("assign", {
            "booking_id": booking_id,
            "room": target_room
        })

        if result is not None:
            print("GUEST RELOCATED:", booking_id, target_room)
            return True

        return False

    def release(self, booking_id):

        room = self.reservations.pop(booking_id, None)

        if room:
            print("RESERVATION RELEASED:", booking_id)
