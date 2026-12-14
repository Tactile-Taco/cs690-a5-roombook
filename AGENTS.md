# AGENTS.md

## Project

RoomBook, a study-room booking app. The page in `frontend/` is finished and belongs to
another team. The backend in `app/` is built to match `docs/spec.md`.

## General rules

- Read `docs/spec.md` before every change. The spec is the source of truth: when code
  and spec disagree, the spec wins. When the spec is unclear, stop and ask. Do not guess.
- Never edit anything in `frontend/`.
- Never change a test in `tests/acceptance/` to make code pass.
- Do only the task you were given. Do not add endpoints, fields, error codes, rules,
  packages or features that the spec does not ask for.
- Python 3.11 or later. Use only the packages in `requirements.txt`.
- Run the tests with `python -m pytest`.

## Backend rules

- `app/routes.py` speaks HTTP only: parse the request, call the service, return the
  result or the error. It contains no business rule and no SQL.
- `app/service.py` enforces every rule in section 5, in the R9 order. This is the only
  place R1 to R11 are decided.
- `app/repository.py` is the only file that imports `sqlite3` or contains SQL. It opens
  and closes its own connections.
- `app/models.py` holds the request shapes and the typed application error
  (`status`, `code`). It holds no HTTP objects.
- `app/main.py` defines `create_app(db_path: str = "roombook.db")` exactly as section 3
  says: create tables and seed the four rooms when empty, serve the page and its two
  assets, and keep all data in that one file.
- Every error response uses the R9 body `{"error": "<code>", "message": "<text>"}`.
  Error text is built in one place; routes never hand-build error JSON.
- Use `sqlite3` from the standard library. No ORM, no database library, no new package.
- Open a fresh connection per request or repository call (one write transaction may span
  two repository calls) and close it in `finally`. Never keep a module-level or shared
  connection: FastAPI serves requests on several threads.
- Serialize bookings explicitly: a booking has exactly the six fields in section 4 and a
  room exactly the three fields in section 2. Never return `dict(row)` or an internal
  column.
- After every task run `python tools/check_layers.py` and `python -m pytest`, and report
  both results before you stop.
