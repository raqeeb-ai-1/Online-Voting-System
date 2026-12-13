
from database import get_db_connection


def get_eligible_voters(election_id):

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT v.voter_id, v.full_name, v.student_id,
                   v.department
            FROM voters v
            INNER JOIN election_eligible_voters e
                ON v.voter_id = e.voter_id
            WHERE e.election_id = %s
            ORDER BY v.full_name
        """, (election_id,))

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


def add_eligible_voter(election_id, voter_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO election_eligible_voters
            (election_id, voter_id)
            VALUES (%s, %s)
        """, (election_id, voter_id))

        conn.commit()
        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()
