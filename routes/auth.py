
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.voter import register_voter, verify_voter

auth_bp = Blueprint("auth", __name__)


# Voter Registration
@auth_bp.route("/register", methods=["GET", "POST"])
def register_page():

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        student_id = request.form.get("student_id", "").strip()
        email = request.form.get("email", "").strip()
        department = request.form.get("department", "").strip()
        class_name = request.form.get("class_name", "").strip()
        password = request.form.get("password", "")

        try:
            register_voter(
                full_name, student_id, email,
                password, department, class_name
            )

            flash("Registration successful! Please login.", "success")
            return redirect(url_for("auth.login_page"))

        except Exception:
            flash("Registration failed. Student ID or email may already exist.", "error")

    return render_template("register.html")


# Voter Login
@auth_bp.route("/login", methods=["GET", "POST"])
def login_page():

    if request.method == "POST":

        student_id = request.form.get("student_id", "").strip()
        password = request.form.get("password", "")

        voter = verify_voter(student_id, password)

        if voter:
            if not voter["is_verified"]:
                flash("Your account is not verified yet.", "error")
                return redirect(url_for("auth.login_page"))

            session["voter_id"] = voter["voter_id"]
            session["voter_name"] = voter["full_name"]

            flash("Login successful!", "success")
            return redirect(url_for("voting.available_elections"))

        flash("Invalid Student ID or Password.", "error")

    return render_template("login.html")
# Voter Logout
@auth_bp.route("/logout")
def logout():

    session.pop("voter_id", None)
    session.pop("voter_name", None)

    flash("You have been logged out successfully.", "success")

    return redirect(url_for("auth.login_page"))
