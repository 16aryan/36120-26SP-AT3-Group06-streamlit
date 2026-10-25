# Student C controlled reconciliation — 26 October 2026

Malhar Bhavik Brahmbhatt · 26150110 · Group 06.

## Git and recovery evidence

- Working branch: `feature/student-c-streamlit`.
- Original HEAD and remote feature branch: `a7f5477d5b4eb6bd78b2e63aa95a9e30f7f33d49`.
- Audited main, freshly fetched main and new HEAD:
  `52ba75bbe09ee9dafe4ebf6cbcc8f5f3fd3c9306`.
- No new main changes since the audit. Eight existing upstream commits were
  incorporated using `git merge --ff-only origin/main`; no merge commit created.
- Recovery stash retained: `02cb67f89f3a7bbcfbc773913d101e640587ff24`.
  This preserves all originally tracked and untracked work. Ignored local runtime
  files (including `.venv`) remained untouched rather than being moved into Git.
- Persistent external backup:
  `D:\uni - advml\advml at3\student-c-streamlit-backup-20261026`.
  Contains `student-c.patch`, `all-tracked.patch`, `all-original-untracked.zip`
  and `stash-commit.txt`. The initial temporary backup path was not persistent
  between sandbox commands; the persistent backup was regenerated from the
  immutable stash before fast-forwarding.
- Student C patch SHA256:
  `B53C5D5AB51302B851CCBBFE01628C5D87F9690D3FABEF851CAE825BAC5C893B`.
  Patch inspection confirmed only C documentation, homepage integration/token
  provenance and C repository/service identity changes, relative to audited main.
- Patch applied with `git apply --3way`, without conflicts. Only C's additional
  files were restored from the stash's untracked parent. Original untracked
  `CONTRIBUTIONS.md`, `students/student_d.py`, `tests/test_student_d.py` were
  deliberately not restored; these now come from main.
- Do not pop the full stash: it contains obsolete teammate working copies.

## Exact file disposition relative to current main

Restored tracked C modifications: `README.md`, `app/main.py`, `github.txt`.
These three paths were staged by the three-way patch operation. The later README
housekeeping changes remain unstaged, so README has both staged and unstaged edits.

Restored C additions: `.env.example`, `pytest.ini`, `requirements-dev.txt`,
`scripts/verify_student_c_live.py`, `students/student_c.py`,
`tests/test_student_c.py`, `reports/STAGE4.md`, and the eight original JSON/XML
evidence files in `reports/`. Generated evidence is retained locally but ignored.

Housekeeping changes: `.gitignore`, `pyproject.toml`, `app/requirements.txt`,
and the additional README deployment explanation. New files:
`tests/test_deployment.py` and this report.

The root `requirements.txt` and `streamlit_app.py` are unchanged from main.
Student A/B/D modules, Student D tests and CONTRIBUTIONS also match main exactly.
Only shared application changes are C's homepage helper import/chart replacement
and selected-token provenance for historical C context. All 331 sibling repository
files in the existing preservation manifest retain their recorded SHA256 hashes.

## Validation

Command from the Streamlit repository root:

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --junitxml=reports/reconciliation-tests.xml
```

Final result: **54 passed, 0 failed, 0 skipped, 4 warnings in 14.02 seconds**.
This includes all previous 50 tests and four new deployment checks. The initial
run had 52 passes and two failures in new tests due to Windows newline translation
in Git stdin. Null-delimited binary input corrected those test helpers; no
application behavior changed to resolve these failures.

Warnings are existing NumPy generic-timedelta deprecations in Student B line 128
and Student D line 53. AppTest verifies four homepage plots, all four student
views, healthy/degraded/outage responses, HTTP-only C predictions, actual metadata
importance rendering, freshness, caching and no local model inference. External
APIs are mocked in this suite; no new live availability or browser visual review
is claimed. Earlier real-service evidence remains in the local Stage 4 report.

`pip check`: no broken requirements. Local interpreter: Python 3.12.14.
All nine installed versions match root pins. Git staged and unstaged whitespace
checks pass. A heuristic scan of 22 then-visible nonignored files found no private
key headers, GitHub token patterns or AWS access-key patterns; this is not proof
against every possible credential format.

## Deployment and review gates

Community Cloud entrypoint: root `streamlit_app.py`. Root requirements remain the
deployment source, and legacy `app/requirements.txt` now includes them. Pyproject
matches the same nine pins, removing unused training dependencies and retaining
existing teammate runtime dependencies. Packaging as an installable Python
distribution was not tested and is not needed for requirements-based deployment.

Student C target: `https://group06-studentc-api-test.onrender.com`.
Optional environment overrides: `STUDENT_C_API_URL` and
`STUDENT_C_REQUEST_TIMEOUT_SECONDS` (default 150, valid 5–180 seconds).
Secrets are not required for Student C. Do not assume `.env.example` is loaded.

No local test blocker remains. Exact Python 3.12.13 / Linux / Community Cloud
installation is not validated by the Windows 3.12.14 test run. Upstream free-tier
cold starts and outages remain operational risks, explicitly exposed in the UI.
Review the unchanged B/D deprecations separately rather than altering teammate
code during reconciliation. Docker's existing `python:3.12-slim` is not an exact
patch-version guarantee.

No commit, push, PR, merge into main or deployment was performed. The feature
branch is eight commits ahead of its remote because it now contains main's
existing history; it has no new Student C implementation commit yet. Keep recovery
materials until the reviewed feature changes are safely committed and backed up.

## Proposed staging after review (not executed)

```powershell
git add -- .gitignore README.md app/main.py app/requirements.txt github.txt pyproject.toml .env.example pytest.ini requirements-dev.txt students/student_c.py scripts/verify_student_c_live.py tests/test_student_c.py tests/test_deployment.py reports/STAGE4.md reports/STAGE4_RECONCILIATION.md
git diff --cached --check
git diff --cached --stat
git diff --cached
git status --short
git commit -m "feat(student-c): integrate API trend dashboard and align deployment dependencies"
```

Review the entire staged diff before the final command. Do not stage generated
JSON/XML evidence, local environment files or the external recovery directory.
Pushing and opening a PR require a later instruction; do not force-push.
