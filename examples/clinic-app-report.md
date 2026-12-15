| # | Item | Verdict | Why | Size |
|---|---|---|---|---|
| 1a, 4c | Stateless services and password reset tokens | ADD | Tokens live in the `RESET` dict of one process, `app.py:14`, while `README.md:2` states three containers; they never expire and are never removed, `app.py:48` | S |
| 1b, 29c | Reverse proxy, load balancing and TLS | ADD | `README.md:2` names nginx, but no tracked file configures its upstreams, TLS, body limit or forwarded headers | M |
| 2a | Login throttling and lockout | ADD | `POST /login` checks passwords with no attempt limit, `app.py:28-34` | M |
| 2b | Reset email limit | ADD | `POST /reset` mails any address submitted, without a limit, `app.py:37-43` | S |
| 3 | Secrets | ADD | `PAYMENTS_KEY` is a build argument stored in the image environment, `Dockerfile:4-5`; no committed literal found in the files or the single commit | S |
| 4a | Authentication: session management | ADD | The signed cookie holds only `uid`, `app.py:33`; there is no logout route, and a password reset does not end sessions, `app.py:46-49` | M |
| 4b | Authentication: reset link host | ADD | The reset link is built from the request's `Host` header, `app.py:41` | S |
| 4d | Authentication: account discovery by timing | ADD | `app.py:31` skips the slow hash check for unknown emails; hashing itself is fine, Werkzeug's salted scrypt default, `app.py:48` | S |
| 5 | Authorisation: letter ownership | ADD | `GET /letters` checks for a login but never whose letter is requested, `app.py:74-77` | L |
| 6a | Input validation: mass assignment | ADD | `PATCH /me` writes any column the client names, `app.py:55-58` | S |
| 6b | Input validation: malformed values | ADD | Bad dates, unknown tokens and missing JSON keys raise unhandled errors, `app.py:48`, `app.py:64`, `app.py:89`; empty passwords are accepted | S |
| 7 | Output encoding | ADD | `GET /avatar` returns fetched bytes with Flask's default `text/html` type, `app.py:71`; `templates/home.html:1` is auto-escaped | S |
| 8 | CSRF and same-site policy | NOT NEEDED | Session cookie is `SameSite=Lax` and `Secure`, `app.py:13`, `HttpOnly` by Flask default; no GET route writes data and no CORS is enabled | - |
| 9 | SQL injection and ORM misuse | NOT NEEDED | All values are bound; the one dynamic column must pass `isidentifier()`, `app.py:56`, which excludes SQL syntax. Which columns are writable is 6a | - |
| 10a | Duplicate bookings | ADD | `POST /book` inserts unconditionally, `app.py:64`, and `bookings` has no unique constraint, `schema.sql:2` | M |
| 10b | Concurrent exports | ADD | Every export writes and serves the same `/tmp/out.pdf`, `app.py:83-84` | S |
| 11 | Transactions and rollback | ADD | `PATCH /me` commits each field separately, `app.py:55-58`, through `q()`, `app.py:17-21` | S |
| 12 | Caching | NOT NEEDED | No cache in the code, and the only list read is one patient's bookings, `app.py:95` | - |
| 13a | Logging | ADD | `app.py` and `remind.py` contain no logging calls for logins, denials, payments or failures, and no request id | S |
| 13b | Monitoring, alerting and error tracking | ADD | `requirements.txt:1-4` and `app.py` contain no metrics, error reporting or alert rule | M |
| 13c | Uptime monitoring | ADD | No tracked file defines an outside check of the public site in `README.md:2` | S |
| 14a | Backups | ADD | All tracked files read; none shows a backup of Postgres or `/data/letters`, `app.py:77` | M |
| 14b | Disaster recovery | ADD | `README.md:1-2` has no rebuild steps, recovery targets or restore test | S |
| 15 | Migrations | ADD | `schema.sql:1-2` only creates tables; nothing can change or version an existing database | M |
| 16 | Error handling | ADD | Mail responses are ignored, `app.py:42`, `remind.py:9`, and so is the `pdfgen` exit status, `app.py:83` | S |
| 17 | Timeouts and retries | ADD | No limit on database connections or queries, `app.py:18`, or on `pdfgen`, `app.py:83`; HTTP calls do set 5 seconds | S |
| 18a | Database: indexes | ADD | `bookings` has only its primary key, `schema.sql:2`, but is filtered by `patient_id`, `app.py:95`, and `starts_at`, `remind.py:8` | S |
| 18b | Database: soft deletes | ADD | `deleted_at` exists, `schema.sql:2`, but neither `app.py:95` nor `remind.py:8` filters on it | S |
| 18c | Database: connection pooling | ADD | Every query opens a new connection with no upper bound, `app.py:18` | S |
| 18d | Database: pagination | NOT NEEDED | The only list is limited to one patient's bookings, `app.py:95` | - |
| 19 | File uploads | NOT NEEDED | No route reads `request.files`; `app.py:28-95` accepts only form fields and JSON | - |
| 20 | Dependencies | ADD | Four direct pins, `requirements.txt:1-4`, but no lockfile for transitive packages; advisories were not checked because no scanner is installed | S |
| 21 | Configuration | ADD | `DATABASE_URL` is first read during a query, `app.py:18`, so a container missing it starts normally; debug mode is off by default | S |
| 22a | Health checks | ADD | No health route among those in `app.py:28-95`, and no `HEALTHCHECK` in `Dockerfile:1-7` | S |
| 22b, 31a | Production server and graceful shutdown | ADD | `Dockerfile:7` runs Flask's development server, which does not drain requests on SIGTERM | S |
| 23 | CI | ADD | No CI configuration is tracked; no remote is configured, so branch protection was not visible | S |
| 24a | Tests | ADD | No test file is tracked; login, booking, reset and the payment hook in `app.py` are uncovered | M |
| 24b | Penetration testing | ADD | Public site storing diagnoses, `README.md:2`, `schema.sql:1`, with no test scope or record in the repository | S |
| 25a | API contract: status codes | ADD | A failed login returns 200, `app.py:32` | S |
| 25b | API contract: payment webhook | ADD | `POST /hooks/payment` verifies no signature, timestamp or event id, `app.py:87-90` | M |
| 26 | Background and scheduled work | ADD | `README.md:2` runs the reminder cron on each of three containers; `remind.py:8-9` has no lock or sent marker | M |
| 27a | Path traversal | ADD | `GET /letters` joins the `name` parameter into a path without containment, `app.py:77` | S |
| 27b | SSRF | ADD | `GET /avatar` fetches any URL supplied, `app.py:71` | S |
| 27c | Command injection | ADD | `POST /export` places `title` in a shell command, `app.py:83` | S |
| 27d | Open redirect | ADD | Login redirects to an unchecked `next` value, `app.py:34` | S |
| 28 | Browser security headers | ADD | `app.py` sets no security headers, and the nginx config is not tracked | S |
| 29a | Encryption in transit to the database | ADD | TLS is explicitly turned off with `sslmode="disable"`, `app.py:18` | S |
| 29b | Encryption at rest | ADD | `diagnosis` is plain text, `schema.sql:1`; no tracked file shows disk or volume encryption | M |
| 30a | Data privacy: export, deletion and retention | ADD | Name, email and diagnosis are stored, `schema.sql:1`; `app.py:28-95` has no data export or erasure, and no retention period is stated | M |
| 30b | Audit trail | ADD | Profile edits, `app.py:58`, letter reads, `app.py:77`, and payment changes, `app.py:89`, leave no record of who acted | M |
| 31b | Docker hardening | ADD | Unpinned `python:latest`, root user, and `COPY . /app` without a `.dockerignore`, `Dockerfile:1-3` | S |
| 31c | Missing export tool in the image | ADD | `app.py:83` runs `pdfgen`, but `Dockerfile:1-7` never installs it | S |
| 31d | Infrastructure as code | ADD | The containers, Postgres and cron in `README.md:2` and the `/data/letters` storage in `app.py:77` have no definition in the repository | M |
| 31e | Staging environment | ADD | `README.md:1-2` and the tracked files describe no place to try a release before production | M |
| 32 | Performance and cost | ADD | `GET /avatar` loads a response of any size into memory, `app.py:71`; no traffic target is stated that would call for load tests or budgets | S |
| 33a | Accessibility | ADD | Cancel is a clickable `div` around an image with no alternative text, `templates/home.html:1` | S |
| 33b | Mobile responsiveness | ADD | Fixed 1200px width and no viewport tag, `templates/home.html:1` | S |
| 33c | Login, booking and reset pages | ADD | `templates/home.html` is the only template; the emailed reset link opens a POST-only route, `app.py:41`, `app.py:46` | M |
| 33d | Booking cancellation | ADD | `templates/home.html:1` calls `cancel()`, which is defined nowhere, and `app.py` has no cancel route | M |
| 34a | Time zones | ADD | `starts_at` is `TIMESTAMP` without a zone, `schema.sql:2`, and is compared with the container's local clock, `remind.py:7` | L |
| 34b | Email letter case | ADD | Email uniqueness and lookup are case-sensitive, `schema.sql:1`, `app.py:30` | M |
| 35 | Engineering practice | ADD | `README.md:1-2` has no setup, environment variables, release steps or way to identify the running version; history is one commit by one author | S |

