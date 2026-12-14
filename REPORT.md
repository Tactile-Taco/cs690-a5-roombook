# Assignment 5 report

Name: Luke Hill
Agent tool and version (Claude Code or Antigravity CLI): Antigravity CLI 1.5.30 (agy)

Answer each question in two to five sentences, below the question, unless it asks for a
table. Point to commits, files, tests or rule IDs where you can.

## 1. Clarify (Part 3)

How many questions did the agent list? Which one, if guessed wrong, would have changed
the backend's behavior the most, and what did you decide?

The agent listed eleven questions, Q1 to Q11. The one that would have changed the backend
most was Q1, the daily_limit message the page already handles: if we had treated it as a
rule, every third booking on a date would have been rejected from the start and several
acceptance tests would have needed different names. I put it under Proposed, not built
and left the rule to Part 8. Q9, the read-then-insert race, went to the ADR instead of
becoming a rule.

## 2. Tests before the lock (Part 4)

Name one weak test you found before the lock and how you fixed it. Did any locked test
turn out to be wrong later? If so, which test, which rule, and why.

Before the lock, the agent's first pass produced 40 tests with extra happy-path variants
(for example "rooms unchanged after booking and cancel" and a separate monotonic-id
test); I replaced that set with the 38 canonical tests from `drafts/acceptance-tests.md`
and checked every boundary by reading. After R11 was added, the locked test
`test_r2_orders_by_room_then_start` turned out to conflict with the new rule: it creates
three bookings for "Ana" on `2031-03-14`, so the third is now `409 daily_limit`. I did
not edit the locked test; the spec wins, and that one test is expected to fail.

## 3. The plan (Part 5)

What did you reject from the plan, or add to "Not in this change", and why?

I rejected an ORM and any new package, login and ownership checks, capacity checks,
past-date checks, concurrency work before the ADR, daily_limit before Part 8, and any
extra endpoint, field, status or error code. Every one is in Not in this change. The
reason is sections 4 to 6: nothing outside them may be built, and building the page's
daily_limit early would have broken the spec-first order.

## 4. Review findings (Part 7)

One row for every finding in `evidence/review.md` and `evidence/contract-check.md`.

| # | Agent | Finding, in a few words | Fixed (commit SHA) or rejected (reason) |
|---|---|---|---|
| 1 | contract-checker | page maps daily_limit, spec and backend do not define it | rejected (daily_limit is not in the spec; it becomes R11 in Part 8) |

## 5. The spec change (Part 8)

Did the contract checker, or any earlier step, notice that the page already handles an
error code the spec did not define? Why does a change go spec, then test, then code, in
three commits?

The contract-checker found it: daily_limit is in the page's MESSAGES but not in spec
version 1, and the reviewer independently noted R11 was only proposed. Spec, then test,
then code keeps the source of truth ahead of the test, and the test ahead of the
implementation: the new test failed for the right reason (expected 409, got 201) before
any code changed and the commit order proves that the rule, the test and the code were
each reviewed on their own.

## 6. Where the lock stops (Part 4)

Name one way an agent could still change a locked test despite your deny rule, and what
in this assignment would catch it.

The deny rule matches the write_file call, so an agent could still change a locked test
through a different tool or a shell command, for example replace_file_content, sed -i, or
deleting and recreating the file. What catches it is the tag: the grader compares every
file in tests/acceptance at a5-submit with a5-tests-locked, and check.py reports a
changed or deleted locked file.

## 7. Legacy parser (Part 10)

Which odd behaviors did you pin? Did the agent's first refactor change any behavior, and
how did you find out? Before fixing one of these bugs for real, what would you check?

I pinned noon as 24:00, midnight as 12:00, lowercase pm ignored (03:00), minutes not
padded (09:5), only the first letter capitalized (Bo chen), and a noon start as 24:30
plus ValueError, IndexError and KeyError for the odd rows. The refactor kept every one of
those; all 21 tests passed unchanged before I accepted it. Before fixing a bug for real I
would confirm the intended behavior with the old system's owner, change the test in the
same commit as the fix, and re-run the sample CSV.

## 8. The agent team

What did giving each agent one job and its own tools buy you? Name one thing that went
wrong with an agent and how you caught it.

The test writer could only write tests, so it worked from the spec and couldn't make the
code fit the test; the reviewer and contract checker could not edit, so they had to
report issues instead of fixing their way past them. One thing went wrong, the test
writer's first pass wrote 40 tests with extra happy-path cases instead of the planned 38
and I caught this by reading every file against the plan before the lock. The 418 attempt
also showed that the permission rule, not the model, doing the blocking.

## Screenshot

`evidence/page.png` shows the page with at least one booking made through your backend.
