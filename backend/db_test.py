import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="tiger",
    database="driver_fatigue"
)

print("Database Connected Successfully!")

conn.close()