### 1. Reset link host (#4b, S)
- **Gap:** `app.py:41` builds the reset link from the client's `Host` header.
- **Risk:** if nginx forwards the original host, an anonymous attacker can have a patient emailed a link to the attacker's domain, capture the token when it is opened, and take over the account.
- **Change:** build the link in `app.py` from a required `PUBLIC_URL` environment variable.

### 2. Reset tokens (#1a and #4c, S)
- **Gap:** `app.py:14` keeps tokens in one process. `app.py:48` neither expires nor removes them.
- **Risk:** a token found in a mailbox or access log works repeatedly until the process restarts. Resets fail when another container handles the second request, and anonymous requests grow the dict without limit.
- **Change:** replace `RESET` with a timed `itsdangerous` token, already in the manifest. Include a fingerprint of the current password hash so that a password change invalidates the token.

### 3. Login throttling (#2a, M)
- **Gap:** `app.py:28-34` allows unlimited attempts per account and IP.
- **Risk:** anyone can guess or replay leaked passwords to reach patient accounts.
- **Change:** count failures by account and IP in a Postgres table shared by all containers. Return 429 with a growing, timed delay, never a permanent lock. Per-IP counting needs the trusted proxy setting from 1b.

### 4. Cross-site scripting through avatars (#7, S)
- **Gap:** `app.py:71` serves remote content from the site's own origin as HTML.
- **Risk:** a logged-in patient who opens a crafted `/avatar?url=...` link runs the attacker's script, which can read their bookings and change their account.
- **Change:** allow only raster image types, and set that `Content-Type` and `nosniff` on the response.

