# Provenance Ledger

Write one entry per reviewable change, when the work is done, using exactly the schema
in HANDOUT.md. Put the prompts you typed into AI tools in `prompts/` and name the file in
the entry's `prompts` field. When a subagent did the work, name it in the `tool` field.

## Worked example (not graded; leave it here and add your entries under "My entries")

This shows the level of detail expected. The change is not part of this assignment, and
the commit SHA, date and numbers are made up.

```
## Entry 0
artifact:  commit 3f9c2ab, GET /api/health in app/routes.py (example only)
tool:      Claude Code 2.1.x, main agent, Claude Opus model, 2031-03-01
prompts:   asked for a health endpoint that returns {"ok": true}; prompts/00-health.txt
review:    read the diff. The agent also added a "version" field and a new package to
           read it from git; I rejected both because the request did not ask for them,
           and kept only the endpoint.
checks:    python -m pytest: 41 passed. python tools/check_layers.py: passed.
evidence:  request from the operations team, ticket OPS-12
risk:      no test checks the endpoint under load; not needed for this change.
```

## My entries

## Entry 1
artifact:  commit a989b98, docs/spec.md section 7: decisions D1-D6 and the
           `daily_limit` bullet under "Proposed, not built"
tool:      Antigravity CLI 1.5.30 (agy), default model, 2026-12-13
prompts:   prompts/03-clarify.txt
review:    read all eleven questions. Q1 (the daily limit) and Q9 (concurrency) should
           not have been in the spec, so I sent Q1 to "Proposed, not built" and Q9 to
           the ADR. I accepted D1-D6: each only fixes an error code or definition, so
           none changes behavior on a request the spec already accepts or rejects. For
           Q2, Q10 and Q11 I did not invent rules; I used the plain reading of the spec.
checks:    git diff docs/spec.md (only section 7 changed); list of questions Q1-Q11
evidence:  list of questions Q1-Q11; deltas D1-D6
risk:      questions left to be dealt with via normal reading: Q2 (GET precedence),
           Q10 (path resolution), Q11 (what to do with unsupported methods)

## Entry 2
artifact:  tests/acceptance/ plus the a5-tests-locked tag (commit c6409ab)
tool:      Antigravity CLI 1.5.30 (agy) with test-writer subagent and default model,
           2026-12-13
prompts:   prompts/04-tests.txt and prompts/04-lock-test.txt
review:    I read all 38 tests against the spec before the tag and checked every
           boundary (3 hours, 08:00, 22:00, touching, 40/41 characters, 2031-02-30). I
           kept the 38-test set and rejected the agent's extra happy-path variants. I
           confirmed zero tests passed before the backend and that the 418 edit was
           blocked by the write_file(tests/acceptance/) rule, not by the model.
checks:    python tools/check.py tests: 38 collected, 0 passed, 38 failed or errored;
           git diff a5-tests-locked -- tests/acceptance: empty
evidence:  the a5-tests-locked tag plus evidence/permission-denied.md
risk:      tests are checked only by reading them, not against the reference backend

## Entry 3
artifact:  app/repository.py and the Task 1 commit (a83a443)
tool:      Antigravity CLI 1.5.30 (agy), default model, 2026-12-13
prompts:   prompts/06-task1.txt
review:    I read the whole file. One connection per call and explicit field serializers;
           no SQL anywhere else. I accepted dropping REFERENCES rooms(id) because the
           spec never asks for a foreign key and SQLite does not enforce it by default,
           so nothing observable changes. I rejected a helper that returned dict(row)
           because it leaks columns.
checks:    python tools/check_layers.py: FAILED, only L4 (app/main.py, app/routes.py,
           app/service.py, app/models.py missing). python -m pytest tests/acceptance:
           2 failed, 36 errors, all ModuleNotFoundError: No module named 'app.main'.
evidence:  the diff for Task 1 and the line "L1" of the file check_layers.py
risk:      the overlap read and the insert happen in two separate calls, so two
           simultaneous requests can potentially both pass R7 (that's addressed by the
           ADR in Part 9); the absence of "REFERENCES rooms(id)" is deliberate as the
           spec does not ask for it

## Entry 4
artifact:  app/models.py, app/service.py and the Task 2 commit (f4ec9e0)
tool:      Antigravity CLI 1.5.30 (agy), default model, 2026-12-13
prompts:   prompts/06-task2.txt
review:    I read both files line by line. R3, R4, R5, R6 and R7 run in the same order
           specified so the table will not change if a POST fails and the name will be
           trimmed once, and the trimmed value is stored. I rejected the overlap check
           with pydantic models since it is easy to keep error body as per R9 with plain
           dictionaries. And the times are already formatted as a canonical "HH:MM".
checks:    python tools/check_layers.py: FAILED, only L4 (app/main.py, app/routes.py
           missing). python -m pytest tests/acceptance: 2 failed, 36 errors, all
           ModuleNotFoundError: No module named 'app.main'.
