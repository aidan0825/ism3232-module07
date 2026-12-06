# database.py
# Author: Aidan Duffie

import sqlite3


def query_all(db_file, sql, values=()):
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_reservation(db_file, reservation_id):
    return query_one(
        db_file,
        "SELECT * FROM reservations WHERE reservation_id = ?",
        (reservation_id,),
    )


def find_menu_item(db_file, name):
    return query_one(
        db_file,
        "SELECT * FROM menu_items WHERE LOWER(name) = LOWER(?)",
        (name,),
    )


def menu_item_names(db_file):
    rows = query_all(db_file, "SELECT name FROM menu_items")
    return [row["name"] for row in rows]


def add_change_request(db_file, reservation_id, new_date, new_time):
    return change(
        db_file,
        """INSERT INTO change_requests
        (reservation_id, new_reservation_date, new_reservation_time)
        VALUES (?, ?, ?)""",
        (reservation_id, new_date, new_time),
    )


def find_request(db_file, number):
    return query_one(
        db_file,
        "SELECT * FROM change_requests WHERE number = ?",
        (number,),
    )


def waiting_requests(db_file):
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = ?",
        ("waiting",),
    )


def approve_request(db_file, number):
    request = find_request(db_file, number)

    if request is None:
        return f"There is no request {number}."

    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."

    with sqlite3.connect(db_file) as conn:
        conn.execute(
            """UPDATE reservations
            SET reservation_date = ?, reservation_time = ?
            WHERE reservation_id = ?""",
            (
                request["new_reservation_date"],
                request["new_reservation_time"],
                request["reservation_id"],
            ),
        )
        conn.execute(
            "UPDATE change_requests SET status = ? WHERE number = ?",
            ("approved", number),
        )

    return f"Request {number} approved."


def reject_request(db_file, number):
    request = find_request(db_file, number)

    if request is None:
        return f"There is no request {number}."

    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."

    change(
        db_file,
        "UPDATE change_requests SET status = ? WHERE number = ?",
        ("rejected", number),
    )

    return f"Request {number} rejected."


def all_reservations(db_file):
    return query_all(db_file, "SELECT * FROM reservations")


def reservations_by_status(db_file):
    """Count reservations by status."""
    return query_all(
        db_file,
        "SELECT status, COUNT(*) AS reservations "
        "FROM reservations GROUP BY status ORDER BY status",
    )


def set_menu_price(db_file, name, price):
    """Update the price of a menu item."""
    change(
        db_file,
        "UPDATE menu_items SET price = ? WHERE name = ?",
        (price, name),
    )


def reset_database(db_file):
    """Reset the database to its original sample data."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS menu_items")
    conn.execute("DROP TABLE IF EXISTS reservations")
    conn.commit()
    conn.close()
    create_tables(db_file)