### 5. Open redirect (#27d, S)
- **Gap:** `app.py:34` redirects to any `next` value.
- **Risk:** a genuine login URL can send patients to a fake page that asks for their password again.
- **Change:** accept only local paths, rejecting schemes, hosts, `//` and backslashes; otherwise use `/`.

### 6. Reset email limit (#2b, S)
- **Gap:** `app.py:37-43` sends mail for every request, even to addresses that are not patients.
- **Risk:** anyone can flood an inbox, run up the mail bill and get the clinic's sender blocked.
- **Change:** limit by address and IP using a counter in Postgres, with the same 204 response whether or not mail is sent.

### 7. Account discovery by timing (#4d, S)
- **Gap:** `app.py:31` runs the slow password check only when the email exists.
- **Risk:** response time reveals whether someone is a patient of the clinic.
- **Change:** check against a fixed dummy hash when no row is found.

### 8. Connection pooling (#18c, S)
- **Gap:** `app.py:18` opens a connection for every query, with no cap.
- **Risk:** a burst of anonymous logins can use up Postgres's connections and take down all three containers.
- **Change:** use `psycopg2.pool.ThreadedConnectionPool` with a size below the database limit across all workers. Make requests wait for a free connection, and return it in a `finally` block.

### 9. Timeouts (#17, S)
- **Gap:** `app.py:18` sets no connect or statement timeout, and `app.py:83` sets no process timeout.
- **Risk:** a stalled database or PDF job holds request threads until the site stops responding.
- **Change:** set `connect_timeout` and `statement_timeout` on the connection, and `timeout=` on `subprocess.run`.

