# tools.py
# Author: Aidan Duffie

import database


class RestaurantTools:
    def __init__(self, db_file):
        self.db_file = db_file

    def tool_list(self):
        return [
            self.look_up_reservation,
            self.look_up_menu_item,
            self.request_reservation_change,
            self.check_request,
        ]

    def look_up_reservation(self, reservation_id):
        """Look up an existing reservation.

        Args:
            reservation_id: The reservation ID, like R101.
        """
        for word in reservation_id.upper().split():
            reservation = database.find_reservation(self.db_file, word.strip("?.!,"))
            if reservation is not None:
                return (
                    f"Reservation {reservation['reservation_id']} is "
                    f"{reservation['status']} for "
                    f"{reservation['reservation_date']} at "
                    f"{reservation['reservation_time']} "
                    f"for {reservation['party_size']} guests."
                )
        return "No reservation with that ID was found."

    def look_up_menu_item(self, name):
        """Check the price and availability of a menu item.

        Args:
            name: The menu item name, like Classic Burger.
        """
        for item_name in database.menu_item_names(self.db_file):
            if item_name.lower() in name.lower():
                item = database.find_menu_item(self.db_file, item_name)
                availability = "available" if item["available"] else "unavailable"
                return (
                    f"{item['name']} costs ${item['price']:.2f}, "
                    f"is in the {item['category']} category, "
                    f"and is currently {availability}."
                )
        return "That menu item was not found."

    def request_reservation_change(
        self, reservation_id, new_reservation_date, new_reservation_time
    ):
        """Request a reservation change for staff approval.

        Args:
            reservation_id: The existing reservation ID.
            new_reservation_date: The requested new date.
            new_reservation_time: The requested new time.
        """
        reservation_id = reservation_id.upper()

        if database.find_reservation(self.db_file, reservation_id) is None:
            return "No reservation with that ID was found."

        number = database.add_change_request(
            self.db_file,
            reservation_id,
            new_reservation_date,
            new_reservation_time,
        )

        return (
            f"Request {number} was sent to staff. Your reservation has not changed yet."
        )

    def check_request(self, number):
        """Check the status of a reservation change request.

        Args:
            number: The request number.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 3."
        except OverflowError:
            return f"There is no request {number}."

        if request is None:
            return f"There is no request {number}."

        reservation_id = request["reservation_id"]

        if request["status"] == "waiting":
            return (
                f"Request {number} for reservation "
                f"{reservation_id} is waiting for staff."
            )

        return (
            f"Request {number} for reservation "
            f"{reservation_id} was {request['status']}."
        )

    def run(self, name, arguments, history):
        if name == "look_up_reservation":
            reservation_id = self.clean(arguments, "reservation_id")

            if reservation_id == "":
                return "The reservation ID is missing."

            if not self.customer_said(history, reservation_id):
                return "The customer has not given that reservation ID."

            return self.look_up_reservation(reservation_id)

        if name == "look_up_menu_item":
            item = self.clean(arguments, "name")

            if item == "":
                return "The menu item name is missing."

            return self.look_up_menu_item(item)

        if name == "request_reservation_change":
            reservation_id = self.clean(arguments, "reservation_id")
            new_date = self.clean(arguments, "new_reservation_date")
            new_time = self.clean(arguments, "new_reservation_time")

            if reservation_id == "" or new_date == "" or new_time == "":
                return "The reservation ID, new date and new time are required."

            if not self.customer_said(history, reservation_id):
                return "The customer has not given that reservation ID."

            if not self.customer_said(history, new_date):
                return "The customer has not given that date."

            if not self.customer_said(history, new_time):
                return "The customer has not given that time."

            return self.request_reservation_change(reservation_id, new_date, new_time)

        if name == "check_request":
            number = self.clean(arguments, "number")

            if number == "":
                return "The request number is missing."

            if not self.customer_said(history, number):
                return "The customer has not given that request number."

            return self.check_request(number)

        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return an argument as text without extra spaces."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return lowercase whole words without surrounding punctuation."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed the text."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
