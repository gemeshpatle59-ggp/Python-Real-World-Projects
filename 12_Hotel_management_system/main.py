#  Hotel Room Booking System Check room availability and make bookings.

import json
import os
from datetime import datetime, date

# ==========================================
# HOTEL ROOM BOOKING SYSTEM
# ==========================================


DB_FOLDER = "database"

if not os.path.exists(DB_FOLDER):
    os.makedirs(DB_FOLDER)

def load_data(filename):
    path = os.path.join(DB_FOLDER, filename)

    if not os.path.exists(path):
        with open(path, "w") as f:
            json.dump([], f)

    with open(path, "r") as f:
        return json.load(f)

def save_data(filename, data):
    path = os.path.join(DB_FOLDER, filename)

    with open(path, "w") as f:
        json.dump(data, f, indent=4)


# ==========================================
# INITIAL DATABASE
# ==========================================


def initialize_database():

    users = load_data("users.json")
    rooms = load_data("rooms.json")

    if not users:
        users.append({
            "user_id": "A001",
            "name": "Admin",
            "email": "admin@hotel.com",
            "password": "admin123",
            "role": "admin"
        })

        save_data("users.json", users)

    if not rooms:
        rooms = [
            {"room_no": 101, "type": "Single", "price": 1000, "capacity": 1, "ac": True},
            {"room_no": 102, "type": "Double", "price": 1800, "capacity": 2, "ac": True},
            {"room_no": 103, "type": "Deluxe", "price": 2500, "capacity": 2, "ac": True},
            {"room_no": 104, "type": "Luxury", "price": 4000, "capacity": 3, "ac": True},
            {"room_no": 105, "type": "Suite", "price": 6000, "capacity": 4, "ac": True}
        ]

        save_data("rooms.json", rooms)


# ==========================================
# USER MANAGEMENT
# ==========================================

def register():

    users = load_data("users.json")

    print("\n========== CUSTOMER REGISTRATION ==========")

    name = input("Enter Name: ")
    email = input("Enter Email: ").lower()
    phone = input("Enter Phone: ")
    password = input("Enter Password: ")

    if not all([name.strip(), email.strip(), phone.strip(), password]):
        print("All fields are required!")
        return

    if any(u["email"] == email for u in users):
        print("Email already registered!")
        return

    user = {
        "user_id": f"C{len(users):04d}",
        "name": name,
        "email": email,
        "phone": phone,
        "password": password,
        "role": "customer"
    }

    users.append(user)

    save_data("users.json", users)

    print("Registration Successful!")


def login():

    users = load_data("users.json")

    print("\n========== LOGIN ==========")

    email = input("Email: ").lower()
    password = input("Password: ")

    for user in users:

        if user["email"] == email and user["password"] == password:

            print(f"\nWelcome {user['name']}!")

            return user

    print("Invalid Email or Password!")

    return None


# ==========================================
# ROOM MANAGEMENT
# ==========================================

def view_rooms():

    rooms = load_data("rooms.json")

    print("\n========== AVAILABLE HOTEL ROOMS ==========")

    print("-" * 65)

    print(f"{'Room':<10}{'Type':<12}{'Price':<12}{'Capacity':<12}{'AC'}")

    print("-" * 65)

    for room in rooms:

        print(
            f"{room['room_no']:<10}"
            f"{room['type']:<12}"
            f"{room['price']:<12}"
            f"{room['capacity']:<12}"
            f"{'Yes' if room['ac'] else 'No'}"
        )


def add_room():

    rooms = load_data("rooms.json")

    print("\n========== ADD NEW ROOM ==========")

    try:

        room_no = int(input("Room Number: "))

        if any(r["room_no"] == room_no for r in rooms):
            print("Room already exists!")
            return

        room_type = input("Room Type: ")
        price = int(input("Price Per Night: "))
        capacity = int(input("Guest Capacity: "))

        ac = input("AC Room? (yes/no): ").lower() == "yes"

        room = {
            "room_no": room_no,
            "type": room_type,
            "price": price,
            "capacity": capacity,
            "ac": ac
        }

        rooms.append(room)

        save_data("rooms.json", rooms)

        print("Room Added Successfully!")

    except ValueError:
        print("Invalid Input!")


