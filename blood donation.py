from flask import Flask, render_template_string, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)

# ---- DATABASE SETUP ----
def init_db():
    conn = sqlite3.connect('blood_donation.db')
    c = conn.cursor()
    # Donors Table
    c.execute('''CREATE TABLE IF NOT EXISTS donors (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    email TEXT,
                    blood_group TEXT,
                    last_donation TEXT
                )''')
    # Inventory Table
    c.execute('''CREATE TABLE IF NOT EXISTS inventory (
                    blood_group TEXT PRIMARY KEY,
                    units INTEGER
                )''')
    # Camps Table
    c.execute('''CREATE TABLE IF NOT EXISTS camps (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT,
                    location TEXT
                )''')
    conn.commit()
    conn.close()

init_db()

# ---- HTML TEMPLATE (inline, no CSS) ----
TEMPLATE = """
<h1>Blood Donation Camp Organizer</h1>

<h2>Add Donor</h2>
<form method="POST" action="/add_donor">
    Name: <input type="text" name="name"><br>
    Email: <input type="text" name="email"><br>
    Blood Group: <input type="text" name="blood_group"><br>
    Last Donation Date (YYYY-MM-DD): <input type="text" name="last_donation"><br>
    <input type="submit" value="Add Donor">
</form>

<h2>Search Donors by Blood Group</h2>
<form method="GET" action="/search">
    Blood Group: <input type="text" name="blood_group">
    <input type="submit" value="Search">
</form>

<h2>Add Camp</h2>
<form method="POST" action="/add_camp">
    Date (YYYY-MM-DD): <input type="text" name="date"><br>
    Location: <input type="text" name="location"><br>
    <input type="submit" value="Add Camp">
</form>

<h2>Send Dummy Reminders</h2>
<form method="POST" action="/send_reminders">
    <input type="submit" value="Send Reminders">
</form>

<hr>
<h3>All Donors</h3>
<ul>
{% for donor in donors %}
    <li>{{ donor[1] }} - {{ donor[3] }} - Last Donation: {{ donor[4] }}</li>
{% endfor %}
</ul>

<h3>All Camps</h3>
<ul>
{% for camp in camps %}
    <li>{{ camp[1] }} at {{ camp[2] }}</li>
{% endfor %}
</ul>
"""

# ---- ROUTES ----
@app.route("/")
def home():
    conn = sqlite3.connect('blood_donation.db')
    c = conn.cursor()
    c.execute("SELECT * FROM donors")
    donors = c.fetchall()
    c.execute("SELECT * FROM camps")
    camps = c.fetchall()
    conn.close()
    return render_template_string(TEMPLATE, donors=donors, camps=camps)

@app.route("/add_donor", methods=["POST"])
def add_donor():
    name = request.form["name"]
    email = request.form["email"]
    blood_group = request.form["blood_group"]
    last_donation = request.form["last_donation"]
    conn = sqlite3.connect('blood_donation.db')
    c = conn.cursor()
    c.execute("INSERT INTO donors (name, email, blood_group, last_donation) VALUES (?, ?, ?, ?)",
              (name, email, blood_group, last_donation))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/search")
def search():
    blood_group = request.args.get("blood_group")
    conn = sqlite3.connect('blood_donation.db')
    c = conn.cursor()
    c.execute("SELECT * FROM donors WHERE blood_group = ?", (blood_group,))
    donors = c.fetchall()
    conn.close()
    return f"<h1>Search Results for {blood_group}</h1>" + "<br>".join([d[1] for d in donors]) + "<br><a href='/'>Back</a>"

@app.route("/add_camp", methods=["POST"])
def add_camp():
    date = request.form["date"]
    location = request.form["location"]
    conn = sqlite3.connect('blood_donation.db')
    c = conn.cursor()
    c.execute("INSERT INTO camps (date, location) VALUES (?, ?)", (date, location))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/send_reminders", methods=["POST"])
def send_reminders():
    conn = sqlite3.connect('blood_donation.db')
    c = conn.cursor()
    c.execute("SELECT name, email FROM donors")
    donors = c.fetchall()
    conn.close()
    for donor in donors:
        print(f"Reminder sent to {donor[0]} at {donor[1]}")  # Dummy print
    return "<h1>Dummy reminders sent! Check your terminal.</h1><a href='/'>Back</a>"

if __name__ == "__main__":
    app.run(debug=True)

