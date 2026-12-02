
from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

# Create Demo Admin Account
def create_admin():
    

    conn = sqlite3.connect("database/rams.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO users
        (name, phone, email, password_hash, role)
        VALUES (?, ?, ?, ?, ?)
    """, (
        "Admin",
        "9999999999",
        "admin@rams.com",
        generate_password_hash("admin123"),
        "admin"
    ))

    conn.commit()
    conn.close()


create_admin()
# Create Demo Mechanic Accounts
def create_mechanic_accounts():

    conn = sqlite3.connect("database/rams.db")
    cursor = conn.cursor()

    mechanics = [
        ("Rahul Sharma", "9000000001", "rahul@rams.com"),
        ("Amit Das", "9000000002", "amit@rams.com"),
        ("Suman Roy", "9000000003", "suman@rams.com")
    ]

    for name, phone, email in mechanics:

        cursor.execute("""
            INSERT OR IGNORE INTO users
            (name, phone, email, password_hash, role)
            VALUES (?, ?, ?, ?, ?)
        """, (
            name,
            phone,
            email,
            generate_password_hash("mechanic123"),
            "mechanic"
        ))

    conn.commit()
    conn.close()


create_mechanic_accounts()

app = Flask(__name__)
app.secret_key = "rams_demo_secret_key"


@app.route("/")
def home():
    return render_template("index.html")


# User Registration
@app.route("/register", methods=["GET", "POST"])
def register():

    message = ""

    if request.method == "POST":

        name = request.form["name"]
        phone = request.form["phone"]
        email = request.form["email"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        conn = sqlite3.connect("database/rams.db")
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO users (name, phone, email, password_hash)
                VALUES (?, ?, ?, ?)
            """, (name, phone, email, hashed_password))

            conn.commit()
            message = "Registration successful!"

        except sqlite3.IntegrityError:
            message = "This email is already registered."

        finally:
            conn.close()

    return render_template("register.html", message=message)


# Login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database/rams.db")
        cursor = conn.cursor()

        cursor.execute("""
            SELECT user_id, name, password_hash, role
            FROM users
            WHERE email = ?
        """, (email,))

        user = cursor.fetchone()

        if user and check_password_hash(user[2], password):

            session["user_id"] = user[0]
            session["user_name"] = user[1]
            session["role"] = user[3]

            if user[3] == "admin":
                conn.close()
                return redirect(url_for("admin_dashboard"))

            elif user[3] == "mechanic":

                cursor.execute("""
                    SELECT mechanic_id FROM mechanics
                    WHERE phone = ?
                """, (None,))

                cursor.execute("""
                    SELECT mechanic_id FROM mechanics
                    WHERE name = ?
                """, (user[1],))

                mechanic = cursor.fetchone()
                conn.close()

                if mechanic:
                    session["mechanic_id"] = mechanic[0]
                    return redirect(url_for("mechanic_dashboard"))

                return "Mechanic record not found!"

            else:
                conn.close()
                return redirect(url_for("dashboard"))

        conn.close()
        return "Invalid Email or Password!"

    return render_template("login.html")
# User Dashboard
@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        name=session["user_name"]
    )



