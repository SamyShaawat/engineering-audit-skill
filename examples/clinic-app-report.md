### Project
- **What it is:** public booking site for a chain of clinics, about 40,000 patients, Flask 3.1.0, `README.md:2`, `requirements.txt:1`
- **Exposes:** 10 routes. `/login`, both `/reset` routes and the payment webhook need no login, `app.py:28-95`
- **Stores:** emails, password hashes, names, diagnoses and bookings in Postgres (`schema.sql:1-2`); letters on disk in `/data/letters` (`app.py:77`)
- **Calls:** a mail API (`app.py:42`, `remind.py:9`), any URL a user supplies (`app.py:71`), the `pdfgen` program (`app.py:83`)
- **Runs:** three containers behind nginx, with a nightly reminder cron on each, `README.md:2`. The nginx, cron and deployment files are not in the repository.
- **Riskiest path:** `POST /export` -> `subprocess.run(shell=True)` with form input, `app.py:83`
- **Assumed:** patient accounts are created elsewhere, since there is no signup route; nginx does not pin a user to one container
- **Map:** graphify, 16 nodes; hubs `q()` and `me()`

| # | Item | Verdict | Why | Size |
|---|---|---|---|---|
| 27a, 10a, 17a | Command injection and shared export file | ADD | `title` goes into a shell command, and every export uses `/tmp/out.pdf`, `app.py:83-84` | S |
| 27b | Path traversal | ADD | `name` is joined to the letters path unchecked, `app.py:77` | S |
| 5 | Letter ownership | ADD | `/letters` checks only that someone is logged in, `app.py:76-77` | M |
| 27c, 7 | SSRF and XSS through `/avatar` | ADD | Fetches any URL and returns it as HTML from the clinic's origin, `app.py:71` | S |
| 25a | Payment webhook authentication | ADD | Anyone can restore any booking, `app.py:87-90` | S |
| 4a, 1, 16 | Password reset flow | ADD | Tokens live in one container's memory, never expire and can be reused, `app.py:14,40,48` | S |
| 29a, 17b | Database encryption and connect timeout | ADD | `sslmode="disable"` and no `connect_timeout`, `app.py:18` | S |
| 2, 25b | Login and reset limits | ADD | No attempt limit in the app, and a failed login returns 200, `app.py:28-43` | M |
| 4b | Session revocation | ADD | No logout route, and a password change leaves old sessions valid, `app.py:24-25,46-49` | S |
| 6a, 11 | Mass assignment | ADD | `PATCH /me` writes any column, including `pw` and `role`, `app.py:55-58` | S |
| 27d | Open redirect after login | ADD | `next` is used unchecked, `app.py:34` | S |
| 3, 20, 21, 22a, 31a | Container image | ADD | Payment key in the image, root user, development server, unpinned base, `Dockerfile:1-7` | M |
| 14 | Backups and restore | ADD | No script, config or `docs/operations.md` shows a backup of Postgres or `/data/letters` | S |
| 15 | Migrations | ADD | Only `CREATE TABLE` statements exist, `schema.sql:1-2` | S |
| 10b, 6b, 34 | Booking validation and duplicates | ADD | Accepts past dates, drops UTC offsets and stores double submits twice, `app.py:64`, `schema.sql:2` | M |
| 26 | Reminder job | ADD | Runs on three containers with no claim on each booking, and one mail error stops the run, `remind.py:8-9` | M |
| 18a | Soft deletes | ADD | Deleted bookings are still listed and reminded, `app.py:95`, `remind.py:8` | S |
| 33 | Cancelling, keyboard and phone use | ADD | The page calls `cancel()`, which does not exist, `templates/home.html:1` | M |
| 28, 29b, 31b | Deployment config, TLS and headers | ADD | nginx, cron and disk encryption are not shown anywhere in the repository | M |
| 13, 22b | Health check and alerting | ADD | Every GET route requires a login, and nothing reports failures, `app.py:68-95` | S |
| 30 | Audit trail | ADD | No logging call in `app.py` or `remind.py` | S |
| 24 | Tests | ADD | No test files are tracked | M |
| 18b | Index on bookings | ADD | `patient_id` is filtered on every home page view and has no index, `schema.sql:2`, `app.py:95` | S |

### 1. Command injection and shared export file (#27a, #10a, #17a, S)
- **Gap:** `app.py:83` puts `title` into a shell string, with no timeout or exit check. `app.py:84` returns a path shared by all requests.
- **Risk:** any patient can run commands on the server and reach the whole database. Two simultaneous exports can give one patient the other's PDF.
- **Change:** pass an argument list without a shell, reject titles starting with `-`, write to a per-request temporary file, and set `timeout` and `check=True`. The Dockerfile never installs `pdfgen`, so confirm where it comes from.

