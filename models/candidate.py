from database import get_db_connection


def add_candidate(election_id, candidate_name,
                  student_id, department, manifesto):

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        query = """
            INSERT INTO candidates
            (election_id, candidate_name, student_id,
             department, manifesto)
            VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            election_id, candidate_name,
            student_id, department, manifesto
        )

        cursor.execute(query, values)
        conn.commit()

        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def get_candidates(election_id):

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT *
            FROM candidates
            WHERE election_id = %s
            ORDER BY candidate_id DESC
        """, (election_id,))

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()