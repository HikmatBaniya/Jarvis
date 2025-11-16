# database/connection.py

import psycopg2
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()

def get_db_connection():
    """Create and return a new PostgreSQL connection."""
    return psycopg2.connect(
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT'),
        database=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
    )

def save_message(conn, conversation_id, role, content):
    """
    Save a single message to the messages table.

    NOTE: This function does NOT close the connection.
          The caller (main2.py) should manage conn.close().
    """
    with conn.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO messages (conversation_id, role, content)
            VALUES (%s, %s, %s)
            """,
            (conversation_id, role, content),
        )
    conn.commit()
