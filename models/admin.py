
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db_connection


def create_admin(full_name, username, email, password):

    password_hash = generate_password_hash(password)

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        query = """
            INSERT INTO admins
            (full_name, username, email, password_hash)
            VALUES (%s, %s, %s, %s)
        """

        values = (full_name, username, email, password_hash)

        cursor.execute(query, values)
        conn.commit()

        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


def verify_admin(username, password):

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        query = """
            SELECT * FROM admins
            WHERE username = %s
        """

        cursor.execute(query, (username,))
        admin = cursor.fetchone()

        if admin and check_password_hash(
            admin["password_hash"], password
        ):
            return admin

        return None

    finally:
        cursor.close()
        conn.close()
def get_all_voters():

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT voter_id, full_name, student_id,
                   email, department, class_name, is_verified
            FROM voters
            ORDER BY voter_id DESC
        """)

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


def verify_voter_account(voter_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE voters
            SET is_verified = TRUE
            WHERE voter_id = %s
        """, (voter_id,))

        conn.commit()
        return cursor.rowcount > 0

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()