### 10. Command injection (#27c, S)
- **Gap:** `app.py:83` inserts `title` into a command with `shell=True`.
- **Risk:** any logged-in patient can run commands in the container and reach the database, even though `pdfgen` is not installed.
- **Change:** pass an argument list without a shell. Prevent the title from being read as an option.

### 11. Path traversal (#27a, S)
- **Gap:** `app.py:77` accepts `../` and absolute paths in `name`.
- **Risk:** any logged-in patient can download files the process can read, including the application source.
- **Change:** use Flask's `send_from_directory("/data/letters", name)`.

### 12. Letter ownership (#5, L)
- **Gap:** `app.py:74-77` never links a letter to the logged-in patient.
- **Risk:** any patient who knows or guesses a file name can read another patient's medical letter.
- **Change:** add a `letters` table with `patient_id` and file name, and assign existing files to patients. Look up by letter id and session user, and return 404 when nothing matches.

### 13. SSRF (#27b, S)
- **Gap:** `app.py:71` requests any URL and follows redirects.
- **Risk:** a logged-in patient can read internal services or cloud metadata through the server.
- **Change:** allow only HTTPS URLs on a configured list of avatar hosts, disable redirects, and reject hosts that resolve to private addresses.

### 14. Concurrent exports (#10b, S)
- **Gap:** `app.py:83-84` shares one output file between all requests in a container.
- **Risk:** two simultaneous exports can give one patient the other's document.
- **Change:** write each export to its own `tempfile` directory and delete it after the response.

### 15. Session management (#4a, M)
- **Gap:** `app.py:33` issues a cookie the server cannot revoke, valid for Flask's default 31 days. There is no logout.
- **Risk:** a stolen session keeps access to medical data even after the patient resets the password.
- **Change:** add a session version to `patients` and check it in `me()`. Increase it on password reset and on a new logout route. Set a shorter session lifetime.

### 16. Unbounded avatar responses (#32, S)
- **Gap:** `app.py:71` reads the whole response into memory.
- **Risk:** a logged-in user can exhaust a container's memory with a few large URLs.
- **Change:** stream the response and stop at a fixed limit, such as 2 MB.

### 17. Payment key in the image (#3, S)
- **Gap:** `Dockerfile:4-5` stores `PAYMENTS_KEY` in the image configuration.
- **Risk:** anyone who can pull the image can read the key.
- **Change:** rotate the key, then remove both lines. `app.py` does not read it; if it is needed later, supply it at runtime.

### 18. Database connection encryption (#29a, S)
- **Gap:** `app.py:18` disables TLS to Postgres.
- **Risk:** anyone on the network path can read diagnoses, password hashes and database traffic.
- **Change:** use `sslmode="verify-full"` with the server's CA certificate. Confirm first that Postgres has TLS enabled.

### 19. Reverse proxy and TLS (#1b and #29c, M)
- **Gap:** no nginx configuration is tracked, and `app.py` does not configure trusted forwarded headers.
- **Risk:** plain HTTP, missing body limits or a failed container staying in rotation cannot be ruled out, and IP-based limits would see only nginx's address.
- **Change:** commit the nginx config with the three upstreams, failure handling, HTTPS redirect, modern TLS, certificate renewal and `client_max_body_size`. Add Werkzeug's `ProxyFix` for exactly one proxy.

### 20. Production server and shutdown (#22b and #31a, S)
- **Gap:** `Dockerfile:7` starts the development server.
- **Risk:** it is not built for public traffic, and each deployment can cut off bookings in progress.
- **Change:** add `gunicorn` and start it with an exec-form `CMD` and a graceful timeout. This needs a new dependency because Flask and the standard library provide no production server.

