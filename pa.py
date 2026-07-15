from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from datetime import datetime
import pickle
import os

app = Flask(__name__)
app.secret_key = "project123"

DATABASE = "project.db"

# ---------------- DATABASE ---------------- #

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS projects(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_name TEXT,
        manager TEXT,
        start_date TEXT,
        end_date TEXT,
        status TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS tasks(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER,
        task_name TEXT,
        assigned_to TEXT,
        deadline TEXT,
        status TEXT
    )
    """)

    conn.commit()
    conn.close()

create_tables()

# ---------------- AI MODEL ---------------- #

model = None

if os.path.exists("project_risk_model.pkl"):
    model = pickle.load(open("project_risk_model.pkl", "rb"))

risk_level = {
    0: "Low Risk",
    1: "Medium Risk",
    2: "High Risk"
}

# ---------------- HOME ---------------- #

@app.route("/")
def home():
    return redirect("/login")

# ---------------- REGISTER ---------------- #

@app.route("/register", methods=["GET","POST"])
def register():

    if request.method=="POST":

        name=request.form["name"]
        email=request.form["email"]
        password=request.form["password"]

        conn=get_db()
        c=conn.cursor()

        try:
            c.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                      (name,email,password))
            conn.commit()
            flash("Registration Successful")
            return redirect("/login")

        except:
            flash("Email Already Exists")

        conn.close()

    return render_template("register.html")

# ---------------- LOGIN ---------------- #

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method=="POST":

        email=request.form["email"]
        password=request.form["password"]

        conn=get_db()

        user=conn.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email,password)
        ).fetchone()

        conn.close()

        if user:
            session["user"]=user["name"]
            return redirect("/dashboard")

        flash("Invalid Login")

    return render_template("login.html")

# ---------------- LOGOUT ---------------- #

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")

# ---------------- DASHBOARD ---------------- #

@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    conn=get_db()

    project_count=conn.execute(
        "SELECT COUNT(*) FROM projects"
    ).fetchone()[0]

    task_count=conn.execute(
        "SELECT COUNT(*) FROM tasks"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        projects=project_count,
        tasks=task_count,
        user=session["user"]
    )

# ---------------- PROJECTS ---------------- #

@app.route("/projects")
def projects():

    conn=get_db()

    data=conn.execute(
        "SELECT * FROM projects"
    ).fetchall()

    conn.close()

    return render_template("projects.html",projects=data)

# ---------------- ADD PROJECT ---------------- #

@app.route("/add_project",methods=["GET","POST"])
def add_project():

    if request.method=="POST":

        name=request.form["project_name"]
        manager=request.form["manager"]
        start=request.form["start"]
        end=request.form["end"]
        status=request.form["status"]

        conn=get_db()

        conn.execute(
            """INSERT INTO projects
            (project_name,manager,start_date,end_date,status)
            VALUES(?,?,?,?,?)""",
            (name,manager,start,end,status)
        )

        conn.commit()
        conn.close()

        return redirect("/projects")

    return render_template("add_project.html")

# ---------------- DELETE PROJECT ---------------- #

@app.route("/delete_project/<int:id>")
def delete_project(id):

    conn=get_db()

    conn.execute(
        "DELETE FROM projects WHERE id=?",
        (id,)
    )

    conn.commit()

    conn.close()

    return redirect("/projects")


# ---------------- TASKS ---------------- #

@app.route("/tasks")
def tasks():

    conn=get_db()

    data=conn.execute(
        "SELECT * FROM tasks"
    ).fetchall()

    projects=conn.execute(
        "SELECT * FROM projects"
    ).fetchall()

    conn.close()

    return render_template(
        "tasks.html",
        tasks=data,
        projects=projects
    )
# ---------------- ADD TASK---------------- #
@app.route("/add_task", methods=["GET", "POST"])
def add_task():

    conn = get_db()

    projects = conn.execute(
        "SELECT * FROM projects"
    ).fetchall()

    if request.method == "POST":

        pid = request.form["project"]
        task = request.form["task"]
        emp = request.form["employee"]
        deadline = request.form["deadline"]
        status = request.form["status"]

        conn.execute(
            """
            INSERT INTO tasks
            (project_id, task_name, assigned_to, deadline, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (pid, task, emp, deadline, status)
        )

        conn.commit()
        conn.close()

        return redirect("/tasks")

    conn.close()

    return render_template(
        "add_task.html",
        projects=projects
    )
# ---------------- EDIT TASK---------------- #
@app.route("/edit_task/<int:id>", methods=["GET", "POST"])
def edit_task(id):
    conn = get_db()

    if request.method == "POST":
        task_name = request.form["task_name"]
        status = request.form["status"]
        deadline = request.form["deadline"]

        conn.execute(
            """
            UPDATE tasks
            SET task_name=?, status=?, deadline=?
            WHERE id=?
            """,
            (task_name, status, deadline, id)
        )

        conn.commit()
        conn.close()

        return redirect("/tasks")

    task = conn.execute(
        "SELECT * FROM tasks WHERE id=?",
        (id,)
    ).fetchone()

    conn.close()

    return render_template("edit_task.html", task=task)
# ---------------- DELETE TASK---------------- #
@app.route("/delete_task/<int:id>")
def delete_task(id):
    conn = get_db()

    conn.execute(
        "DELETE FROM tasks WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/tasks")
# ---------------- PROFILE---------------- #
@app.route("/profile", methods=["GET", "POST"])
def profile():

    if "user" not in session:
        return redirect("/login")

    conn = get_db()

    user = conn.execute(
        "SELECT * FROM users WHERE name=?",
        (session["user"],)
    ).fetchone()

    conn.close()

    return render_template("profile.html", user=user)
# ---------------- SETTINGS ---------------- #
@app.route("/settings", methods=["GET", "POST"])
def settings():

    if "user" not in session:
        return redirect("/login")

    conn = get_db()

    user = conn.execute(
        "SELECT * FROM users WHERE name=?",
        (session["user"],)
    ).fetchone()

    conn.close()

    return render_template("settings.html", user=user)
# ---------------- EDIT_PROJECT ---------------- #
@app.route("/edit_project/<int:id>", methods=["GET", "POST"])
def edit_project(id):

    conn = get_db()

    project = conn.execute(
        "SELECT * FROM projects WHERE id=?",
        (id,)
    ).fetchone()

    if request.method == "POST":

        conn.execute("""
        UPDATE projects
        SET project_name=?, manager=?, start_date=?, end_date=?, status=?
        WHERE id=?
        """,
        (
            request.form["project_name"],
            request.form["manager"],
            request.form["start"],
            request.form["end"],
            request.form["status"],
            id
        ))

        conn.commit()
        conn.close()

        return redirect("/projects")

    conn.close()

    return render_template("edit_project.html", project=project)

# ---------------- AI PREDICTION ---------------- #

@app.route("/predict",methods=["GET","POST"])
def predict():

    result=None

    if request.method=="POST":

        tasks=int(request.form["tasks"])
        team=int(request.form["team"])
        duration=int(request.form["duration"])

        if model:

            prediction=model.predict([[tasks,team,duration]])[0]

            result=risk_level[prediction]

        else:

            result="Model Not Found"

    return render_template(
        "predict.html",
        result=result
    )

# ---------------- REPORT ---------------- #

@app.route("/reports")
def reports():

    conn=get_db()

    projects=conn.execute(
        "SELECT * FROM projects"
    ).fetchall()

    tasks=conn.execute(
        "SELECT * FROM tasks"
    ).fetchall()

    conn.close()

    return render_template(
        "reports.html",
        projects=projects,
        tasks=tasks
    )

# ---------------- RUN ---------------- #

if __name__=="__main__":

    app.run(host="0.0.0.0", port=5000, debug=True)