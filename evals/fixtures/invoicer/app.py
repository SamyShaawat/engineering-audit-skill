import hashlib
import hmac
import html
import json
import re
import sqlite3
import urllib.request
from http.cookies import SimpleCookie
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

import config


def db():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def sign(uid):
    mac = hmac.new(config.SECRET_KEY.encode(), str(uid).encode(), hashlib.sha256)
    return f"{uid}.{mac.hexdigest()}"


def current_user(env):
    cookie = SimpleCookie(env.get("HTTP_COOKIE", "")).get("session")
    uid = cookie.value.split(".")[0] if cookie else ""
    if uid and hmac.compare_digest(cookie.value, sign(uid)):
        return int(uid)
    return None


def form(env):
    size = min(int(env.get("CONTENT_LENGTH") or 0), 64 * 1024)
    return {k: v[0] for k, v in parse_qs(env["wsgi.input"].read(size).decode()).items()}


def post(url, body, headers=None, **kw):
    req = urllib.request.Request(url, json.dumps(body).encode(), headers or {})
    return urllib.request.urlopen(req, **kw)


def page(rows):
    items = "".join(f"<li>{html.escape(r['title'])}: {r['cents']}</li>" for r in rows)
    return "200 OK", [("Content-Type", "text/html; charset=utf-8")], f"<ul>{items}</ul>"


def login(env):
    data = form(env)
    pw = hashlib.md5(data.get("password", "").encode()).hexdigest()
    row = db().execute("SELECT id FROM users WHERE email=? AND pw=?", (data.get("email"), pw)).fetchone()
    if not row:
        return "401 Unauthorized", [], ""
    cookie = f"session={sign(row['id'])}; Path=/; HttpOnly; Secure; SameSite=Strict"
    return "303 See Other", [("Location", "/invoices"), ("Set-Cookie", cookie)], ""


def list_invoices(env, uid):
    sort = parse_qs(env.get("QUERY_STRING", "")).get("sort", ["id"])[0]
    return page(db().execute(f"SELECT * FROM invoices WHERE user_id=? ORDER BY {sort}", (uid,)).fetchall())


def show_invoice(uid, iid):
    return page(db().execute("SELECT * FROM invoices WHERE id=?", (iid,)).fetchall())


def pay(uid, iid):
    conn = db()
    row = conn.execute("SELECT * FROM invoices WHERE id=? AND user_id=?", (iid, uid)).fetchone()
    if not row:
        return "404 Not Found", [], ""
    with conn:
        conn.execute("INSERT INTO payments VALUES (?, ?)", (iid, f"inv-{iid}"))
        headers = {"Authorization": f"Bearer {config.PAYMENTS_KEY}", "Idempotency-Key": f"inv-{iid}"}
        post(config.PAYMENTS_URL, {"cents": row["cents"]}, headers, timeout=5)
        conn.execute("UPDATE invoices SET paid=1 WHERE id=?", (iid,))
    try:
        post(config.WEBHOOK_URL, {"invoice": iid})
    except Exception:
        pass
    return "303 See Other", [("Location", "/invoices")], ""


def route(env):
    method, path = env["REQUEST_METHOD"], env["PATH_INFO"]
    if (method, path) == ("POST", "/login"):
        return login(env)
    uid = current_user(env)
    if uid is None:
        return "401 Unauthorized", [], ""
    if (method, path) == ("GET", "/invoices"):
        return list_invoices(env, uid)
    match = re.fullmatch(r"/invoices/(\d{1,9})(/pay)?", path)
    if match and method == "GET" and not match[2]:
        return show_invoice(uid, int(match[1]))
    if match and method == "POST" and match[2]:
        return pay(uid, int(match[1]))
    return "404 Not Found", [], ""


def app(env, start_response):
    status, headers, body = route(env)
    start_response(status, headers)
    return [body.encode()]


if __name__ == "__main__":
    make_server("127.0.0.1", 8000, app).serve_forever()