### 21. Docker hardening (#31b, S)
- **Gap:** `Dockerfile:1-3` uses an unpinned base image, runs as root and copies the whole directory, including `.git`.
- **Risk:** a rebuild can change Python versions unexpectedly, local secret files can enter the image, and an exploited route runs as root.
- **Change:** pin the base image by version and digest, add a non-root `USER`, and add a `.dockerignore`.

### 22. Browser security headers (#28, S)
- **Gap:** no response in `app.py` sets CSP, HSTS, `nosniff`, `Referrer-Policy` or frame restrictions.
- **Risk:** any injected script runs without a second barrier, and browsers may try plain HTTP first.
- **Change:** set the headers in an `after_request` hook. Move the inline handler and style in `templates/home.html:1` to static files so that CSP needs no `unsafe-inline`.

### 23. Encryption at rest (#29b, M)
- **Gap:** `schema.sql:1` stores diagnoses as plain text, and the repository shows no encryption for the database disk or `/data/letters`.
- **Risk:** a copied disk or volume exposes medical records.
- **Change:** enable and document encryption for the database and letter volumes, with keys stored elsewhere. Record whether `diagnosis` also needs field encryption.

### 24. Dependencies (#20, S)
- **Gap:** `requirements.txt:1-4` leaves Werkzeug, Jinja2, urllib3 and other transitive packages unpinned.
- **Risk:** two builds of the same commit can differ, and vulnerable versions go unnoticed.
- **Change:** commit a fully pinned requirements file with hashes, and enable dependency alerts at the repository host.

### 25. Penetration testing (#24b, S)
- **Gap:** the repository has no test scope, schedule or record of findings.
- **Risk:** access flaws in a public medical service may first be found by an attacker.
- **Change:** add a document with scope, schedule and findings tracking. Schedule the first test after items 1-16 are fixed.

### 26. Payment webhook (#25b, M)
- **Gap:** `app.py:87-90` trusts any JSON body.
- **Risk:** anyone can restore any deleted booking by sending its sequential id, and a repeated event can undo a later cancellation.
- **Change:** verify the provider's signature over the raw body, reject old timestamps, and store event ids under a unique constraint. The provider is not named in the repository, so its signature scheme must be confirmed.

### 27. Mass assignment (#6a, S)
- **Gap:** `app.py:55-58` lets a patient set `diagnosis`, `role`, `email`, `pw` and `id`.
- **Risk:** patients can alter their medical record, grant themselves a role that later code may trust, or lock themselves out by storing an unhashed password.
- **Change:** accept only `name` and return 400 for other fields. Email changes need their own verified flow.

### 28. Partial profile updates (#11, S)
- **Gap:** `app.py:58` commits once per field.
- **Risk:** if the second field fails, the first stays saved although the client receives an error.
- **Change:** validate all fields first, then write them in one `UPDATE`. If 6a is merged first and leaves only `name` writable, this gap is closed.

### 29. Duplicate bookings (#10a, M)
- **Gap:** neither `app.py:64` nor `schema.sql:2` prevents repeated bookings.
- **Risk:** a double click or retry creates two appointments. There is also no clinic or slot column, so conflicts between patients cannot be detected.
- **Change:** remove existing duplicates and add a unique index on `(patient_id, starts_at)` for bookings that are not deleted. Return 409 on conflict. Slot capacity needs a separate product decision.

### 30. Time zones (#34a, L)
- **Gap:** `schema.sql:2` stores no zone, `app.py:64` accepts any offset, and `remind.py:7` uses the container's clock.
- **Risk:** appointments and reminders can be wrong by hours, especially around daylight saving changes.
- **Change:** convert `starts_at` to `TIMESTAMPTZ` using the confirmed clinic zone, require or assign a zone on input, use an aware clock in `remind.py`, and display clinic time.

### 31. Backups (#14a, M)
- **Gap:** the repository shows no backup of Postgres or `/data/letters`.
- **Risk:** a lost disk or mistaken deletion could permanently destroy bookings and medical letters.
- **Change:** add a scheduled, encrypted, off-host backup of both with a stated retention period. If one already exists elsewhere, document it.

