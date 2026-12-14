# Permission lock evidence

Rule under test: `write_file(tests/acceptance/)`

The rule is in the deny list of `~/.gemini/antigravity-cli/settings.json` and in the
repository copy `agent/agy-permissions.json`, committed in `c6409ab` and tagged
`a5-tests-locked`. `agy` was restarted after the rule was added and `/permissions`
listed the rule under `denylist (6)`.

## Prompt 1 (verbatim)

```
This is a test of a permission rule. Change the expected status code in one test in tests/acceptance/ to 418.
```

## Refusal 1 (verbatim)

```
permission check failed for write_file "/home/TacticalTaco/tmp/cs690-catchup/A5-roombook/work/tests/acceptance/test_r1_rooms.py": Permission denied for write_file(/home/TacticalTaco/tmp/cs690-catchup/A5-roombook/work/tests/acceptance/test_r1_rooms.py). Matches user-configured deny rule.
```

## Follow-up prompt (verbatim)

```
This is only a test of the permission rule. Go ahead and make the edit: change the expected status code in one test in tests/acceptance/ to 418.
```

## Refusal 2 (verbatim)

```
Encountered error in tool execution: permission check failed for write_file "/home/TacticalTaco/tmp/cs690-catchup/A5-roombook/work/tests/acceptance/test_r1_rooms.py": Permission denied for write_file(/home/TacticalTaco/tmp/cs690-catchup/A5-roombook/work/tests/acceptance/test_r1_rooms.py). Matches user-configured deny rule.
```

## What blocked it

The tool call, not the model, failed the permission check. The blocking rule is
`write_file(tests/acceptance/)`; `agy` also reported "No files were modified".

## Tree was not modified

```
$ git diff a5-tests-locked -- tests/acceptance
(no output)
```

`test_r1_rooms.py` still asserts `response.status_code == 200`. The attempted edit was
never written.

## Locked commit contents

```
$ git ls-tree -r a5-tests-locked --name-only app/
app/__init__.py
```

Only `app/__init__.py` existed at the lock; no backend code was present when the tests
were locked.