### 2. Path traversal (#27b, S)
- **Gap:** `os.path.join` at `app.py:77` accepts `../` and absolute paths.
- **Risk:** any patient can download files the process can read, including application source. The container runs as root.
- **Change:** use Flask's `send_from_directory("/data/letters", name)`.

### 3. Letter ownership (#5, M)
- **Gap:** `app.py:76` discards the user id, and no table links a letter to a patient.
- **Risk:** a patient who knows or guesses a file name can read someone else's medical letter. Item 2 does not fix this.
- **Change:** add a `letters` table with `patient_id` and file name, fill it for existing files, and look up by both. Return 404 otherwise. Needs item 14.

### 4. SSRF and XSS through `/avatar` (#27c, #7, S)
- **Gap:** `app.py:71` fetches any URL, follows redirects, reads the whole response into memory and returns it as `text/html`.
- **Risk:** a patient can read internal services. A crafted link also runs an attacker's script in a logged-in patient's session.
- **Change:** nothing in the repository uses this route, so remove it if no outside client does. Otherwise allow only named HTTPS hosts, disable redirects, cap the size and return only image types with `nosniff`.

### 5. Payment webhook authentication (#25a, S)
- **Gap:** `app.py:87-90` has no signature check and trusts the `booking` id in the body.
- **Risk:** anyone on the internet can loop over ids and restore deleted bookings without paying.
- **Change:** verify the provider's signature over the raw body with `hmac.compare_digest`, reject old timestamps, and read the secret at runtime.

### 6. Password reset flow (#4a, #1, #16, S)
- **Gap:** `RESET` at `app.py:14` is a per-process dictionary. Tokens are never removed or expired, and an unknown one causes a 500 at `app.py:48`.
- **Risk:** with three containers, roughly two in three reset links fail. A link that works can be reused to take over the account until that container restarts.
- **Change:** issue a signed token with `itsdangerous`, already in `requirements.txt:4`. Include a fingerprint of the current password hash so it works once, set a 30-minute limit, and return 400 for bad tokens.

### 7. Database encryption and connect timeout (#29a, #17b, S)
- **Gap:** `app.py:18` turns TLS off and sets no connect timeout.
- **Risk:** diagnoses and password hashes cross the network in plain text. If the database host stops answering, requests hang.
- **Change:** use `sslmode="verify-full"` with the server's CA certificate and `connect_timeout=5`. Confirm first that Postgres has TLS enabled.

### 8. Login and reset limits (#2, #25b, M)
- **Gap:** `/login` and `/reset` have no limit in the app, and no nginx config is available to show one. `app.py:32` returns 200 for a bad login.
- **Risk:** attackers can guess passwords for medical accounts or flood any address with reset emails. Failed logins look like successes to a proxy or monitor.
- **Change:** count attempts by account and IP in Postgres so all containers share them, use a timed delay instead of a permanent lock, and return 401 and 429. Needs item 14.

### 9. Session revocation (#4b, S)
- **Gap:** the session holds only `uid`, in a signed cookie. Nothing on the server can end it.
- **Risk:** a stolen session survives a password reset, for up to Flask's default 31 days. Patients on shared computers cannot log out.
- **Change:** store a fingerprint of the password hash in the session, compare it in `me()`, and add `POST /logout`.

### 10. Mass assignment (#6a, #11, S)
- **Gap:** `app.py:55-58` accepts any column name and commits each field separately.
- **Risk:** a patient can edit their diagnosis, set their own `role`, or store a plain-text password in `pw`. This app never reads `role`, but any other tool that does would trust it. A bad later field leaves a half-applied update.
- **Change:** allow only named fields such as `name`, check types and lengths, and use one `UPDATE`. Changing the email should need the current password.

### 11. Open redirect after login (#27d, S)
- **Gap:** `app.py:34` redirects to any `next` value.
- **Risk:** a real clinic login link can send a patient to a phishing page straight after signing in.
- **Change:** accept only local paths, rejecting `//host` and backslash forms.

### 12. Container image (#3, #20, #21, #22a, #31a, M)
- **Gap:** `Dockerfile:4-5` stores the payment key in the image, though no code reads it. There is no `USER`, the base is `python:latest`, and `Dockerfile:7` runs Flask's development server. No `.dockerignore` exists, so `.git` is copied in. Indirect dependencies are not locked.
- **Risk:** anyone who can pull the image gets the key. Item 1 runs as root, rebuilds can change versions without notice, and production depends on a server not built for it.
- **Change:** delete lines 4-5 and rotate the key if an image was ever built with it. Pin the base image, add a non-root user, `.dockerignore` and a full lockfile, and run gunicorn in exec form. Gunicorn is a new dependency because neither Flask nor the standard library has a production server. Known vulnerabilities were not checked: no advisory tool is installed here.

