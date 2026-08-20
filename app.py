from flask import Flask, render_template, request, session, redirect, url_for
import re
from database import init_db, create_user, get_user_by_email, create_ticket, get_tickets_for_user


app = Flask(__name__)
app.secret_key = "dev-secret-key-change-later" # test key for session management, should be changed in production
init_db()


def is_valid_email(email): # validate email format using regex
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w{2,}$'
    return re.match(pattern, email) is not None

def is_valid_password(password): # make sure password is at least 8 characters long
    return len(password) >= 8

@app.route("/")
# default route to render the home page
def home():
    return render_template("index.html")

@app.route("/dashboard")
def dashboard():
    if "user_email" not in session:
        return redirect(url_for("login"))
    name = session.get("user_name")
    tickets = get_tickets_for_user(session["user_email"])
    return render_template("dashboard.html", name=name, tickets=tickets)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        errors = []

        if not name:
            errors.append("Name is required.")
        if not is_valid_email(email):
            errors.append("Please enter a valid email address.")
        if not is_valid_password(password):
            errors.append("Password must be at least 8 characters long.")
        if not errors and get_user_by_email(email):
            errors.append("An account with this email already exists.")

        if errors:
            return render_template("register.html", errors=errors)

        create_user(name, email, password)
        return f"Account created for {name}! You can now log in."

    return render_template("register.html", errors=None)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        errors = []
        user = get_user_by_email(email)

        if not user or user["password"] != password:
            errors.append("Invalid email or password.")

        if errors:
            return render_template("login.html", errors=errors)

        session["user_email"] = user["email"]
        session["user_name"] = user["name"]
        return redirect(url_for("dashboard"))
    return render_template("login.html", errors=None)

@app.route("/tickets/new", methods=["GET", "POST"])
def new_ticket():
    if "user_email" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        subject = request.form.get("subject")
        description = request.form.get("description")
        priority = request.form.get("priority")

        errors = []
        if not subject:
            errors.append("Subject is required.")
        if not description:
            errors.append("Description is required.")

        if errors:
            return render_template("ticket.html", errors=errors)

        create_ticket(session["user_email"], subject, description, priority)
        return redirect(url_for("dashboard"))

    return render_template("ticket.html", errors=None)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)