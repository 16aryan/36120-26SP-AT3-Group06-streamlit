# Student C Stage 4 implementation — 25 October 2026, Australia/Sydney

Implemented and tested Student C's separate Streamlit page and homepage
visualisation on `feature/student-c-streamlit`. **Ready for review; not deployed.**
No XGBoost inference/model loading exists in the frontend. The frozen model,
experimentation repository and individual API repository were not modified.

## Current shared frontend, not the archived interface

Initial checkout was clean at `a7f5477` and eight commits behind the fetched
`origin/main`. Latest shared implementation inspected:
`52ba75bbe09ee9dafe4ebf6cbcc8f5f3fd3c9306`. It includes the completed A/B/D pages,
root entrypoint, radio navigation, named view dispatch and pinned requirements.

To honour the prohibition on commits/merges while using that implementation,
`git restore --source=origin/main --worktree -- .` imported its files into the
working tree. Branch name/history were not reset or merged. Consequently Git
shows upstream A/D/documentation/dependency updates as pending relative to the
older branch HEAD. They are not Student C rewrites. Later authorised Git
preparation must reconcile the branch history with main before publishing the C
change. No commit, push, merge, PR or deployment was performed.

All four teammate source/test files recorded after the shared update remain
byte-identical: A, B, D pages and D's existing tests. Together with the protected
experimentation/API files, **335 file hashes were checked; zero changed**.
Evidence: `stage4-preservation-before.json`, `stage4-preservation-after.json`.

## Student C files created or modified

| File | Student C change |
|---|---|
| `students/student_c.py` | New separate HTTP-only page, response validation, cache/freshness logic, reliability UI, metadata importance and descriptive history |
| `app/main.py` | Import C page/home chart, replace old C chart, tag shared market frame with selected token; current upstream navigation preserved |
| `github.txt` | Correct C identity, Malhar-B repository and verified live service URL |
| `.env.example` | Configurable C URL and frontend request timeout |
| `requirements-dev.txt` | Existing pinned root requirements plus pytest 8.3.5 |
| `pytest.ini` | Local import path and tests directory |
| `tests/test_student_c.py` | 46 parametrized C acceptance/regression cases |
| `scripts/verify_student_c_live.py` | Read-only real API client verification and rendering of the actual response |
| `README.md` | Student C setup, behaviour, configuration, reproduction and limitations |
| `reports/` | This report, before/after hashes, test XML, actual live response/metadata/rendering, runtime and local-server evidence |

Latest-main files carried into the working tree before the C edits:
`.gitignore`, `CONTRIBUTIONS.md`, `README.md`, `app/main.py`, `github.txt`,
`requirements.txt`, `students/student_a.py`, `students/student_d.py`,
`tests/test_student_d.py`. Student B's existing page was already identical.
For these imported files, C-specific edits are confined to README, app/main.py
and the C registry entry. A/B/D page implementations and tests were not edited.
The file manifest lists current deliverables with byte sizes and hashes.
Ignored `.venv`, Python/pytest caches are local execution products.

## Behaviour and safeguards

- Current shared navigation now exposes **Market Overview plus all four student
  views**. Student C has the matching `render_student_c_page(token)` interface.
  Lazy named dispatch remains; the homepage makes no C API calls.
- Predictions use `POST /predict` with token and `forecast_horizon=7`. Global
  importance uses real `GET /model-metadata`; no model artefact, estimator,
  training package import or inference call is added.
- The page separates **Observed trend at t** from **Predicted trend at t+7**,
  with their UTC dates, uncalibrated confidence, feature coverage and actual
  input values, units, owners, dates and peer status.
- Persistence outperformed the selected XGBoost on held-out macro F1; this is
  explicitly disclosed without inventing new baseline/evaluation numbers.
- Confidence is identified as uncalibrated model probability, not accuracy or a
  guarantee. Both degraded and original API warnings remain visible. Missing
  Return20 triggers a severe warning; all three missing triggers a featureless
  response warning. Even an inconsistent API healthy flag cannot override null
  input evidence. Missing inputs are displayed as missing, never zero-filled.
- Errors, timeouts, invalid JSON, unsupported tokens, wrong dates/classes,
  malformed provenance or invalid probabilities do not crash other views.
  No local prediction or formula replaces missing model inputs.
- Cached healthy responses last 60 seconds and are keyed by URL, token, UTC day
  and refresh counter. Degraded/stale responses and failures are not cached.
  Every render rechecks observation date, generation age and exact seven-day
  alignment. Stale forecasts are hidden rather than shown as current.
- Metadata cache is one hour by URL; Refresh bypasses prediction cache and clears
  C metadata. No A/B/D cache is cleared.
- Connect timeout is 5 seconds. C prediction read timeout defaults to 150 seconds
  (configurable 5–180); metadata read timeout is capped at 20 seconds. This
  accommodates C and peer cold starts, but is a network-phase timeout rather
  than an end-to-end SLA. It does not change the API's own peer timeout.
- History is descriptive only, from the shared real Kraken frame. C excludes
  unclosed UTC candles, reindexes missing calendar days without filling, uses
  sample (`ddof=1`) Volatility20, labels the history date, and refuses the legacy
  simulated buffer identified by missing Kraken `vwap`. A/B/D market fallback
  behaviour is preserved rather than silently rewritten.
