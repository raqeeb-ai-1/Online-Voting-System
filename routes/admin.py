
from models.eligibility import get_eligible_voters, add_eligible_voter
from flask import Blueprint, render_template, request, redirect, url_for, flash, session

from models.admin import verify_admin, get_all_voters, verify_voter_account

from models.election import (
    create_election,
    get_all_elections,
    get_election_by_id,
    update_election
)

from models.candidate import add_candidate, get_candidates
from models.results import get_election_results, publish_election_results


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


# Admin Login
@admin_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        admin = verify_admin(username, password)

        if admin:
            session["admin_id"] = admin["admin_id"]
            session["admin_name"] = admin["full_name"]

            flash("Admin login successful!", "success")
            return redirect(url_for("admin.dashboard"))

        flash("Invalid username or password.", "error")

    return render_template("admin_login.html")


# Admin Dashboard
@admin_bp.route("/dashboard")
def dashboard():

    if "admin_id" not in session:
        flash("Please login as Admin first.", "error")
        return redirect(url_for("admin.login"))

    return render_template("admin_dashboard.html")


# Voter Management
@admin_bp.route("/voters")
def voters():

    if "admin_id" not in session:
        flash("Please login as Admin first.", "error")
        return redirect(url_for("admin.login"))

    all_voters = get_all_voters()

    return render_template(
        "admin_voters.html",
        voters=all_voters
    )


# Verify Voter
@admin_bp.route("/verify-voter/<int:voter_id>", methods=["POST"])
def verify_voter(voter_id):

    if "admin_id" not in session:
        flash("Please login as Admin first.", "error")
        return redirect(url_for("admin.login"))

    if verify_voter_account(voter_id):
        flash("Voter verified successfully!", "success")
    else:
        flash("Voter not found.", "error")

    return redirect(url_for("admin.voters"))


# Election Management
@admin_bp.route("/elections")
def elections():

    if "admin_id" not in session:
        flash("Please login as Admin first.", "error")
        return redirect(url_for("admin.login"))

    all_elections = get_all_elections()

    return render_template(
        "admin_elections.html",
        elections=all_elections
    )


# Create Election
@admin_bp.route("/create-election", methods=["GET", "POST"])
def create_election_page():

    if "admin_id" not in session:
        flash("Please login as Admin first.", "error")
        return redirect(url_for("admin.login"))

    if request.method == "POST":

        election_name = request.form.get("election_name", "").strip()
        description = request.form.get("description", "").strip()
        start_at = request.form.get("start_at", "")
        end_at = request.form.get("end_at", "")

        try:
            create_election(
                election_name,
                description,
                start_at,
                end_at
            )

            flash("Election created successfully!", "success")
            return redirect(url_for("admin.elections"))

        except Exception as error:
            flash(f"Election creation failed: {error}", "error")

    return render_template("create_election.html")


# Candidate Management
@admin_bp.route("/candidates/<int:election_id>", methods=["GET", "POST"])
def candidates(election_id):

    if "admin_id" not in session:
        flash("Please login as Admin first.", "error")
        return redirect(url_for("admin.login"))

    if request.method == "POST":

        candidate_name = request.form.get("candidate_name", "").strip()
        student_id = request.form.get("student_id", "").strip()
        department = request.form.get("department", "").strip()
        manifesto = request.form.get("manifesto", "").strip()

        try:
            add_candidate(
                election_id,
                candidate_name,
                student_id,
                department,
                manifesto
            )

            flash("Candidate added successfully!", "success")
            return redirect(
                url_for("admin.candidates", election_id=election_id)
            )

        except Exception as error:
            flash(f"Candidate addition failed: {error}", "error")

    all_candidates = get_candidates(election_id)

    return render_template(
        "admin_candidates.html",
        candidates=all_candidates,
        election_id=election_id
    )


# Eligible Voters
@admin_bp.route("/eligible-voters/<int:election_id>", methods=["GET", "POST"])
def eligible_voters(election_id):

    if "admin_id" not in session:
        flash("Please login as Admin first.", "error")
        return redirect(url_for("admin.login"))

    if request.method == "POST":

        voter_id = request.form.get("voter_id")

        try:
            add_eligible_voter(election_id, voter_id)
            flash("Voter added to eligible list!", "success")

        except Exception:
            flash("Voter is already eligible or an error occurred.", "error")

        return redirect(
            url_for("admin.eligible_voters", election_id=election_id)
        )

    all_voters = get_all_voters()
    eligible = get_eligible_voters(election_id)

    return render_template(
        "admin_eligible_voters.html",
        voters=all_voters,
        eligible_voters=eligible,
        election_id=election_id
    )


# Edit Election
@admin_bp.route("/edit-election/<int:election_id>", methods=["GET", "POST"])
def edit_election(election_id):

    if "admin_id" not in session:
        flash("Please login as Admin first.", "error")
        return redirect(url_for("admin.login"))

    election = get_election_by_id(election_id)

    if not election:
        flash("Election not found.", "error")
        return redirect(url_for("admin.elections"))

    if request.method == "POST":

        election_name = request.form.get("election_name", "").strip()
        description = request.form.get("description", "").strip()
        start_at = request.form.get("start_at", "").replace("T", " ")
        end_at = request.form.get("end_at", "").replace("T", " ")

        try:
            update_election(
                election_id,
                election_name,
                description,
                start_at,
                end_at
            )

            flash("Election updated successfully!", "success")
            return redirect(url_for("admin.elections"))

        except Exception:
            flash("Unable to update election. Check the dates and times.", "error")

    return render_template(
        "edit_election.html",
        election=election
    )


# Election Results and Winner Calculation
@admin_bp.route("/results/<int:election_id>")
def election_results(election_id):

    if "admin_id" not in session:
        flash("Please login as Admin first.", "error")
        return redirect(url_for("admin.login"))

    results = get_election_results(election_id)

    highest_votes = max(
        (candidate["total_votes"] for candidate in results),
        default=0
    )

    winners = [
        candidate for candidate in results
        if candidate["total_votes"] == highest_votes
    ] if highest_votes > 0 else []

    return render_template(
        "admin_results.html",
        results=results,
        winners=winners,
        election_id=election_id
    )


# Publish Results
@admin_bp.route("/publish-results/<int:election_id>", methods=["POST"])
def publish_results(election_id):

    if "admin_id" not in session:
        flash("Please login as Admin first.", "error")
        return redirect(url_for("admin.login"))

    try:
        publish_election_results(election_id)
        flash("Results published successfully!", "success")

    except Exception as error:
        flash(str(error), "error")

    return redirect(
        url_for("admin.election_results", election_id=election_id)
    )


# Admin Logout
@admin_bp.route("/logout")
def logout():

    session.pop("admin_id", None)
    session.pop("admin_name", None)

    flash("Admin logged out successfully.", "success")

    return redirect(url_for("admin.login"))