# Add Vehicle
@app.route("/add_vehicle", methods=["GET", "POST"])
def add_vehicle():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        vehicle_number = request.form["vehicle_number"]
        vehicle_type = request.form["vehicle_type"]
        model = request.form["model"]

        conn = sqlite3.connect("database/rams.db")
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO vehicles
            (user_id, vehicle_number, vehicle_type, model)
            VALUES (?, ?, ?, ?)
        """, (
            session["user_id"],
            vehicle_number,
            vehicle_type,
            model
        ))

        conn.commit()
        conn.close()

        return render_template(
            "success.html",
            message="Vehicle Added Successfully!"
        )

    return render_template("add_vehicle.html", message="")


# Request Assistance
@app.route("/request_assistance", methods=["GET", "POST"])
def request_assistance():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database/rams.db")
    cursor = conn.cursor()

    if request.method == "POST":

        vehicle_id = request.form["vehicle_id"]
        problem = request.form["problem"]
        location = request.form["location"]

        cursor.execute("""
            INSERT INTO assistance_requests
            (user_id, vehicle_id, problem, location)
            VALUES (?, ?, ?, ?)
        """, (
            session["user_id"],
            vehicle_id,
            problem,
            location
        ))

        conn.commit()
        conn.close()

        return render_template(
            "success.html",
            message="Assistance Request Submitted Successfully!"
        )

    cursor.execute(
        "SELECT * FROM vehicles WHERE user_id = ?",
        (session["user_id"],)
    )

    vehicles = cursor.fetchall()

    conn.close()

    return render_template(
        "request_assistance.html",
        vehicles=vehicles,
        message=""
    )


# Track Request
@app.route("/track_request")
def track_request():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database/rams.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT request_id, problem, location, status
        FROM assistance_requests
        WHERE user_id = ?
        ORDER BY request_id DESC
    """, (session["user_id"],))

    requests = cursor.fetchall()

    conn.close()

    return render_template(
        "track_request.html",
        requests=requests
    )
# Cancel Request
@app.route("/cancel_request/<int:request_id>")
def cancel_request(request_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database/rams.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE assistance_requests
        SET status = 'Cancelled'
        WHERE request_id = ?
        AND user_id = ?
        AND status = 'Pending'
    """, (request_id, session["user_id"]))

    conn.commit()
    conn.close()

    return redirect(url_for("track_request"))

# Admin Dashboard
@app.route("/admin")
def admin_dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database/rams.db")
    cursor = conn.cursor()

    # Check Admin Role
    cursor.execute(
        "SELECT role FROM users WHERE user_id = ?",
        (session["user_id"],)
    )

    user = cursor.fetchone()

    if not user or user[0] != "admin":
        conn.close()
        return "Access Denied! Admin Only."

    # Fetch All Assistance Requests
    cursor.execute("""
        SELECT request_id, problem, location, status
        FROM assistance_requests
        ORDER BY request_id DESC
    """)

    requests = cursor.fetchall()

    # Fetch Mechanics
    cursor.execute("""
        SELECT mechanic_id, name
        FROM mechanics
        WHERE availability = 'Available'
    """)

    mechanics = cursor.fetchall()

    conn.close()

    return render_template(
        "admin.html",
        requests=requests,
        mechanics=mechanics
    )

# Assign Mechanic
@app.route("/assign_mechanic/<int:request_id>", methods=["POST"])
def assign_mechanic(request_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database/rams.db")
    cursor = conn.cursor()

    # Check Admin Role
    cursor.execute(
        "SELECT role FROM users WHERE user_id = ?",
        (session["user_id"],)
    )

    user = cursor.fetchone()

    if not user or user[0] != "admin":
        conn.close()
        return "Access Denied! Admin Only."

    mechanic_id = request.form["mechanic_id"]

    # Verify Mechanic
    cursor.execute("""
        SELECT mechanic_id FROM mechanics
        WHERE mechanic_id = ? AND availability = 'Available'
    """, (mechanic_id,))

    mechanic = cursor.fetchone()

    if not mechanic:
        conn.close()
        return "Invalid Mechanic!"

    # Assign Only Pending Requests
    cursor.execute("""
        UPDATE assistance_requests
        SET mechanic_id = ?, status = 'Assigned'
        WHERE request_id = ? AND status = 'Pending'
    """, (mechanic_id, request_id))

    conn.commit()
    conn.close()

    return redirect(url_for("admin_dashboard"))
# Accept Request
@app.route("/accept_request/<int:request_id>", methods=["POST"])
def accept_request(request_id):

    if "user_id" not in session or session.get("role") != "mechanic":
        return redirect(url_for("login"))

    mechanic_id = session.get("mechanic_id")

    conn = sqlite3.connect("database/rams.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE assistance_requests
        SET status = 'Accepted'
        WHERE request_id = ?
        AND mechanic_id = ?
        AND status = 'Assigned'
    """, (request_id, mechanic_id))

    conn.commit()
    conn.close()

    return redirect(url_for("mechanic_dashboard"))

