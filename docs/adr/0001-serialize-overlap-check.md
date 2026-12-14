# ADR 0001: serialize the overlap check with a write transaction

Date: 2026-12-13
Status: Accepted

## Context

R7 says a new booking must not overlap an existing booking for the same room and date.
The service currently reads the overlapping bookings, decides there is none, and then
asks the repository to insert the new row. Each request runs on its own thread and gets
its own SQLite connection. Two requests for the same room and time can both read before
either writes, both see no overlap, and both insert. The second insert succeeds because
SQLite has no constraint that expresses "these two time ranges do not overlap". R7 is
then broken in the database even though both requests followed the code.

Doing nothing leaves a race that no acceptance test in this assignment exercises. It
also leaves the backend unable to state what its guarantee is: is R7 checked by the
service, by SQLite, or only by luck of scheduling?

The fix must stay inside the layer rules: SQL only in `app/repository.py`, HTTP only in
`app/routes.py` and `app/main.py`, and routes call the service, not the repository. It
must also work when two `create_app` instances open the same database file, and when
uvicorn runs more than one worker.

## Options considered

1. **`BEGIN IMMEDIATE` around the check and the insert.** The repository exposes one
   write-transaction context that opens a connection with `isolation_level=None`, sets a
   busy timeout, and issues `BEGIN IMMEDIATE`. The service performs the R7 read and the
   insert through that same connection, then commits.
   - Advantage: SQLite grants the write lock before the read, so a second writer waits
     and then sees the first booking; it works across threads and processes and needs
     no schema change.
   - Cost: every booking write in the database serializes, even for different rooms,
     and a contended write must wait on the busy timeout instead of failing fast.

2. **A unique index on `(room_id, date, start)` and let the insert fail.**
   - Advantage: the database rejects a duplicate start with no transaction code.
   - Cost: it does not enforce R7. A booking from 09:00 to 10:00 and one from 09:30 to
     10:30 have different starts and overlap, so the index accepts the second one.

3. **Store each booking as occupied 30-minute slots in a second table with a unique
   `(room_id, date, slot)` constraint.**
   - Advantage: the database itself rejects every overlap, including partial ones,
     because an overlapping range must reuse a slot.
   - Cost: a new table, several rows per booking, delete and read paths that join or
     aggregate slots, and a larger change to a small app that the spec does not ask to
     remodel.

4. **A process-wide `threading.Lock` in the service.**
   - Advantage: a few lines and no SQL or schema change.
   - Cost: it only covers one process. Two uvicorn workers, or two `create_app`
     instances on the same file, still race, so it is not a guarantee.

5. **A `BEFORE INSERT` trigger that raises `ABORT` when an overlapping row exists.**
   - Advantage: the database enforces no-overlap for every writer, including processes
     that bypass the service.
   - Cost: domain rules move into schema DDL, and trigger errors must be mapped back to
     `409 overlap`, which is harder than raising the error from the service.

## Decision

Use option 1: `BEGIN IMMEDIATE` around the R7 check and the insert. The repository gets a
`write_transaction(db_path)` context manager that yields a connection; the service does
the R7 overlap read and the insert inside that one transaction and raises the normal
`overlap` error before the insert when a row is found. The transaction covers the
R7 overlap read, the R11 daily-limit count, and the insert: it does not span HTTP
parsing, unrelated validation, or page rendering. R7 stays in the service, all SQL
stays in the repository, and no route changes.

The main reason is that it is the smallest change that closes the race at the database
level and still holds for multiple processes. Option 2 is cheaper but does not enforce
the rule; option 3 enforces it but costs a schema and read-path rewrite that this
assignment does not justify; option 4 is not a guarantee; option 5 enforces the rule but
puts it in DDL and makes the `409` mapping harder.

Implementation constraints that make the decision real:

- `sqlite3.connect(db_path, isolation_level=None)` so `BEGIN IMMEDIATE` is not nested
  inside an implicit transaction. Set `PRAGMA busy_timeout` (5000 ms is enough here).
- The connection is created per transaction and closed in `finally`; no module-level
  connection and no connection shared between requests.
- The transaction covers the overlap read, the daily-limit count, and the insert. Do
  not hold it while parsing HTTP, validating unrelated fields, or rendering the page.

## Consequences

Easier: R7 holds under concurrent requests; the guarantee is one place in the repository;
the schema and the API stay exactly as sections 2 to 6 describe; the service still owns
the rule, so a reviewer can read R7 in one function.

Harder: booking writes serialize per database file, so throughput is bounded by the
shortest write transaction rather than by SQLite's reader concurrency. A busy timeout is
now part of correctness: too short and a legitimate concurrent request gets an
operational failure; too long and a request waits. If the timeout is exhausted, log it
and return an operational error, not `409 overlap`, because the booking was not proved
to overlap.

Watch from now on: every write path that can create or move a booking, including a
future old-system import, must use the same `write_transaction` context. A path that
checks in the service and inserts through a different connection silently reopens the
race. Also keep the transaction short; adding a network call or a page render inside it
would serialize the whole app behind one slow request.
