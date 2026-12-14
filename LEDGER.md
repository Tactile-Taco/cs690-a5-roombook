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

