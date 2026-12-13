from database import get_db_connection


def create_election(election_name, description, start_at, end_at):

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        query = """
            INSERT INTO elections
            (election_name, description, start_at, end_at, status)
            VALUES (%s, %s, %s, %s, 'draft')
        """

        values = (
            election_name,
            description,
            start_at,
            end_at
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


def get_all_elections():

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT *
            FROM elections
            ORDER BY election_id DESC
        """)

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()

def get_election_by_id(election_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT *
            FROM elections
            WHERE election_id = %s
        """, (election_id,))

        return cursor.fetchone()

    finally:
        cursor.close()
        conn.close()


def update_election(election_id, election_name, description, start_at, end_at):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE elections
            SET election_name = %s,
                description = %s,
                start_at = %s,
                end_at = %s
            WHERE election_id = %s
        """, (election_name, description, start_at, end_at, election_id))

        conn.commit()
        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()