def update_room():

    rooms = load_data("rooms.json")

    try:
        room_no = int(input("Enter Room Number: "))
    except ValueError:
        print("Invalid Room Number!")
        return

    for room in rooms:

        if room["room_no"] == room_no:

            print("1. Update Room Type")
            print("2. Update Price")
            print("3. Update Capacity")

            choice = input("Choose: ")

            if choice == "1":
                room["type"] = input("New Room Type: ")

            elif choice == "2":
                try:
                    room["price"] = int(input("New Price: "))
                except ValueError:
                    print("Invalid Price!")
                    return

            elif choice == "3":
                try:
                    room["capacity"] = int(input("New Capacity: "))
                except ValueError:
                    print("Invalid Capacity!")
                    return

            else:
                print("Invalid Choice!")
                return

            save_data("rooms.json", rooms)

            print("Room Updated Successfully!")

            return

    print("Room Not Found!")


def delete_room():

    rooms = load_data("rooms.json")
    bookings = load_data("bookings.json")

    try:
        room_no = int(input("Enter Room Number: "))
    except ValueError:
        print("Invalid Room Number!")
        return

    if any(
        b["room_no"] == room_no and b["status"] == "Confirmed"
        for b in bookings
    ):
        print("Cannot delete room with confirmed bookings!")
        return

    new_rooms = [r for r in rooms if r["room_no"] != room_no]

    if len(new_rooms) == len(rooms):
        print("Room Not Found!")
        return

    save_data("rooms.json", new_rooms)

    print("Room Deleted Successfully!")


# ==========================================
# ROOM AVAILABILITY
# ==========================================

def check_room_availability(check_in, check_out, guests):

    rooms = load_data("rooms.json")
    bookings = load_data("bookings.json")

    available_rooms = []

    for room in rooms:

        if room["capacity"] < guests:
            continue

        is_available = True

        for booking in bookings:

            if booking["room_no"] != room["room_no"]:
                continue

            if booking["status"] != "Confirmed":
                continue

            old_in = datetime.strptime(
                booking["check_in"], "%Y-%m-%d"
            ).date()

            old_out = datetime.strptime(
                booking["check_out"], "%Y-%m-%d"
            ).date()

            # Date overlapping condition

            if check_in < old_out and old_in < check_out:

                is_available = False
                break

        if is_available:
            available_rooms.append(room)

    return available_rooms


def get_booking_dates():

    try:

        check_in = datetime.strptime(
            input("Check-in Date (YYYY-MM-DD): "),
            "%Y-%m-%d"
        ).date()

        check_out = datetime.strptime(
            input("Check-out Date (YYYY-MM-DD): "),
            "%Y-%m-%d"
        ).date()

        if check_in < date.today():
            print("Check-in cannot be in the past!")
            return None

        if check_out <= check_in:
            print("Check-out must be after check-in!")
            return None

        guests = int(input("Number of Guests: "))

        if guests < 1:
            print("At least one guest is required!")
            return None

        return check_in, check_out, guests

    except ValueError:
        print("Invalid Date or Number!")
        return None


def search_rooms():

    print("\n========== CHECK ROOM AVAILABILITY ==========")

    details = get_booking_dates()

    if not details:
        return

    check_in, check_out, guests = details

    rooms = check_room_availability(
        check_in, check_out, guests
    )

    if rooms:

        print("\nRooms Available:")

        for room in rooms:

            print(
                f"Room: {room['room_no']} | "
                f"Type: {room['type']} | "
                f"Price: ₹{room['price']}"
            )

    else:

        print("No Rooms Available!")


# ==========================================
# BOOKING MANAGEMENT
# ==========================================

def book_room(user):

    print("\n========== ROOM BOOKING ==========")

    details = get_booking_dates()

    if not details:
        return

    check_in, check_out, guests = details

    rooms = check_room_availability(
        check_in, check_out, guests
    )

    if not rooms:

        print("No Rooms Available!")
        return

    print("\nAvailable Rooms:")

    for room in rooms:

        print(
            f"{room['room_no']} - "
            f"{room['type']} - "
            f"₹{room['price']}/night"
        )

    try:
        room_no = int(input("\nChoose Room Number: "))
    except ValueError:
        print("Invalid Room Number!")
        return

    selected_room = None

    for room in rooms:

        if room["room_no"] == room_no:
            selected_room = room
            break

    if selected_room is None:

        print("Invalid Room Selection!")
        return

    nights = (check_out - check_in).days

    total_amount = nights * selected_room["price"]

    print("\n========== BOOKING SUMMARY ==========")

    print("Customer:", user["name"])
    print("Room:", room_no)
    print("Check-in:", check_in)
    print("Check-out:", check_out)
    print("Total Nights:", nights)
    print("Price Per Night: ₹", selected_room["price"])
    print("Total Amount: ₹", total_amount)

    confirm = input("\nConfirm Booking? (yes/no): ").lower()

    if confirm != "yes":
        print("Booking Cancelled!")
        return

    bookings = load_data("bookings.json")

    booking_id = f"BK{1001 + len(bookings)}"

    booking = {

        "booking_id": booking_id,
        "user_id": user["user_id"],
        "customer_name": user["name"],
        "room_no": room_no,
        "room_type": selected_room["type"],
        "check_in": str(check_in),
        "check_out": str(check_out),
        "guests": guests,
        "nights": nights,
        "price_per_night": selected_room["price"],
        "total_amount": total_amount,
        "status": "Confirmed"

    }

    bookings.append(booking)

    save_data("bookings.json", bookings)

    print("\n========== BOOKING CONFIRMED ==========")

    print("Booking ID:", booking_id)
    print("Customer:", user["name"])
    print("Room:", room_no)
    print("Total Amount: ₹", total_amount)
    print("Status: Confirmed")

    print("=======================================")