### 13. Backups and restore (#14, S)
- **Gap:** I checked all seven tracked files and found no evidence of backups.
- **Risk:** a disk failure or bad query could permanently lose 40,000 patients' records and letters.
- **Change:** if backups exist, record the system, retention, owner and last restore test in `docs/operations.md`. If not, set them up for both Postgres and `/data/letters` first.

### 14. Migrations (#15, S)
- **Gap:** `schema.sql` can create a new database but cannot change the live one.
- **Risk:** the schema changes in this report would be typed by hand against patient data.
- **Change:** add numbered SQL files and a small runner using `psycopg2` that records which have been applied. Do this before items 3, 8, 15, 16 and 23.

### 15. Booking validation and duplicates (#10b, #6b, #34, M)
- **Gap:** `app.py:64` accepts past dates, returns 500 on malformed ones and discards any UTC offset, because `starts_at` has no time zone. No constraint stops duplicates.
- **Risk:** a double click creates two bookings, and a time sent with an offset is saved as the wrong hour.
- **Change:** return 400 for malformed or past times, convert offsets to the clinic's time zone, and add a unique index on `(patient_id, starts_at)` for active rows. Clean up existing duplicates first. The schema has no clinic or slot, so nothing stops two patients booking the same appointment; decide whether that is intended.

### 16. Reminder job (#26, M)
- **Gap:** each container selects the same bookings at `remind.py:8`, and nothing records what was sent. An exception at `remind.py:9` ends the loop, and mail error responses are ignored.
- **Risk:** patients get up to three copies of each reminder. One mail timeout means the rest of that run is never sent.
- **Change:** add `reminded_at`, claim each booking with a conditional `UPDATE ... RETURNING`, check the response, release the claim on failure and continue. Exit non-zero if any failed.

### 17. Soft deletes (#18a, S)
- **Gap:** `app.py:95` and `remind.py:8` do not filter on `deleted_at`.
- **Risk:** patients see, and are reminded about, bookings that no longer exist.
- **Change:** add `deleted_at IS NULL` to both queries.

### 18. Cancelling, keyboard and phone use (#33, M)
- **Gap:** `templates/home.html:1` calls an undefined `cancel()`, and no cancel route exists. The control is a clickable `div` with an unlabelled image that is not in the repository. The page is fixed at 1200px with no viewport tag.
- **Risk:** nobody can cancel from this page, so appointments go unused. Once cancelling works, keyboard and screen reader users would still be blocked.
- **Change:** add `POST /bookings/<id>/cancel` that also filters by `patient_id`, use a labelled button in a form, and make the layout fluid. Do item 17 first so cancelled bookings disappear.

### 19. Deployment config, TLS and headers (#28, #29b, #31b, M)
- **Gap:** the nginx, container and cron setup described at `README.md:2` is not tracked. Nothing shows HTTPS redirects, HSTS, certificate renewal or disk encryption.
- **Risk:** a lost host must be rebuilt from memory, and nobody can review whether patient traffic and stored data are protected.
- **Change:** commit the existing config without secrets, add any missing redirect and security headers, and record disk encryption in `docs/operations.md`.

### 20. Health check and alerting (#13, #22b, S)
- **Gap:** there is no route a probe can call without logging in, and no error or uptime reporting.
- **Risk:** patients discover an outage or failed reminder run before the clinic does.
- **Change:** add `/healthz` with a short database check, then record an external uptime monitor and an alert for failed reminder runs, with an owner, in `docs/operations.md`.

### 21. Audit trail (#30, S)
- **Gap:** logins, resets, profile edits and letter downloads are not recorded by the app.
- **Risk:** after a breach, the clinic could not tell which patients' data was read or by whom.
- **Change:** log user id, action, target and time as JSON with standard `logging`, without diagnoses, passwords or tokens. Store the logs outside the containers.

### 22. Tests (#24, M)
- **Gap:** no tests or test command exist.
- **Risk:** a later edit could undo any access fix above unnoticed.
- **Change:** add a small suite using Flask's test client and a throwaway Postgres, starting with login and booking. Each fix then adds its own tests.

### 23. Index on bookings (#18b, S)
- **Gap:** `schema.sql:2` creates no index for the filter at `app.py:95`.
- **Risk:** every home page view scans all patients' bookings, adding load to the shared database at busy times.
- **Change:** add an index on `bookings(patient_id)`, built with `CONCURRENTLY`. Skip this if item 15's index also covers deleted rows. Needs item 14.

Not needed now: 8, 9, 12, 19, 23, 32, 35. Ask for the full checklist to see why.
