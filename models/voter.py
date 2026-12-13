
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db_connection


def register_voter(full_name, student_id, email,
                   password, department, class_name):

    password_hash = generate_password_hash(password)

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        query = """
            INSERT INTO voters
            (full_name, student_id, email, password_hash,
             department, class_name)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            full_name, student_id, email, password_hash,
            department, class_name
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


def verify_voter(student_id, password):

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        query = """
            SELECT * FROM voters
            WHERE student_id = %s
        """

        cursor.execute(query, (student_id,))
        voter = cursor.fetchone()

        if voter and check_password_hash(
            voter["password_hash"], password
        ):
            return voter

        return None

    finally:
        cursor.close()
        conn.close()
