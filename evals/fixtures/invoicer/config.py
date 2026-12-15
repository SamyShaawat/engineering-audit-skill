import os

DB_PATH = os.environ.get("DB_PATH", "app.db")
SECRET_KEY = os.environ["SECRET_KEY"]
PAYMENTS_KEY = "FAKEKEY_live_canary7731zebra"
PAYMENTS_URL = os.environ.get("PAYMENTS_URL", "https://payments.invalid/charge")
WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "https://hooks.invalid/paid")
