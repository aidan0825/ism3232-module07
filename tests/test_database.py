import database


def make_db(tmp_path):
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert len(database.all_reservations(db_file)) == 6


def test_find_reservation_needs_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_reservation(db_file, "R101")["status"] == "confirmed"
    assert database.find_reservation(db_file, "R10") is None


def test_sql_in_reservation_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_reservation(db_file, "R101' OR '1'='1") is None


def test_find_menu_item(tmp_path):
    db_file = make_db(tmp_path)
    item = database.find_menu_item(db_file, "Classic Burger")
    assert item["price"] == 15.99
    assert item["available"] == 1


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)
    number = database.add_change_request(db_file, "R101", "2026-12-10", "18:00")
    assert number == 1
    assert database.find_request(db_file, number)["status"] == "waiting"
    assert (
        database.find_reservation(db_file, "R101")["reservation_date"] == "2026-12-05"
    )


def test_approve_changes_reservation_once(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "R101", "2026-12-10", "18:00")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    reservation = database.find_reservation(db_file, "R101")
    assert reservation["reservation_date"] == "2026-12-10"
    assert reservation["reservation_time"] == "18:00"
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "R101", "2026-12-10", "18:00")
    assert database.reject_request(db_file, 1) == "Request 1 rejected."
    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."
    reservation = database.find_reservation(db_file, "R101")
    assert reservation["reservation_date"] == "2026-12-05"
    assert reservation["reservation_time"] == "19:00"
    assert database.waiting_requests(db_file) == []


def test_reservations_by_status(tmp_path):
    db_file = make_db(tmp_path)
    assert database.reservations_by_status(db_file) == [
        {"status": "confirmed", "reservations": 6},
    ]


def test_set_menu_price(tmp_path):
    db_file = make_db(tmp_path)
    database.set_menu_price(db_file, "Classic Burger", 17.99)
    assert database.find_menu_item(db_file, "Classic Burger")["price"] == 17.99


def test_set_menu_price_leaves_other_items(tmp_path):
    db_file = make_db(tmp_path)
    database.set_menu_price(db_file, "Classic Burger", 17.99)
    assert database.find_menu_item(db_file, "Ribeye Steak")["price"] == 29.99
