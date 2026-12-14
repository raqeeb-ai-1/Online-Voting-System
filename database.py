
import mysql.connector
import os
from config import Config


def get_db_connection():
    certificate_path = os.path.join(
        os.path.dirname(__file__),
        "isrgrootx1.pem"
    )

    connection = mysql.connector.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DATABASE,
        use_pure=True,
        ssl_ca=certificate_path,
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )

    return connection


if __name__ == "__main__":
    try:
        conn = get_db_connection()
        print("TiDB Cloud Connected Successfully!")
        conn.close()

    except mysql.connector.Error as err:
        print("Database connection failed:", err)
