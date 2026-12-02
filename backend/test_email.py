
from email_alert import send_fatigue_email

driver = {
    "id": 7,
    "name": "Test Driver",
    "bus_number": "KA01AB1276",
    "route_id": "BLR-MYS-01"
}

authority = {
    "username": "Test Authority",
    "email": "prabhakarsujanlc@gmail.com"
}

result = send_fatigue_email(
    driver,
    authority,
    11
)

if result:
    print("TEST PASSED: Email sent successfully!")
else:
    print("TEST FAILED: Check SMTP configuration.")