evidence:  the Task 2 diff and the R9 ordering in service.create_booking
risk:      room_id 1.0 is rejected since it is not an int instance (that matches R3's
           "integer" but is not as wide as D4's wording) and the acceptance suite does
           not test this case

## Entry 5
artifact:  app/routes.py, app/main.py and the Task 3 commit (df47768)
tool:      Antigravity CLI 1.5.30 (agy), default model, 2026-12-13
prompts:   prompts/06-task3.txt
review:    I read both files. The POST body is parsed from raw bytes, so a malformed body
           gets the R9 body instead of the detail FastAPI would generate, and the DELETE
           returns a 204 with an empty body. I rejected the usage of StaticFiles because
           the spec mentions only three files that should be served and FileResponse
           ensures that the frontend/ directory does not change. I have also checked
           that the R9 handler works for both AppError and RequestValidationError.
checks:    python tools/check_layers.py: L1-L5 OK; python -m pytest tests/acceptance:
           38 passed
evidence:  the Task 3 diff, R9 exception handlers
risk:      three page routes are dependent on frontend/ directory layout, and a missing
           file would lead to a 500. An unsupported method on the /api/bookings endpoint
           would be handled by FastAPI and lead to the 405 body that we are not allowed
           to use according to the spec

## Entry 6
artifact:  evidence/review.md, evidence/contract-check.md and the report answer (no fix
           commits)
tool:      reviewer and contract-checker subagents under Antigravity CLI 1.5.30 (agy),
           default model, 2026-12-13
prompts:   prompts/07-reviews.txt
review:    I read both reports in full and saved them, unchanged, as returned. The
           reviewer found nothing, so no fix is needed for it. The contract-checker has
           found a mismatch on daily_limit that is not defined in spec version 1. I have
           rejected that because it's not in the spec, but Part 8 will add R11 for it.
checks:    python -m pytest: 38 passed; check_layers: L1-L5 OK
evidence:  evidence/review.md, evidence/contract-check.md and REPORT.md question 4
risk:      The agents read the text reports only and cannot test any runtime behavior.
           Thus, a bug related to time or paths could be passing both reports.

## Entry 7
artifact:  app/models.py and app/service.py (commit 6628ab9)
tool:      Antigravity CLI 1.5.30 (agy), default model, 2026-12-13
prompts:   prompts/08-r11.txt
review:    I read the R11 diff. The count is done across all rooms of a date, after the R7
           overlap check. The check uses strip().casefold() for both names to compare,
           and the stored name has the original case. I cross-checked the order of the
           R9 features, R3, R4, R5, R6, R7, R11, and accepted the failure of the single
           locked test rather than change R11 for it.
checks:    python -m pytest: 42 passed, 1 failed
           (test_r2_orders_by_room_then_start); check_layers: L1-L5 OK
evidence:  R11 is in docs/spec.md, there are 5 R11 tests, and they commit in the order
           spec, tests, code
risk:      locked test test_r2_orders_by_room_then_start now fails with R11 enabled
           because it books "Ana" three times in one date, but we are okay with this
           since the spec wins over the tests and the test is not allowed to be edited

## Entry 8
artifact:  docs/adr/0001-serialize-overlap-check.md, app/repository.py,
           app/service.py and the "Serialize overlap check" commit (8296eb6)
tool:      Antigravity CLI 1.5.30 (agy), default model, 2026-12-13
prompts:   prompts/09-concurrency.txt, prompts/09-serialize.txt
review:    I chose BEGIN IMMEDIATE over the trigger and the slot table because it keeps
           R7 and R11 in the service and needs no schema change. I read the diff: one
           connection, BEGIN IMMEDIATE, ROLLBACK when the service raises, COMMIT only
           on success, close in finally. I amended the ADR so the transaction covers
           the R11 count too, because the same race could otherwise allow a third
           booking.
checks:    python -m pytest: 42 passed, 1 failed
           (test_r2_orders_by_room_then_start); check_layers: L1-L5 OK
evidence:  ADR sections, BEGIN IMMEDIATE path
risk:      busy-timeout failure path untested; the transaction now serializes all
           booking writes; test_r2_orders fails (R11)

## Entry 9
artifact:  tests/legacy/test_old_format.py, legacy/old_format.py, the
           characterization commit (3ee7fdf) and the refactor commit (ab95dcb)
tool:      Antigravity CLI 1.5.30 (agy), default model, 2026-12-13, with the main
           agent (not the test-writer, whose rules forbid expected values from running
           code)
prompts:   prompts/10-refactor.txt
review:    I ran the original file for every one of the 21 expected values and pinned
           the seven BUG-marked wrong results (six distinct wrong behaviors) with BUG
           comments. I read the refactor: the repeated split is gone, the magic values
           have names, both functions have type hints and docstrings, and every result
           and exception is unchanged. I did not edit a test to fit the refactor.
checks:    21 passed on the original and 21 passed on the refactor
evidence:  the seven "# BUG: pinned, not fixed" tests and the type hints
risk:      the pinned wrong values (24:00 noon, 12:00 midnight, unpadded minutes,
           lowercase pm, first-letter-only capitalization, noon start 24:30) will make
           a real fix fail these tests until they are updated
