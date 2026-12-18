
import time
import re

from hotel_api import api
from room_manager import RoomManager
from cleaning_manager import CleaningManager
from message_manager import MessageManager
from repair_manager import RepairManager
from notice_manager import NoticeManager


POLL_INTERVAL = 3

room_manager = RoomManager()
cleaning_manager = CleaningManager()
message_manager = MessageManager()
repair_manager = RepairManager()
notice_manager = NoticeManager()

event_cursor = 0
bookings = {}

inspection_rooms = set()
inspection_deadline = None
inspection_release = None
inspection_relocated = set()
inspection_verified = False


# -----------------------------
# TIME HELPERS
# -----------------------------

def time_to_minutes(value):

    if not value:
        return None

    try:
        parts = value.split(":")
        return int(parts[0]) * 60 + int(parts[1])
    except (ValueError, IndexError):
        return None


def minutes_to_time(value):

    hours = (value // 60) % 24
    minutes = value % 60

    return f"{hours:02d}:{minutes:02d}"


# -----------------------------
# BOOKING MANAGEMENT
# -----------------------------

def get_all_bookings():

    result = []

    first = api.get("bookings?page=1")

    if not first:
        return result

    result.extend(first.get("bookings", []))

    total_pages = first.get("pages", 1)

    for page in range(2, total_pages + 1):

        data = api.get(f"bookings?page={page}")

        if data:
            result.extend(data.get("bookings", []))

    return result


def refresh_bookings():

    global bookings

    latest = get_all_bookings()

    if latest:
        bookings = {
            booking["booking_id"]: booking
            for booking in latest
        }


def get_current_rooms():

    data = api.get("rooms")

    if not data:
        return []

    return data.get("rooms", [])


def get_room(room_number):

    return next(
        (
            room for room in get_current_rooms()
            if room["room"] == room_number
        ),
        None
    )


# -----------------------------
# CHECKOUT
# -----------------------------

def handle_checkout(data):

    room_number = data.get("room")

    if room_number:
        print("CHECKOUT:", room_number)
        cleaning_manager.request_clean(room_number)


# -----------------------------
# BOOKINGS
# -----------------------------

def handle_booking_created(data):

    refresh_bookings()

    booking_id = data.get("booking_id")
    booking = bookings.get(booking_id)

    if booking and booking.get("status") == "expected":
        room_manager.reserve(booking)


def handle_booking_changed(data):

    booking_id = data.get("booking_id")

    room_manager.release(booking_id)

    refresh_bookings()

    booking = bookings.get(booking_id)

    if booking and booking.get("status") == "expected":
        room_manager.reserve(booking)


def handle_booking_cancelled(data):

    booking_id = data.get("booking_id")

    room_manager.release(booking_id)

    print("BOOKING CANCELLED:", booking_id)


# -----------------------------
# GUEST ARRIVAL
# -----------------------------

def handle_arrival(data):

    booking_id = data.get("booking_id")

    refresh_bookings()

    booking = bookings.get(booking_id)

    if not booking:
        print("ARRIVAL BOOKING NOT FOUND:", booking_id)
        return

    if booking.get("status") in ("lost", "cancelled", "checked_out"):
        print("SKIPPING INACTIVE BOOKING:", booking_id)
        return

    # A waiting guest may need a room assigned.
    if booking.get("status") == "waiting":
        booking = dict(booking)
        booking["status"] = "expected"

    if booking_id not in room_manager.reservations:
        room_manager.reserve(booking)

    room_manager.assign_on_arrival(
        booking_id,
        [booking]
    )


# -----------------------------
# GUEST MESSAGES
# -----------------------------

def handle_message(data):

    message_id = data.get("message_id")
    booking_id = data.get("booking_id")
    message_text = data.get("text", "")

    refresh_bookings()

    booking = bookings.get(booking_id, {})
    room_number = booking.get("room")

    result = message_manager.classify(message_text)

    print("MESSAGE:", message_id)
    print("TOPICS:", result["topics"])
    print("ESCALATE:", result["escalate"])

    # Room problems require maintenance.
    if "room_problem" in result["topics"] and room_number:
        repair_manager.request_repair(room_number)

    # Safety reports are escalated by the classifier.
    response = api.post("reply", {
        "message_id": message_id,
        "text": result["reply"],
        "topics": result["topics"],
        "escalate": result["escalate"]
    })

    if response is not None:
        print("MESSAGE REPLIED:", message_id)


# -----------------------------
# INSPECTION NOTICE
# -----------------------------

def handle_notice(data):

    global inspection_deadline
    global inspection_release
    global inspection_verified

    text = data.get("text", "")

    notice_manager.add_notice(text)

    # Extract room numbers.
    room_numbers = re.findall(r"\b[1-4]0[1-5]\b", text)

    # Extract deadline.
    times = re.findall(
        r"\b([01]?\d|2[0-3]):([0-5]\d)\b",
        text
    )

    if not room_numbers or not times:
        print("NOTICE NEEDS MANUAL REVIEW:", text)
        return

    inspection_rooms.update(int(r) for r in room_numbers)

    deadline_text = f"{int(times[0][0]):02d}:{times[0][1]}"

    inspection_deadline = time_to_minutes(deadline_text)

    # The actual notice says the rooms must stay empty
    # for one hour after the deadline.
    duration = 60

    if re.search(r"\bhalf an hour\b", text.lower()):
        duration = 30
    else:
        duration_match = re.search(
            r"\b(\d+|one|two)\s+hours?\b",
            text.lower()
        )

        if duration_match:
            word = duration_match.group(1)
            duration = {
                "one": 60,
                "two": 120
            }.get(word, int(word) * 60 if word.isdigit() else 60)

    inspection_release = inspection_deadline + duration

    inspection_verified = False

    # Protect these rooms from future assignments.
    room_manager.protected_rooms.update(inspection_rooms)

    print("INSPECTION ROOMS:", inspection_rooms)
    print("DEADLINE:", minutes_to_time(inspection_deadline))
    print("RELEASE:", minutes_to_time(inspection_release))


# -----------------------------
# INSPECTION PROCESSING
# -----------------------------

def process_inspection(current_time):

    global inspection_verified

    if not inspection_rooms:
        return

    if inspection_deadline is None:
        return

    # Keep rooms protected until the full restriction ends.
    room_manager.protected_rooms.update(inspection_rooms)

    refresh_bookings()

    rooms = get_current_rooms()

    if not rooms:
        return

    room_map = {
        room["room"]: room
        for room in rooms
    }

    # Move guests out of inspection rooms.
    for room_number in inspection_rooms:

        room = room_map.get(room_number)

        if not room:
            continue

        guest_id = room.get("occupied_by")

        if guest_id:

            if guest_id in inspection_relocated:
                continue

            booking = bookings.get(guest_id)

            if not booking:
                print("MISSING BOOKING:", guest_id)
                continue

            alternative = room_manager.find_room(
                booking,
                exclude=inspection_rooms
            )

            if not alternative:
                print(
                    "URGENT: NO REPLACEMENT ROOM:",
                    guest_id
                )
                continue

            success = room_manager.relocate_guest(
                booking,
                alternative["room"]
            )

            if success:
                inspection_relocated.add(guest_id)
                print("INSPECTION GUEST MOVED:", guest_id)

        else:

            # Clean only when the room is empty.
            if (
                not room.get("clean")
                and not room.get("cleaner_inside")
            ):
                cleaning_manager.request_clean(room_number)

    # Verify at the deadline.
    if (
        current_time >= inspection_deadline
        and not inspection_verified
    ):

        latest_rooms = get_current_rooms()

        for room_number in inspection_rooms:

            room = next(
                (
                    r for r in latest_rooms
                    if r["room"] == room_number
                ),
                None
            )

            if not room:
                continue

            if room.get("occupied_by") is not None:
                print("INSPECTION FAILURE: OCCUPIED", room_number)

            elif not room.get("clean"):
                print("INSPECTION FAILURE: DIRTY", room_number)

            else:
                print("INSPECTION READY:", room_number)

        inspection_verified = True

    # Release rooms only after the full restriction period.
    if (
        inspection_release is not None
        and current_time >= inspection_release
    ):

        room_manager.protected_rooms.difference_update(
            inspection_rooms
        )

        print("INSPECTION PERIOD COMPLETE")

        inspection_rooms.clear()
        inspection_relocated.clear()


# -----------------------------
# EVENT PROCESSING
# -----------------------------

def process_event(event):

    event_type = event.get("type")
    data = event.get("data", {})

    print("\nEVENT:", event_type)

    if event_type == "guest.checked_out":
        handle_checkout(data)

    elif event_type == "booking.created":
        handle_booking_created(data)

    elif event_type == "booking.changed":
        handle_booking_changed(data)

    elif event_type == "booking.cancelled":
        handle_booking_cancelled(data)

    elif event_type == "guest.arrived":
        handle_arrival(data)

    elif event_type == "message.received":
        handle_message(data)

    elif event_type == "cleaning.finished":
        cleaning_manager.cleaning_finished(
            data.get("room")
        )

    elif event_type == "repair.finished":
        repair_manager.repair_finished(
            data.get("room")
        )

    elif event_type == "notice":
        handle_notice(data)


# -----------------------------
# MAIN LOOP
# -----------------------------

def main():

    global event_cursor

    print("=" * 45)
    print("HOTEL AUTOMATION VERSION 2")
    print("=" * 45)

    refresh_bookings()

    # Reserve rooms for future expected guests.
    for booking in bookings.values():

        if booking.get("status") == "expected":
            room_manager.reserve(booking)

    while True:

        status = api.get("status")

        if not status:
            time.sleep(POLL_INTERVAL)
            continue

        if status.get("finished"):
            print("HOTEL DAY FINISHED")
            break

        current_time = time_to_minutes(
            status.get("hotel_time")
        )

        if current_time is None:
            time.sleep(POLL_INTERVAL)
            continue

        # Read new events.
        events_data = api.get(
            f"events?after={event_cursor}"
        )

        if events_data:

            events = sorted(
                events_data.get("events", []),
                key=lambda e: e["seq"]
            )

            for event in events:

                seq = event["seq"]

                if seq <= event_cursor:
                    continue

                process_event(event)

                event_cursor = seq

        # Run operational managers.
        cleaning_manager.process()
        repair_manager.process()

        # Handle safety inspection.
        process_inspection(current_time)

        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":

    try:
        main()

    except KeyboardInterrupt:
        print("\nHOTEL BOT STOPPED")
