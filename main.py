# main.py
# Author: Aidan Steinberg

from agent import SupportChatbot
from database import (
    all_reservations,
    approve_request,
    create_tables,
    reject_request,
    waiting_requests,
)
from keyword_model import KeywordModel
from settings import DB_FILE, INSTRUCTIONS
from tools import RestaurantTools

create_tables(DB_FILE)

bot = SupportChatbot(
    "Bobby",
    INSTRUCTIONS,
    RestaurantTools(DB_FILE),
    KeywordModel(),
)

print("Welcome to Aidan's Bar and Grill!")
print("Type a message, or type quit to stop.")

user_message = input("You: ")

while user_message != "quit":
    print(f"{bot.name}: {bot.respond(user_message)}")
    user_message = input("You: ")

print(f"Messages in this conversation: {len(bot.history)}")

print("Staff review")

for request in waiting_requests(DB_FILE):
    number = request["number"]

    print(
        f"Request {number}: {request['reservation_id']} "
        f"to {request['new_reservation_date']} "
        f"at {request['new_reservation_time']}"
    )

    answer = input("Approve? yes or no: ")

    if answer == "yes":
        print(approve_request(DB_FILE, number))
    elif answer == "no":
        print(reject_request(DB_FILE, number))
    else:
        print(f"Request {number} is still waiting.")

print("Current reservations:")

for reservation in all_reservations(DB_FILE):
    print(
        reservation["reservation_id"],
        reservation["reservation_date"],
        reservation["reservation_time"],
    )
