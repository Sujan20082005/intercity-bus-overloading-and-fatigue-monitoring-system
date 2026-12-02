
import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
EMAIL_FROM = os.getenv("EMAIL_FROM")


def send_fatigue_email(driver, authority, alert_count):

    try:
        msg = EmailMessage()

        msg["Subject"] = (
            f"URGENT: Driver Fatigue Alert - {driver['bus_number']}"
        )
        msg["From"] = EMAIL_FROM
        msg["To"] = authority["email"]

        msg.set_content(f"""
URGENT DRIVER FATIGUE NOTIFICATION

A driver has reached the fatigue alert threshold.

Driver Name: {driver['name']}
Driver ID: {driver['id']}
Bus Number: {driver['bus_number']}
Route: {driver['route_id']}
Fatigue Alert Count: {alert_count}

Please take immediate action to ensure passenger safety.

This is an automated notification from the Driver Fatigue Monitoring System.
""")

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)

        print("Fatigue notification email sent successfully!")
        return True

    except Exception as e:
        print("Email sending failed:", e)
        return False