def my_bookings(user):

    bookings = load_data("bookings.json")

    user_bookings = [
        b for b in bookings
        if b["user_id"] == user["user_id"]
    ]

    if not user_bookings:

        print("No Bookings Found!")
        return

    print("\n========== MY BOOKINGS ==========")

    for booking in user_bookings:

        print("\nBooking ID:", booking["booking_id"])
        print("Room:", booking["room_no"])
        print("Check-in:", booking["check_in"])
        print("Check-out:", booking["check_out"])
        print("Amount: ₹", booking["total_amount"])
        print("Status:", booking["status"])


def cancel_booking(user, admin=False):

    bookings = load_data("bookings.json")

    booking_id = input("Enter Booking ID: ").upper()

    for booking in bookings:

        if booking["booking_id"] == booking_id:

            if not admin and booking["user_id"] != user["user_id"]:
                print("You cannot cancel another customer's booking!")
                return

            if booking["status"] != "Confirmed":
                print("Booking is already cancelled!")
                return

            booking["status"] = "Cancelled"

            save_data("bookings.json", bookings)

            print("Booking Cancelled Successfully!")

            return

    print("Booking Not Found!")


# ==========================================
# PAYMENT MANAGEMENT
# ==========================================

def make_payment(user):

    bookings = load_data("bookings.json")
    payments = load_data("payments.json")

    eligible = [
        b for b in bookings
        if b["user_id"] == user["user_id"]
        and b["status"] == "Confirmed"
    ]

    if not eligible:
        print("No confirmed bookings available for payment!")
        return

    print("\nYour Bookings:")

    for b in eligible:
        print(b["booking_id"], "₹", b["total_amount"])

    booking_id = input("Enter Booking ID: ").upper()

    booking = next(
        (b for b in eligible if b["booking_id"] == booking_id),
        None
    )

    if booking is None:
        print("Invalid Booking ID!")
        return

    if any(
        p["booking_id"] == booking_id and p["status"] == "Paid"
        for p in payments
    ):
        print("Already Paid!")
        return

    print("\n1. Cash")
    print("2. UPI")
    print("3. Card")

    choice = input("Payment Method: ")

    methods = {
        "1": "Cash",
        "2": "UPI",
        "3": "Card"
    }

    if choice not in methods:
        print("Invalid Payment Method!")
        return

    payment = {
        "payment_id": f"PAY{len(payments) + 1:04d}",
        "booking_id": booking_id,
        "user_id": user["user_id"],
        "amount": booking["total_amount"],
        "method": methods[choice],
        "status": "Paid"
    }

    payments.append(payment)

    save_data("payments.json", payments)

    print("\nPayment Successful!")
    print("Payment ID:", payment["payment_id"])
    print("Amount: ₹", payment["amount"])
    print("Method:", payment["method"])



def payment_history(user):


    payments = load_data("payments.json")

    records = [
        p for p in payments
        if p["user_id"] == user["user_id"]
    ]

    if not records:
        print("No Payment History!")
        return

    for p in records:

        print(
            p["payment_id"],
            "|", p["booking_id"],
            "| ₹", p["amount"],
            "|", p["method"],
            "|", p["status"]
        )


# ==========================================
# CUSTOMER PROFILE
# ==========================================

def view_profile(user):

    print("\n========== CUSTOMER PROFILE ==========")

    print("Customer ID:", user["user_id"])
    print("Name:", user["name"])
    print("Email:", user["email"])
    print("Phone:", user.get("phone", "Not available"))