# Mechanic Dashboard
@app.route("/mechanic_dashboard")
def mechanic_dashboard():

    if "user_id" not in session or session.get("role") != "mechanic":
        return redirect(url_for("login"))

    mechanic_id = session.get("mechanic_id")

    conn = sqlite3.connect("database/rams.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT request_id, problem, location, status
        FROM assistance_requests
        WHERE mechanic_id = ?
        ORDER BY request_id DESC
    """, (mechanic_id,))

    requests = cursor.fetchall()

    conn.close()

    return render_template("mechanic.html", requests=requests)
# Payment
# Payment
@app.route("/payment", methods=["GET", "POST"])
def payment():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database/rams.db")
    cursor = conn.cursor()

    if request.method == "POST":

        request_id = request.form["request_id"]
        method = request.form["payment_method"]

        try:
            amount = float(request.form["amount"])
        except ValueError:
            conn.close()
            return "Invalid Amount!"

        if amount <= 0 or method not in ["Cash", "UPI Demo"]:
            conn.close()
            return "Invalid Payment Details!"

        cursor.execute("""
            SELECT request_id
            FROM assistance_requests
            WHERE request_id = ?
            AND user_id = ?
            AND status = 'Accepted'
        """, (request_id, session["user_id"]))

        valid_request = cursor.fetchone()

        if not valid_request:
            conn.close()
            return "Invalid Request!"

        cursor.execute("""
            SELECT payment_id FROM payments
            WHERE request_id = ?
        """, (request_id,))

        if cursor.fetchone():
            conn.close()
            return "Payment Already Submitted!"

        cursor.execute("""
            INSERT INTO payments
            (request_id, amount, payment_method, payment_status)
            VALUES (?, ?, ?, 'Successful')
        """, (request_id, amount, method))

        conn.commit()
        conn.close()

        return render_template("success.html", message="Demo Payment Submitted Successfully!")

    cursor.execute("""
        SELECT request_id
        FROM assistance_requests
        WHERE user_id = ?
        AND status = 'Accepted'
        AND request_id NOT IN (
            SELECT request_id FROM payments
        )
    """, (session["user_id"],))

    requests = cursor.fetchall()
    conn.close()

    return render_template("payment.html", requests=requests)
# Feedback

# Feedback
@app.route("/feedback", methods=["GET", "POST"])
def feedback():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database/rams.db")
    cursor = conn.cursor()

    if request.method == "POST":

        request_id = request.form["request_id"]
        rating = request.form["rating"]
        comments = request.form["comments"]

        if not rating.isdigit() or int(rating) < 1 or int(rating) > 5:
            conn.close()
            return "Invalid Rating!"

        cursor.execute("""
            SELECT request_id FROM assistance_requests
            WHERE request_id = ?
            AND user_id = ?
            AND status = 'Accepted'
        """, (request_id, session["user_id"]))

        valid_request = cursor.fetchone()

        if not valid_request:
            conn.close()
            return "Invalid Request!"

        cursor.execute("""
            SELECT feedback_id FROM feedback
            WHERE request_id = ?
            AND user_id = ?
        """, (request_id, session["user_id"]))

        if cursor.fetchone():
            conn.close()
            return "Feedback Already Submitted!"

        cursor.execute("""
            INSERT INTO feedback
            (user_id, request_id, rating, comments)
            VALUES (?, ?, ?, ?)
        """, (session["user_id"], request_id, rating, comments))

        conn.commit()
        conn.close()

        return render_template(
            "success.html",
            message="Feedback Submitted Successfully!"
        )

    cursor.execute("""
        SELECT request_id
        FROM assistance_requests
        WHERE user_id = ?
        AND status = 'Accepted'
        AND request_id NOT IN (
            SELECT request_id FROM feedback
            WHERE user_id = ?
        )
    """, (session["user_id"], session["user_id"]))

    requests = cursor.fetchall()
    conn.close()

    return render_template("feedback.html", requests=requests)

# Logout
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
