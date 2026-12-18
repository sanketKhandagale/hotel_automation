
from hotel_bot import get_all_bookings

bookings = get_all_bookings()

if bookings is None:
    print("Could not retrieve all bookings.")
else:
    print("TOTAL BOOKINGS:", len(bookings))

    for booking in bookings:
        print(
            booking["booking_id"],
            booking["guest"],
            booking["status"],
            booking.get("room")
        )
