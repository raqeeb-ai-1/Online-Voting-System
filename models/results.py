
from database import get_db_connection


def get_election_results(election_id):

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                c.candidate_id,
                c.candidate_name,
                c.student_id,
                c.department,
                COUNT(b.ballot_id) AS total_votes
            FROM candidates c
            LEFT JOIN ballots b
                ON c.candidate_id = b.candidate_id
                AND c.election_id = b.election_id
            WHERE c.election_id = %s
            GROUP BY
                c.candidate_id,
                c.candidate_name,
                c.student_id,
                c.department
            ORDER BY total_votes DESC
        """, (election_id,))

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()
def publish_election_results(election_id):

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT end_at
            FROM elections
            WHERE election_id = %s
        """, (election_id,))

        election = cursor.fetchone()

        if not election:
            raise Exception("Election not found.")

        cursor.execute("SELECT NOW() AS server_now")
        current_time = cursor.fetchone()["server_now"]

        if current_time < election["end_at"]:
            raise Exception("Election has not ended yet.")

        cursor.execute("""
            UPDATE elections
            SET results_published = TRUE
            WHERE election_id = %s
        """, (election_id,))

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()