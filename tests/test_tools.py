import database
from tools import RestaurantTools


def make_tools(tmp_path):
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return RestaurantTools(db_file)


def customer(text):
    return [{"role": "user", "content": text}]


def test_reservation_lookup_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)
    text = "Can you check reservation R101?"
    reply = tools.run(
        "look_up_reservation",
        {"reservation_id": text},
        customer(text),
    )
    assert "R101" in reply
    assert "confirmed" in reply


def test_menu_item_lookup(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_menu_item",
        {"name": "How much is the Classic Burger?"},
        customer("How much is the Classic Burger?"),
    )
    assert "$15.99" in reply


def test_reservation_change_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_reservation_change",
        {
            "reservation_id": "R101",
            "new_reservation_date": "2026-12-10",
            "new_reservation_time": "18:00",
        },
        customer("Change R101 to 2026-12-10 at 18:00"),
    )
    assert "sent to staff" in reply
    requests = database.waiting_requests(tools.db_file)
    assert len(requests) == 1
    assert requests[0]["status"] == "waiting"
    reservation = database.find_reservation(tools.db_file, "R101")
    assert reservation["reservation_date"] == "2026-12-05"


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("delete_reservation", {}, customer("Delete R101"))
    assert "There is no tool named" in reply


def test_missing_reservation_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_reservation",
        {},
        customer("Check my reservation"),
    )
    assert "missing" in reply


def test_made_up_reservation_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_reservation",
        {"reservation_id": "R102"},
        customer("Check reservation R101"),
    )
    assert "has not given that reservation ID" in reply


def test_made_up_date_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_reservation_change",
        {
            "reservation_id": "R101",
            "new_reservation_date": "2026-12-10",
            "new_reservation_time": "18:00",
        },
        customer("Please change reservation R101"),
    )
    assert "has not given that date" in reply
    assert database.waiting_requests(tools.db_file) == []
