
from flask import Blueprint, render_template, request, redirect, url_for, flash, session

from database import get_db_connection
from models.voting import cast_vote
from models.results import get_election_results
voting_bp = Blueprint("voting", __name__, url_prefix="/voting")


# Show Available Elections
@voting_bp.route("/elections")
def available_elections():

    if "voter_id" not in session:
        flash("Please login first.", "error")
        return redirect(url_for("auth.login_page"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT e.*,
                   CASE
                       WHEN NOW() < e.start_at THEN 'Upcoming'
                       WHEN NOW() >= e.end_at THEN 'Ended'
                       ELSE 'Open'
                   END AS voting_status
            FROM elections e
            INNER JOIN election_eligible_voters ev
                ON e.election_id = ev.election_id
            WHERE ev.voter_id = %s
            ORDER BY e.start_at
        """, (session["voter_id"],))

        elections = cursor.fetchall()

    finally:
        cursor.close()
        conn.close()

    return render_template("voter_elections.html", elections=elections)


# Show Candidates
@voting_bp.route("/candidates/<int:election_id>")
def election_candidates(election_id):

    if "voter_id" not in session:
        flash("Please login first.", "error")
        return redirect(url_for("auth.login_page"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT c.*
            FROM candidates c
            INNER JOIN election_eligible_voters ev
                ON c.election_id = ev.election_id
            INNER JOIN elections e
                ON e.election_id = c.election_id
            WHERE c.election_id = %s
              AND ev.voter_id = %s
              AND NOW() >= e.start_at
              AND NOW() < e.end_at
        """, (election_id, session["voter_id"]))

        candidates = cursor.fetchall()

    finally:
        cursor.close()
        conn.close()

    return render_template(
        "voter_candidates.html",
        candidates=candidates,
        election_id=election_id
    )



# Cast Vote
@voting_bp.route("/cast-vote/<int:election_id>", methods=["POST"])
def vote(election_id):

    if "voter_id" not in session:
        flash("Please login first.", "error")
        return redirect(url_for("auth.login_page"))

    candidate_id = request.form.get("candidate_id")

    try:
        cast_vote(election_id, session["voter_id"], candidate_id)
        flash("Your vote has been submitted successfully!", "success")

    except Exception as error:

        if "Duplicate entry" in str(error):
            flash("You have already voted in this election.", "error")

        else:
            flash("Unable to submit your vote. Please try again.", "error")

    return redirect(url_for("voting.available_elections"))


# Voter Results
@voting_bp.route("/results/<int:election_id>")
def voter_results(election_id):

    if "voter_id" not in session:
        flash("Please login first.", "error")
        return redirect(url_for("auth.login_page"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT end_at, results_published
            FROM elections
            WHERE election_id = %s
        """, (election_id,))

        election = cursor.fetchone()

        if not election:
            flash("Election not found.", "error")
            return redirect(url_for("voting.available_elections"))

        cursor.execute("SELECT NOW() AS server_now")
        current_time = cursor.fetchone()["server_now"]

        if current_time < election["end_at"] or not election["results_published"]:
            flash("Results are not available yet.", "error")
            return redirect(url_for("voting.available_elections"))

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
            "voter_results.html",
            results=results,
            winners=winners,
            election_id=election_id
        )

    finally:
        cursor.close()
        conn.close()