### 32. Migrations (#15, M)
- **Gap:** `schema.sql:1-2` works only on an empty database.
- **Risk:** the schema changes in this report would be applied by hand, with no record of what ran.
- **Change:** add numbered SQL migrations and a small `psycopg2` runner that records applied versions. Merge this before the other schema changes.

### 33. Payment, email and PDF failures (#16, S)
- **Gap:** `app.py:42`, `remind.py:9` and `app.py:83` ignore failed results.
- **Risk:** rejected reset emails and reminders look sent, and a failed export can return an old PDF.
- **Change:** call `raise_for_status()` on mail responses and use `check=True` for `pdfgen`. Log failures and return a safe error where this does not reveal whether an account exists.

### 34. Reminder job (#26, M)
- **Gap:** three containers run `remind.py`, and one exception at `remind.py:9` ends the run.
- **Risk:** patients receive three reminders, or none if an earlier email times out. Nobody is told about a missed run.
- **Change:** add a `reminded_at` column and claim each booking atomically. Handle failures per email with limited retries, and report each completed run to a monitor.

### 35. Soft-deleted bookings (#18b, S)
- **Gap:** `app.py:95` and `remind.py:8` include rows with `deleted_at` set.
- **Risk:** patients see and are reminded of cancelled appointments.
- **Change:** add `deleted_at IS NULL` to both queries.

### 36. Booking cancellation (#33d, M)
- **Gap:** `templates/home.html:1` calls an undefined function, and no route cancels a booking.
- **Risk:** clicking does nothing, so a patient may believe an appointment was cancelled.
- **Change:** add a POST route that sets `deleted_at` only where the booking id and patient id both match, and connect the control to it. Merge 18b first.

### 37. Login, booking and reset pages (#33c, M)
- **Gap:** only the home page has a template. Opening the emailed reset link sends GET to a POST-only route and returns 405.
- **Risk:** unless an untracked front end exists, patients cannot log in, book or finish a reset in a browser.
- **Change:** add the three forms and their GET routes. The reset page must not use up the token when opened.

### 38. Malformed input (#6b, S)
- **Gap:** `app.py:48`, `app.py:64` and `app.py:89` do not handle invalid values. Past bookings and empty passwords are accepted.
- **Risk:** simple mistakes return 500, which hides real faults, and patients can save unusable or weak data.
- **Change:** validate token, date, JSON shape and password length, and return 400 with a safe message.

### 39. Login status code (#25a, S)
- **Gap:** `app.py:32` returns 200 for a failed login.
- **Risk:** monitoring and clients count password attacks as successful requests.
- **Change:** return 401.

### 40. Health checks (#22a, S)
- **Gap:** the app has no liveness or readiness route.
- **Risk:** a container that cannot reach Postgres may keep receiving patients.
- **Change:** add `/healthz` without dependencies and `/readyz` with a short database check. Neither should return internal details.

### 41. Uptime monitoring (#13c, S)
- **Gap:** no outside check of the site is recorded.
- **Risk:** if the host fails, patients may be the first to notice.
- **Change:** configure an external HTTPS check with a named recipient, and document it in `README.md`.

### 42. Monitoring, alerting and error tracking (#13b, M)
- **Gap:** errors, latency, database connections and disk use are not measured or sent to anyone.
- **Risk:** failed bookings or payment events can continue unnoticed.
- **Change:** report unhandled errors through standard-library logging to a monitored destination, without patient data. Collect nginx and Postgres metrics, and define alerts for error rate and saturation.

### 43. Logging (#13a, S)
- **Gap:** the application records no events of its own.
- **Risk:** login attacks, denied access and payment faults cannot be reconstructed.
- **Change:** write JSON logs to stdout with a request id, event and user id. Exclude tokens, diagnoses and email addresses.

### 44. Audit trail (#30b, M)
- **Gap:** changes to profiles and bookings, and access to letters, are not recorded.
- **Risk:** the clinic cannot show who viewed or changed medical data.
- **Change:** add an `audit_log` table with actor, action, target and time. Give the application's database role insert rights only.

