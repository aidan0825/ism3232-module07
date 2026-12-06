# app.py
# Author: Aidan Duffie

import streamlit as st

from agent import SupportChatbot
from database import create_tables
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import RestaurantTools

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    """Return the selected model."""
    if choice == KEYWORDS_ONLY:
        return KeywordModel()
    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def show(text):
    """Display text without interpreting prices as math."""
    st.markdown(text.replace("$", "\\$"))


create_tables(DB_FILE)
st.title("Aidan's Bar and Grill")

choice = st.sidebar.radio("Model", [COURSE_MODEL, KEYWORDS_ONLY])

st.sidebar.caption(
    "If Ollama is not running, keyword rules answer instead. "
    "They can look things up but cannot file reservation changes."
)

if "bot" not in st.session_state:
    tools = RestaurantTools(DB_FILE)
    st.session_state.bot = SupportChatbot("Bobby", INSTRUCTIONS, tools, KeywordModel())

bot = st.session_state.bot
bot.model = make_model(choice)

chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

with chat_tab:
    for message in bot.history:
        if message["role"] != "tool":
            with st.chat_message(message["role"]):
                show(message["content"])

    user_message = st.chat_input(
        "Ask Bobby about menu items, reservations or reservation changes"
    )

    if user_message:
        with st.spinner("Bobby is thinking..."):
            bot.respond(user_message)
        st.rerun()


from database import (
    all_reservations,
    approve_request,
    menu_item_names,
    query_all,
    reject_request,
    reservations_by_status,
    set_menu_price,
    waiting_requests,
)

with staff_tab:
    if "notice" in st.session_state:
        st.success(st.session_state.notice)
        del st.session_state.notice

    st.subheader("Waiting for approval")
    waiting = waiting_requests(DB_FILE)

    if waiting == []:
        st.write("Nothing is waiting.")

    for request in waiting:
        number = request["number"]
        text_col, approve_col, reject_col = st.columns([4, 1, 1])

        text_col.text(
            f"Request {number}: {request['reservation_id']} to "
            f"{request['new_reservation_date']} at "
            f"{request['new_reservation_time']}"
        )

        if approve_col.button("Approve", key=f"approve{number}"):
            st.session_state.notice = approve_request(DB_FILE, number)
            st.rerun()

        if reject_col.button("Reject", key=f"reject{number}"):
            st.session_state.notice = reject_request(DB_FILE, number)
            st.rerun()

    st.subheader("Reservations")
    st.dataframe(all_reservations(DB_FILE))

    st.subheader("Reservations by status")
    st.dataframe(reservations_by_status(DB_FILE))

    st.subheader("Menu items")
    st.dataframe(query_all(DB_FILE, "SELECT * FROM menu_items"))

    st.subheader("Update menu price")
    with st.form("update_price"):
        name = st.selectbox("Menu item", menu_item_names(DB_FILE))
        price = st.number_input("New price", min_value=0.0, step=0.01)

        if st.form_submit_button("Save"):
            set_menu_price(DB_FILE, name, price)
            st.session_state.notice = f"{name} now costs ${price:.2f}."
            st.rerun()


from database import (
    all_reservations,
    approve_request,
    menu_item_names,
    query_all,
    reject_request,
    reservations_by_status,
    set_menu_price,
    waiting_requests,
)

with staff_tab:
    if "notice" in st.session_state:
        st.success(st.session_state.notice)
        del st.session_state.notice

    st.subheader("Waiting for approval")
    waiting = waiting_requests(DB_FILE)

    if waiting == []:
        st.write("Nothing is waiting.")

    for request in waiting:
        number = request["number"]
        text_col, approve_col, reject_col = st.columns([4, 1, 1])

        text_col.text(
            f"Request {number}: {request['reservation_id']} to "
            f"{request['new_reservation_date']} at "
            f"{request['new_reservation_time']}"
        )

        if approve_col.button("Approve", key=f"approve{number}"):
            st.session_state.notice = approve_request(DB_FILE, number)
            st.rerun()

        if reject_col.button("Reject", key=f"reject{number}"):
            st.session_state.notice = reject_request(DB_FILE, number)
            st.rerun()

    st.subheader("Reservations")
    st.dataframe(all_reservations(DB_FILE))

    st.subheader("Reservations by status")
    st.dataframe(reservations_by_status(DB_FILE))

    st.subheader("Menu items")
    st.dataframe(query_all(DB_FILE, "SELECT * FROM menu_items"))

    st.subheader("Update menu price")
    with st.form("update_price"):
        name = st.selectbox("Menu item", menu_item_names(DB_FILE))
        price = st.number_input("New price", min_value=0.0, step=0.01)

        if st.form_submit_button("Save"):
            set_menu_price(DB_FILE, name, price)
            st.session_state.notice = f"{name} now costs ${price:.2f}."
            st.rerun()
