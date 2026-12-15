import os
import secrets
import subprocess
from datetime import datetime

import psycopg2
import requests
from flask import Flask, abort, jsonify, redirect, render_template, request, send_file, session
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]
app.config.update(SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=True)
RESET = {}


def q(sql, args=()):
    conn = psycopg2.connect(os.environ["DATABASE_URL"], sslmode="disable")
    with conn, conn.cursor() as cur:
        cur.execute(sql, args)
        return cur.fetchall() if cur.description else None


def me():
    return session.get("uid") or abort(401)


@app.post("/login")
def login():
    rows = q("SELECT id, pw FROM patients WHERE email=%s", (request.form["email"],))
    if not rows or not check_password_hash(rows[0][1], request.form["password"]):
        return jsonify(error="bad login"), 200
    session["uid"] = rows[0][0]
    return redirect(request.args.get("next", "/"))


@app.post("/reset")
def reset():
    token = secrets.token_urlsafe(32)
    RESET[token] = request.form["email"]
    link = f"https://{request.headers['Host']}/reset/{token}"
    requests.post("https://mail.example/send", json={"to": request.form["email"], "body": link}, timeout=5)
    return "", 204


@app.post("/reset/<token>")
def do_reset(token):
    q("UPDATE patients SET pw=%s WHERE email=%s", (generate_password_hash(request.form["password"]), RESET[token]))
    return "", 204


@app.patch("/me")
def update_me():
    uid = me()
    for field, value in request.get_json().items():
        if not field.isidentifier():
            abort(400)
        q(f"UPDATE patients SET {field}=%s WHERE id=%s", (value, uid))
    return "", 204


@app.post("/book")
def book():
    q("INSERT INTO bookings (patient_id, starts_at) VALUES (%s, %s)", (me(), datetime.fromisoformat(request.form["at"])))
    return "", 201


@app.get("/avatar")
def avatar():
    me()
    return requests.get(request.args["url"], timeout=5).content


@app.get("/letters")
def letter():
    me()
    return send_file(os.path.join("/data/letters", request.args["name"]))


@app.post("/export")
def export():
    me()
    subprocess.run(f"pdfgen --title {request.form['title']} /tmp/out.pdf", shell=True)
    return send_file("/tmp/out.pdf")


@app.post("/hooks/payment")
def payment_hook():
    q("UPDATE bookings SET deleted_at=NULL WHERE id=%s", (request.get_json()["booking"],))
    return "", 204


@app.get("/")
def home():
    return render_template("home.html", rows=q("SELECT id, starts_at FROM bookings WHERE patient_id=%s", (me(),)))
