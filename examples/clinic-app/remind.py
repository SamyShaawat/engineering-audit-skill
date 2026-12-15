from datetime import datetime, timedelta

import requests

from app import q

now = datetime.now()
for email, at in q("SELECT p.email, b.starts_at FROM bookings b JOIN patients p ON p.id=b.patient_id WHERE b.starts_at BETWEEN %s AND %s", (now, now + timedelta(days=1))):
    requests.post("https://mail.example/send", json={"to": email, "body": f"Booking at {at}"}, timeout=5)
