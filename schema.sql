
-- Aidan's Bar & Grill Database
-- Reservations, menu items, and staff change requests

CREATE TABLE IF NOT EXISTS reservations (
    reservation_id TEXT PRIMARY KEY,
    customer TEXT NOT NULL,
    reservation_date TEXT NOT NULL,
    reservation_time TEXT NOT NULL,
    party_size INTEGER NOT NULL,
    status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS menu_items (
    name TEXT PRIMARY KEY,
    category TEXT NOT NULL,
    price REAL NOT NULL,
    available INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS change_requests (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    reservation_id TEXT NOT NULL,
    new_reservation_date TEXT NOT NULL,
    new_reservation_time TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);

-- Sample reservations

INSERT OR IGNORE INTO reservations
(reservation_id, customer, reservation_date, reservation_time, party_size, status)
VALUES
    ('R101', 'James Miller', '2026-12-05', '19:00', 4, 'confirmed'),
    ('R102', 'Sarah Johnson', '2026-12-05', '18:30', 2, 'confirmed'),
    ('R103', 'Michael Davis', '2026-12-06', '20:00', 6, 'confirmed'),
    ('R104', 'Emily Wilson', '2026-12-07', '17:30', 3, 'confirmed'),
    ('R105', 'Daniel Brown', '2026-12-08', '19:30', 5, 'confirmed'),
    ('R106', 'Olivia Taylor', '2026-12-09', '18:00', 2, 'confirmed');

-- Sample menu items

INSERT OR IGNORE INTO menu_items
(name, category, price, available)
VALUES
    ('Classic Burger', 'Entrees', 15.99, 1),
    ('Ribeye Steak', 'Entrees', 29.99, 1),
    ('Buffalo Wings', 'Appetizers', 13.99, 1),
    ('Chicken Tenders', 'Entrees', 12.99, 1),
    ('Caesar Salad', 'Salads', 10.99, 1),
    ('Loaded Nachos', 'Appetizers', 11.99, 0),
    ('French Fries', 'Sides', 4.99, 1),
    ('Chocolate Brownie', 'Desserts', 7.99, 1);

-- No sample change requests.
-- Requests are created by the assistant and approved by staff.