def update_profile(user):

    users = load_data("users.json")

    for u in users:

        if u["user_id"] == user["user_id"]:

            name = input("New Name (Enter to skip): ")
            phone = input("New Phone (Enter to skip): ")

            if name.strip():
                u["name"] = name

            if phone.strip():
                u["phone"] = phone

            user.update(u)

            save_data("users.json", users)

            print("Profile Updated!")
            return


# ==========================================
# ADMIN REPORTS
# ==========================================

def view_customers():

    users = load_data("users.json")

    for user in users:

        if user["role"] == "customer":

            print(
                user["user_id"],
                "|", user["name"],
                "|", user["email"],
                "|", user.get("phone", "")
            )


def view_all_bookings():

    bookings = load_data("bookings.json")

    if not bookings:
        print("No Bookings Found!")
        return

    for b in bookings:

        print(
            b["booking_id"],
            "|", b["customer_name"],
            "| Room:", b["room_no"],
            "|", b["check_in"],
            "to", b["check_out"],
            "|", b["status"]
        )


def search_booking():

    bookings = load_data("bookings.json")

    booking_id = input("Enter Booking ID: ").upper()

    for b in bookings:

        if b["booking_id"] == booking_id:

            print("\nBooking Details:")

            for key, value in b.items():
                print(key, ":", value)

            return

    print("Booking Not Found!")


def revenue_report():

    payments = load_data("payments.json")

    revenue = sum(
        p["amount"] for p in payments
        if p["status"] == "Paid"
    )

    print("\n========== REVENUE REPORT ==========")

    print("Total Collected Revenue: ₹", revenue)


def occupancy_report():

    rooms = load_data("rooms.json")
    bookings = load_data("bookings.json")

    total_rooms = len(rooms)

    booked_rooms = len({
        b["room_no"]
        for b in bookings
        if b["status"] == "Confirmed"
    })

    print("\n========== OCCUPANCY REPORT ==========")

    print("Total Rooms:", total_rooms)
    print("Rooms with Confirmed Bookings:", booked_rooms)
    print("Unbooked Rooms:", total_rooms - booked_rooms)


# ==========================================
# CUSTOMER DASHBOARD
# ==========================================

def customer_dashboard(user):

    while True:

        print("""
========== CUSTOMER DASHBOARD ==========

1. View Profile
2. Update Profile
3. View All Rooms
4. Check Room Availability
5. Book Room
6. My Bookings
7. Cancel Booking
8. Make Payment
9. Payment History
0. Logout

=========================================
""")

        choice = input("Enter Choice: ")

        if choice == "1":
            view_profile(user)

        elif choice == "2":
            update_profile(user)

        elif choice == "3":
            view_rooms()

        elif choice == "4":
            search_rooms()

        elif choice == "5":
            book_room(user)

        elif choice == "6":
            my_bookings(user)

        elif choice == "7":
            cancel_booking(user)

        elif choice == "8":
            make_payment(user)

        elif choice == "9":
            payment_history(user)

        elif choice == "0":
            break

        else:
            print("Invalid Choice!")


# ==========================================
# ADMIN DASHBOARD
# ==========================================

def admin_dashboard(user):

    while True:

        print("""
=========== ADMIN DASHBOARD ===========

1. Add Room
2. Update Room
3. Delete Room
4. View All Rooms
5. View All Customers
6. View All Bookings
7. Search Booking
8. Cancel Booking
9. Hotel Revenue Report
10. Occupancy Report
0. Logout

========================================
""")

        choice = input("Enter Choice: ")

        if choice == "1":
            add_room()

        elif choice == "2":
            update_room()

        elif choice == "3":
            delete_room()

        elif choice == "4":
            view_rooms()

        elif choice == "5":
            view_customers()

        elif choice == "6":
            view_all_bookings()

        elif choice == "7":
            search_booking()

        elif choice == "8":
            cancel_booking(user, admin=True)

        elif choice == "9":
            revenue_report()

        elif choice == "10":
            occupancy_report()

        elif choice == "0":
            break

        else:
            print("Invalid Choice!")


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    initialize_database()

    while True:

        print("""
========================================
       HOTEL ROOM BOOKING SYSTEM
========================================

1. Customer Registration
2. Login
0. Exit

========================================
""")

        choice = input("Enter Choice: ")

        if choice == "1":

            register()

        elif choice == "2":

            user = login()

            if user:

                if user["role"] == "admin":

                    admin_dashboard(user)

                else:

                    customer_dashboard(user)

        elif choice == "0":

            print("Thank You For Using Our Hotel!")

            break

        else:

            print("Invalid Choice!")


def call(self):

    if os.path.exists("bookings.json" , "r") as file:

        if view_rooms:



if __name__ == "__main__":

    main()