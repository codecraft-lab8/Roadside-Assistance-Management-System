
import sqlite3

# Connect to the database
conn = sqlite3.connect("database/rams.db")

# Create a cursor
cursor = conn.cursor()

# Users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT DEFAULT 'user'
)
""")

# Vehicles table
cursor.execute("""
CREATE TABLE IF NOT EXISTS vehicles (
    vehicle_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    vehicle_number TEXT NOT NULL,
    vehicle_type TEXT,
    model TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
)
""")

# Mechanics table
cursor.execute("""
CREATE TABLE IF NOT EXISTS mechanics (
    mechanic_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT,
    availability TEXT DEFAULT 'Available'
)
""")

# Assistance requests table
cursor.execute("""
CREATE TABLE IF NOT EXISTS assistance_requests (
    request_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    vehicle_id INTEGER,
    problem TEXT NOT NULL,
    location TEXT NOT NULL,
    mechanic_id INTEGER,
    status TEXT DEFAULT 'Pending',
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id),
    FOREIGN KEY (mechanic_id) REFERENCES mechanics(mechanic_id)
)
""")

# Payments table
cursor.execute("""
CREATE TABLE IF NOT EXISTS payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id INTEGER,
    amount REAL,
    payment_method TEXT,
    payment_status TEXT DEFAULT 'Pending',
    FOREIGN KEY (request_id) REFERENCES assistance_requests(request_id)
)
""")

# Feedback table
cursor.execute("""
CREATE TABLE IF NOT EXISTS feedback (
    feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    request_id INTEGER,
    rating INTEGER,
    comments TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (request_id) REFERENCES assistance_requests(request_id)
)
""")
# Add Demo Mechanics
cursor.execute("""
INSERT INTO mechanics (name, phone, availability)
VALUES
('Rahul Sharma', '9000000001', 'Available'),
('Amit Das', '9000000002', 'Available'),
('Suman Roy', '9000000003', 'Available')
""")
# Save changes
conn.commit()

# Close connection
conn.close()

print("Database and tables created successfully!")