### 45. Data privacy (#30a, M)
- **Gap:** there is no personal data export, erasure process or stated retention period.
- **Risk:** patient requests need manual database work, which can miss bookings or letters.
- **Change:** add an operator command that exports or erases one patient's rows and letters, subject to the clinic's retention rules. Document the data sent to the mail provider.

### 46. Disaster recovery (#14b, S)
- **Gap:** `README.md:1-2` has no recovery procedure.
- **Risk:** rebuilding after a failure depends on memory, and an untested backup may not restore.
- **Change:** add a runbook with rebuild steps, acceptable data loss, target recovery time and the date of the last restore test.

### 47. Infrastructure as code (#31d, M)
- **Gap:** the containers, database, cron and letter storage exist only as one README sentence.
- **Risk:** the service cannot be reliably recreated, and letters may be missing on some containers if storage is not shared.
- **Change:** commit the deployment definition, including the shared letter volume and cron schedule, without secrets.

### 48. Startup configuration (#21, S)
- **Gap:** `app.py:18` reads `DATABASE_URL` only when a query runs.
- **Risk:** a wrongly configured release looks started, then fails on patient requests.
- **Change:** check all required variables when `app.py` loads, and add an example file containing names only.

### 49. Missing export tool (#31c, S)
- **Gap:** `Dockerfile:1-7` does not install the `pdfgen` command used at `app.py:83`.
- **Risk:** exports fail in an image built from this repository.
- **Change:** install a pinned version of `pdfgen` in the image and check it during the build.

### 50. Indexes (#18a, S)
- **Gap:** `schema.sql:2` has no index on `patient_id` or `starts_at`.
- **Risk:** each home page view scans all bookings for about 40,000 patients, and gets slower as history grows.
- **Change:** create indexes on `(patient_id, starts_at)` and `(starts_at)` with `CREATE INDEX CONCURRENTLY`. If 10a adds its partial unique index first, check whether the first one is still needed.

### 51. Tests (#24a, M)
- **Gap:** the repository has no tests.
- **Risk:** a change can break login, patient isolation or booking unnoticed.
- **Change:** add `unittest` tests with Flask's test client and a disposable Postgres. Cover login, reset, booking, letter access and the webhook, plus one login-to-booking path.

### 52. CI (#23, S)
- **Gap:** no pipeline runs on changes.
- **Risk:** broken code or an image that does not build can reach the default branch.
- **Change:** add a pull request workflow that runs the tests and builds the image, then require it before merging. This needs 24a and a hosted remote.

### 53. Staging (#31e, M)
- **Gap:** no pre-production environment is described.
- **Risk:** migrations and payment changes are first tried on live patient data.
- **Change:** add a staging configuration with synthetic patients and test payment keys, using the deployment definition from 31d.

### 54. Email letter case (#34b, M)
- **Gap:** `schema.sql:1` and `app.py:30` treat `A@x.com` and `a@x.com` as different addresses.
- **Risk:** patients can fail to log in because of a capital letter, and one person can have two accounts.
- **Change:** resolve existing duplicates, add a unique index on `lower(email)`, and compare in lower case at login and reset.

### 55. Accessibility (#33a, S)
- **Gap:** the cancel control in `templates/home.html:1` cannot receive keyboard focus and has no name. The page has no title or language.
- **Risk:** keyboard and screen reader users cannot identify or use it.
- **Change:** use a labelled `<button>` and a semantic list, and add `lang` and `<title>`.

### 56. Mobile layout (#33b, S)
- **Gap:** `templates/home.html:1` fixes the page at 1200px.
- **Risk:** phone users must zoom and scroll sideways to read appointments.
- **Change:** add a viewport tag, and replace the fixed width with `max-width` and touch-sized controls.

### 57. Project documentation (#35, S)
- **Gap:** `README.md:1-2` omits setup, configuration, schema, release and rollback steps.
- **Risk:** a new maintainer cannot run the project reliably or tell which commit is in production.
- **Change:** document those steps in `README.md`, and label each image with its commit id.
