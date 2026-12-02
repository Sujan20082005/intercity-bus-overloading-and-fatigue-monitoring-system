
from database import get_connection

try:
    conn = get_connection()

    if conn.is_connected():
        print("MySQL connection successful!")

    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM drivers")
    print("Drivers:", cursor.fetchone()[0])

    cursor.execute("SELECT COUNT(*) FROM authorities")
    print("Authorities:", cursor.fetchone()[0])

    cursor.execute("SELECT COUNT(*) FROM escalation_notifications")
    print("Escalation records:", cursor.fetchone()[0])

    cursor.close()
    conn.close()

except Exception as e:
    print("Database connection failed:", e)
