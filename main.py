import sqlite3
from flask import Flask, render_template, request, redirect, url_for,abort,session,flash
from werkzeug.security import generate_password_hash,check_password_hash
from functools import wraps
from flask import jsonify
import os
from dotenv import load_dotenv
load_dotenv()
from openai import OpenAI
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY","dev-only-key")

def get_db():
    conn = sqlite3.connect("task_app.db")
    conn.row_factory = sqlite3.Row
    return conn

def login_required(f):
    @wraps(f)
    def wrapper(*args,**kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args,**kwargs)
    return wrapper


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS TASKS(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        done INTEGER,
        user_id INTEGER NOT NULL
        )
    """)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password_hash TEXT)"""
    )
    conn.commit()
    conn.close()

init_db()

@app.route("/", methods=["GET","POST"])
@login_required
def home():
    conn = get_db()
    if request.method == "POST":
        new_tasks = request.form.get("tasks","").strip()
        if new_tasks:
            conn.execute("INSERT INTO tasks (title , done, user_id) VALUES(?,?,?)", (new_tasks,0,session["user_id"]))
            conn.commit()
        conn.close()
        return redirect(url_for("home"))
    tasks=conn.execute("SELECT * FROM tasks WHERE user_id = ?", (session["user_id"],)).fetchall()
    conn.close()
    return render_template("index.html", tasks=tasks)

@app.route("/delete/<int:id>", methods=["POST"])
@login_required
def delete(id):
    conn = get_db()
    conn.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?",(id, session["user_id"]))
    conn.commit()
    conn.close()
    return redirect(url_for("home"))

@app.route("/done/<int:id>", methods=["POST"])
@login_required
def done(id):
    conn = get_db()
    conn.execute("UPDATE TASKS set done = 1 - done WHERE id = ? AND user_id = ?",(id, session["user_id"]))
    conn.commit()
    conn.close()
    return redirect(url_for("home"))

@app.route("/edit/<int:id>", methods=["GET","POST"])
@login_required
def edit(id):
    conn = get_db()
    if request.method == "POST":
        new_title = request.form.get("title")
        if new_title:
            conn.execute("UPDATE tasks SET title = ? WHERE id = ? AND user_id = ?",(new_title,id, session["user_id"]))
            conn.commit()
        conn.close()
        return redirect(url_for("home"))
    tasks = conn.execute("SELECT * FROM TASKS WHERE id = ? AND user_id = ?",(id, session["user_id"]) ).fetchone()
    conn.close()
    if tasks is None:
        abort(404)
    return render_template("edit.html" ,tasks=tasks)

@app.route("/api/tasks", methods=["GET"])
@login_required
def api_tasks():
    conn = get_db()
    tasks = conn.execute("SELECT * FROM tasks WHERE user_id = ?", (session["user_id"],)).fetchall()
    conn.close()
    return jsonify([dict(r) for r in tasks])


@app.route("/api/tasks/<int:id>")
@login_required
def api_task(id):
    conn = get_db()
    row = conn.execute("SELECT * FROM TASKS WHERE id = ? AND user_id = ?", (id, session["user_id"])).fetchone()
    conn.close()
    if row is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(dict(row))

@app.route("/register" ,methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username","").strip()
        password = request.form.get("password","")
        if not username or not password:
            flash("username ya password glt hai","error")
            return render_template("register.html")
        conn = get_db()
        try:
            conn.execute(" INSERT INTO users (username , password_hash) VALUES (?,?)"
                        ,(username,generate_password_hash(password)))
            conn.commit()
            flash("Register ho gya hai", "success")
        except sqlite3.IntegrityError:
            flash("username phele se enter hai","error")
            return render_template("register.html")

        finally:
            conn.close()
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login" , methods=["GET","POST"])
def login():
    if request.method=="POST":
        username = request.form.get("username","").strip()
        password= request.form.get("password","")
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE username =?", (username,)).fetchone()
        conn.close()
        if user and check_password_hash(user["password_hash"],password):
            session["user_id"] =user["id"]
            flash("Login ho gya hai","success")
            return redirect(url_for("home"))
        flash("user ya password  glt hai","error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("user_id",None)
    flash("logout ho gya hai","success")
    return redirect(url_for("login"))
        
@app.route("/ai", methods=["POST"])
@login_required
def ai():
    conn =get_db()
    tasks=conn.execute("SELECT * FROM tasks WHERE user_id = ?", (session["user_id"],)).fetchall()
    conn.close()
    if not tasks:
        flash("Task add karo !","error")
        return redirect(url_for("home"))

    titels = ", ".join(t["title"] for t in tasks)
    prompt = f"Ye mere tasks hai: {titels}. Inhe first priority mein rakho or choti choti advice do "

    try:
        client = OpenAI()
        response = client.responses.create(model="gpt-6.3-astra",input=prompt)
        ai_reply = response.output_text
    except Exception as e:
        print(e)
        flash("AI se koi jawab nhi mila hai !","error")
        ai_reply = None
    return render_template("index.html",tasks=tasks,ai_reply=ai_reply)

    


if __name__=="__main__":
    app.run(debug=True)