- The homepage C chart replaces the former volatility placeholder and arbitrary
  five-percent threshold. With valid market data, the homepage still has four
  visualisations. On missing real data C shows an honest unavailable message.

## Actual tests executed

Final command:

```powershell
.\.venv\Scripts\python.exe -m pytest -q --junitxml=reports/stage4-tests.xml
```

**50 passed, 0 failed, 0 errors, 0 skipped**, in 5.60 seconds:
46 Student C cases plus all four existing Student D tests. Four warnings remain
in unchanged B/D code: pandas 2.2.2/NumPy 2.5.4 generic-timedelta deprecations.
No Student C warnings remain in the final suite. Tests cover imports, actual
Streamlit AppTest rendering, healthy/degraded/featureless output, HTTP contract,
actual-metadata chart values, stale/future/wrong dates, missing/bad input fields,
timeouts/errors, metadata failure, refresh/caching/day rollover, history/no future
data, simulated-buffer rejection, four homepage charts, all four views under C
outage and AST/import checks proving no frontend model inference.

An initial test attempt stopped at collection with two errors because the newly
created environment was still installing Streamlit. After installation completed,
the first full run passed 47 cases; C date warnings were corrected and three cache/
schema cases added. The final 50-case result above supersedes those earlier runs.
`pip check` reported **No broken requirements found**. Runtime/package versions
are recorded in `stage4-runtime.json` (Windows, Python 3.12.14, Streamlit 1.59.0).
No Linux/Cloud execution or exact Python 3.12.13 frontend run is claimed.

## Real live API verification

The actual deployed C service was called using the new client (no mocked network
or local model). Its response and metadata were then rendered through AppTest
without another network call, using the same returned bodies. Evidence:
`stage4-live.json`.

Actual BTC response generated `2026-10-25T05:05:44.200259+00:00`:

| Field | Value |
|---|---|
| Observed closed candle | 2026-10-24 UTC |
| Observed trend | Downtrend |
| Forecast date | 2026-10-31 UTC |
| Predicted category | Downtrend |
| Uncalibrated probability | 0.4449476285431895 (displayed 44.5%) |
| MA5 / MA20 | 82026.52 / 82540.52 USD |
| Return20 | -0.066333 |
| Feature coverage | 100% |
| Degraded / missing / stale | false / [] / false |
| Rendering exceptions | None |

Actual gain importance was supplied by the live metadata, with all five labels.
Observed/predicted labels happen to match in this sample but are distinct UI
elements; a mocked acceptance case also verifies different observed/predicted
labels. This is not an accuracy measurement or a guarantee of future service
availability.

The temporary real local Streamlit server started successfully, served root HTML
with HTTP 200, and `/_stcore/health` returned HTTP 200 `ok`.
Evidence: `stage4-local-server.json`. It was stopped after checking.
Browser preview could not initialize because the computer-use runtime reported
`failed to write kernel assets: The system cannot find the path specified`.
Therefore browser screenshot/responsive/keyboard verification is **not claimed**;
the UI was rendered and inspected with Streamlit AppTest instead.

## Configuration and reproduction

```dotenv
STUDENT_C_API_URL=https://group06-studentc-api-test.onrender.com
STUDENT_C_REQUEST_TIMEOUT_SECONDS=150
```

No model or API credentials are needed. Export variables in the frontend runtime;
the example file is not automatically loaded. Keep the root `streamlit_app.py`
entrypoint and pinned root `requirements.txt` for the existing shared deployment.

```powershell
Set-Location -LiteralPath 'D:\uni - advml\advml at3\streamlit'
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q --junitxml=reports/stage4-tests.xml
.\.venv\Scripts\python.exe scripts/verify_student_c_live.py
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

The live check can take over a minute for sleeping services. A/B/D were exercised
with existing regression/mocked AppTest flows, not claimed newly live-validated
end to end. Tests do not require the experimentation or API repositories.

## Remaining issues and deployment readiness

1. Manual browser/responsive/keyboard checks remain because preview tooling
   failed to initialise. Native Streamlit controls/text labels avoid reliance on
   colour alone; this is not a formal accessibility audit.
2. Long cold-start requests may still take significant time; users can refresh,
   and missing inputs/errors remain visible. No uptime or latency guarantee.
3. The shared homepage's old simulated fallback and A's client formula fallback
   still exist. C does not use them for forecasts or present their buffer as
   genuine history. Those teammate behaviours were deliberately left unchanged.
4. Existing `pyproject.toml` lists unused training/model packages while root
   requirements are frontend-only; `app/requirements.txt` is an older unpinned
   list. Use the tested root requirements. These shared packaging discrepancies
   were not changed as part of C's implementation.
5. Four inherited B/D datetime deprecation warnings remain; their source hashes
   were preserved. Exact Cloud/Linux environment validation is pending.
6. Reconcile the feature branch with the recorded latest shared main during the
   later authorised Git-preparation step. This implementation did not merge,
   commit, push, open a PR or deploy anything.

**Assessment:** implementation and automated acceptance tests pass; ready for
Stage 4 review, followed by manual visual validation and the separately approved
Git/deployment workflow. Stop here for review.
