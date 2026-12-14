# Backend Review Report (`app/`)

Reviewed `app/main.py`, `app/routes.py`, `app/service.py`, `app/repository.py`, and `app/models.py` against `docs/spec.md` (sections 2–7), the Backend rules in `AGENTS.md`, and layer rules L1–L5 in `tools/check_layers.py`.

## Findings

No findings (`0 blocking`, `0 minor`).

## Category-by-Category Verification

- **`create_app(db_path)` and Section 3 / R10 behavior:** No findings. `app/main.py` (`create_app`, lines 18–50) initializes the SQLite schema and seeds the 4 rooms when empty via `service.init_db(db_path)`, stores `db_path` on `app.state.db_path` (no module-level shared state or shared SQLite connection), and uses `CREATE TABLE IF NOT EXISTS` plus a `SELECT COUNT(*) FROM rooms` guard in `app/repository.py` (`init_db`, lines 49–79) so existing data is preserved on subsequent calls.
- **Page routes (`GET /`, `GET /app.js`, `GET /styles.css`):** No findings. `app/main.py` (lines 38–48) serves `frontend/index.html`, `frontend/app.js`, and `frontend/styles.css` via `FileResponse`.
- **R9 error body and R3, R4, R5, R6, R7 (and R11) order:** No findings.
  - Every error uses `AppError` in `app/models.py` (lines 17–28), whose `to_dict()` returns `{"error": self.code, "message": self.message}` (two fields). `app/main.py` registers exception handlers for `AppError` and `RequestValidationError` (lines 25–34), and `app/routes.py` never hand-builds error JSON.
  - `app/service.py` (`create_booking`, lines 157–174) evaluates rules in the exact R9 order: R3 (`_parse_booking_request`), R4 (`_validate_name`), R5 (`_validate_times`), R6 (`repository.room_exists`), and R7 (`_overlaps`) before calling `repository.create_booking`.
  - R11 (`daily_limit`) is listed under "Proposed, not built" in `docs/spec.md` (lines 172–177) and is correctly not implemented.
- **Overlap and touching (R7):** No findings. `app/service.py` (`_overlaps`, lines 127–129; `create_booking`, lines 164–166) checks `start_a < end_b and start_b < end_a` over existing bookings for the same `room_id` and `date`, so touching bookings (e.g., `09:00`–`10:00` and `10:00`–`11:00`) do not overlap, while overlapping intervals raise `AppError(409, "overlap")`.
- **Remaining rules (R1–R6, R8) and Section 2/4/6/7 details:** No findings.
  - R1 (`list_rooms`): `app/repository.py` (lines 9–14, 82–88) seeds the exact 4 rooms and returns them ordered by `id ASC` with the 3 spec fields (`_serialize_room`, lines 28–34).
  - R2 (`list_bookings`): `app/service.py` (lines 142–154) requires a valid `YYYY-MM-DD` real calendar `date` (`422 invalid_request`), parses optional `room_id` with `int()` per D2 (`422 invalid_request`) and checks `room_exists` (`404 room_not_found`), and `app/repository.py` (lines 101–128) orders by `room_id ASC, start ASC` and serializes the 6 spec fields (`_serialize_booking`, lines 37–46). Extra query parameters are ignored (D6).
  - R3 (`_parse_booking_request`, `app/service.py` lines 64–100; `app/routes.py` lines 31–40): parses raw body as JSON regardless of `Content-Type` (D6), rejects non-objects, missing fields, `bool`/`float`/`str` for `room_id` (D4), non-string fields, invalid `YYYY-MM-DD` dates, and invalid `HH:MM` (`00:00`–`23:59`) times with `422 invalid_request`, while ignoring extra object fields.
  - R4 (`_validate_name`, `app/service.py` lines 103–108): strips Unicode whitespace with `.strip()` and enforces length `1..40` (`422 invalid_name`), storing and returning the trimmed name with original case (D3).
  - R5 (`_validate_times`, `app/service.py` lines 111–124): enforces 30-minute boundaries (`% 30 == 0`), `08:00`–`22:00` window, `start < end`, and duration `<= 180` minutes (`422 invalid_time`).
  - R8 (`delete_booking`, `app/routes.py` lines 43–47; `app/service.py` lines 177–181; `app/repository.py` lines 65, 163–171): parses `booking_id` with `int()` (`422 invalid_request`), uses `INTEGER PRIMARY KEY AUTOINCREMENT` so IDs are not reused (D5), returns `404 booking_not_found` when absent, and returns `204` with an empty body on success.
- **Layer rules (L1–L5) and `AGENTS.md` backend rules:** No findings.
  - L1: No `sqlite3` import and no SQL outside `app/repository.py`.
  - L2: No `fastapi` or `starlette` import outside `app/routes.py` and `app/main.py` (`app/models.py` has no HTTP objects).
  - L3: `app/routes.py` imports `app.service` and `app.models` only; it does not import `app.repository` and contains no business rules or SQL.
  - L4: All five required modules (`main.py`, `routes.py`, `service.py`, `repository.py`, `models.py`) exist in `app/`, and `app/main.py` defines `create_app`.
  - L5: No ORM or third-party database library anywhere in `app/`; `app/repository.py` opens a fresh `sqlite3` connection per call and closes it in `finally` (`_connect`, lines 17–25).
- **No extra endpoint, field, status code, or error code:** No findings. Only the spec's page routes and four `/api/*` routes exist; rooms serialize 3 fields and bookings serialize 6 fields; errors serialize 2 fields; only status codes `200`, `201`, `204`, `404`, `409`, `422` and error codes `invalid_request`, `invalid_name`, `invalid_time`, `room_not_found`, `booking_not_found`, `overlap` are used.
