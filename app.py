from flask import Flask, request, redirect, render_template_string
import sqlite3
from datetime import datetime

app = Flask(__name__)

# ---------- DATABASE ----------
def get_db():
    return sqlite3.connect("attendance.db")

conn = get_db()
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    emp_id TEXT,
    emp_name TEXT,
    date TEXT,
    time TEXT,
    status TEXT
)
""")
conn.commit()
conn.close()

# ---------- LOGIN ----------
login_html = """
<h2>Login</h2>
<form method="post">
Username: <input name="username"><br><br>
Password: <input name="password" type="password"><br><br>
<button type="submit">Login</button>
</form>
<p style="color:red;">{{msg}}</p>
"""

@app.route("/", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        if user == "admin" and pwd == "admin123":
            return redirect("/admin")
        elif pwd == "1234":
            return redirect("/employee")
        else:
            msg = "Invalid login"

    return render_template_string(login_html, msg=msg)

# ---------- EMPLOYEE ----------
employee_html = """
<h2>Employee Attendance</h2>
<form method="post">
Employee ID: <input name="emp_id"><br><br>
Employee Name: <input name="emp_name"><br><br>
<button name="action" value="IN">Punch IN</button>
<button name="action" value="OUT">Punch OUT</button>
</form>
<p>{{msg}}</p>
<a href="/">Logout</a>
"""

@app.route("/employee", methods=["GET", "POST"])
def employee():
    msg = ""
    if request.method == "POST":
        emp_id = request.form["emp_id"]
        emp_name = request.form["emp_name"]
        status = request.form["action"]

        now = datetime.now()
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO attendance (emp_id, emp_name, date, time, status) VALUES (?, ?, ?, ?, ?)",
            (emp_id, emp_name, now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S"), status)
        )
        conn.commit()
        conn.close()

        msg = f"Attendance {status} recorded"

    return render_template_string(employee_html, msg=msg)

# ---------- ADMIN ----------
admin_html = """
<h2>Admin Attendance Report</h2>
<table border="1">
<tr>
<th>Emp ID</th><th>Name</th><th>Date</th><th>Time</th><th>Status</th>
</tr>
{% for r in rows %}
<tr>
<td>{{r[0]}}</td><td>{{r[1]}}</td><td>{{r[2]}}</td><td>{{r[3]}}</td><td>{{r[4]}}</td>
</tr>
{% endfor %}
</table>
<br>
<a href="/">Logout</a>
"""

@app.route("/admin")
def admin():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT emp_id, emp_name, date, time, status FROM attendance")
    rows = cur.fetchall()
    conn.close()
    return render_template_string(admin_html, rows=rows)

# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)

if __name__ == "__main__":
    app.run()
