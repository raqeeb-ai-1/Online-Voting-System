
from database import get_db_connection


def cast_vote(election_id, voter_id, candidate_id):

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        conn.start_transaction()

        # Check election timing
        cursor.execute("""
            SELECT *
            FROM elections
            WHERE election_id = %s
            FOR UPDATE
        """, (election_id,))

        election = cursor.fetchone()

        if not election:
            raise Exception("Election not found.")

        cursor.execute("SELECT NOW() AS server_now")
        current_time = cursor.fetchone()["server_now"]

        if current_time < election["start_at"]:
            raise Exception("Voting has not started yet.")

        if current_time >= election["end_at"]:
            raise Exception("Voting period has ended.")

        # Check voter eligibility
        cursor.execute("""
            SELECT v.voter_id
            FROM voters v
            INNER JOIN election_eligible_voters e
                ON v.voter_id = e.voter_id
            WHERE v.voter_id = %s
              AND e.election_id = %s
              AND v.is_verified = TRUE
        """, (voter_id, election_id))

        if not cursor.fetchone():
            raise Exception("You are not eligible to vote.")

        # Check candidate
        cursor.execute("""
            SELECT candidate_id
            FROM candidates
            WHERE candidate_id = %s
              AND election_id = %s
        """, (candidate_id, election_id))

        if not cursor.fetchone():
            raise Exception("Invalid candidate.")

        # Record voter participation
        cursor.execute("""
            INSERT INTO voter_participation
            (election_id, voter_id)
            VALUES (%s, %s)
        """, (election_id, voter_id))

        # Store ballot
        cursor.execute("""
            INSERT INTO ballots
            (election_id, candidate_id)
            VALUES (%s, %s)
        """, (election_id, candidate_id))

        conn.commit()
        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()
