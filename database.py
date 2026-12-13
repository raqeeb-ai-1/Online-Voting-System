import mysql.connector
from config import Config


def get_db_connection():
    connection = mysql.connector.connect(
        host=Config.MYSQL_HOST,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DATABASE
    )

    return connection


if __name__ == "__main__":
    try:
        conn = get_db_connection()
        print("MySQL Connected Successfully!")
        conn.close()

    except mysql.connector.Error as err:
        print("Database connection failed:", err)