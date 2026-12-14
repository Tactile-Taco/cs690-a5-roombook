# RoomBook backend plan (R1 to R10)

Three bounded tasks build `app/` to `docs/spec.md`. The acceptance tests in
`tests/acceptance/` are locked at `a5-tests-locked` and are not edited. `frontend/` is not
edited.

## Task 1

Create `app/repository.py`: the only module that imports `sqlite3` or contains SQL.

- Tables: `rooms(id, name, capacity)` and
  `bookings(id, room_id, date, start, end, booked_by)`, both with
  `CREATE TABLE IF NOT EXISTS`; booking ids use `AUTOINCREMENT` so ids are monotonic and
  not reused after a cancellation (D5).
- Seed the four rooms `(1, "Quiet Room A", 2)`, `(2, "Quiet Room B", 2)`,
  `(3, "Group Room C", 6)`, `(4, "Group Room D", 8)` only when `rooms` is empty.
- CRUD: `list_rooms`, `room_exists`, `list_bookings` (ordered by `room_id`, then
  `start`), `create_booking`, `delete_booking`.
- One connection per call: every function takes `db_path`, opens its own
  `sqlite3.connect`, and closes it in `finally`; no shared or module-level connection.
- Explicit serializers return exactly the room fields and booking fields from the spec;
  never `dict(row)`.

Done: schema and seeding are idempotent, two `db_path` values are isolated, and
`python tools/check_layers.py` holds L1 and L5 for this file (L4 still reports the
missing modules). Acceptance tests after Task 1: 0 of 38 pass; all still error with
`No module named 'app.main'`.

## Task 2

Create `app/models.py` and `app/service.py`.

- `app/models.py`: `AppError(status, code)`, the one place that builds the R9 body
  `{"error": ..., "message": ...}`, plus a `CreateBookingRequest` dataclass. No HTTP
  objects.
- `app/service.py`: enforces R1 to R8 and the R9 order in one place, calling the
  repository. R3 through R7 run in R9 order before any write: request shape and types
  (R3), trimmed name length 1 to 40 (R4), time rules (R5), room exists (R6), no overlap
  with touching allowed (R7).
- Date/time format and calendar checks, integer parsing per D2, and the R9 error
  precedence are decided only here.
- No `sqlite3`, SQL, `fastapi` or `starlette` imports.

Done: rules are decided in `service.py` and verified directly against a temporary
database; failed calls write nothing; `check_layers.py` holds L1, L2 and L5 (L4 still
reports `routes.py` and `main.py`). Acceptance tests after Task 2: 0 of 38 pass, same
`No module named 'app.main'` reason.

## Task 3

Create `app/routes.py` and `app/main.py`.

- `app/routes.py`: HTTP only. `GET /api/rooms`, `GET /api/bookings` (reads `date` and
  `room_id` from the query string so extra parameters are ignored and errors use the R9
  body), `POST /api/bookings` (parses the JSON body and returns `201`), and
  `DELETE /api/bookings/{id}` (`204`, empty body). It contains no business rule and no
  SQL, and does not import the repository.
- `app/main.py`: `create_app(db_path: str = "roombook.db")` calls `service.init_db`,
  registers the R9 error handler that turns `AppError` into
  `{"error": ..., "message": ...}` with no framework `{"detail": ...}` body, includes the
  router, and serves the page routes: `GET /` returns `frontend/index.html`,
  `GET /app.js` and `GET /styles.css` return those files.
- Data stays in the one SQLite file at `db_path`; different paths never share data and
  the same path sees earlier data.

Done: `create_app` matches section 3, `python tools/check_layers.py` passes L1 to L5,
and all 38 of 38 acceptance tests pass.

## Not in this change

- **R11 / `daily_limit`**: spec version 1 has no daily-limit rule. It stays under
  "Proposed, not built" in `docs/spec.md` section 7 and is not implemented before
  Part 8.
- **An ORM or any database library**: only the standard-library `sqlite3`.
- **New packages**: only what `requirements.txt` already lists.
- **Login, user accounts, or ownership checks**: no accounts exist and anyone can cancel
  any booking (P3).
- **Capacity enforcement**: capacity is shown on the page only and is never checked by
  the backend (P2).
- **Past-date checks**: dates in the past are allowed; the backend never compares a date
  with today (P1).
- **Concurrency locking**: deferred to the ADR in Part 9.
- **Extra endpoints, fields, status codes, or error codes**: only what `docs/spec.md`
  sections 4 to 6 define.
- **Any `frontend/` change**: nothing in `frontend/` changes, and nothing outside `app/`
  is modified except `docs/plan.md` itself.
