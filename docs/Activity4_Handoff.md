# Activity 4 handoff (JC's features)

Goal: three backlog features on the Address Card app, so Eman can write one pass test and one fail test per feature, and Luis can point the pipeline at one branch.

## For Luis

- Branch: `john/activity4-features` (base: `main`)
- Commits, oldest first:
  1. `deef3d1` ipinfo: carry the raw provider payload on LookupResult
  2. `287eafc` templates/static: add a raw-JSON toggle to the card
  3. `cbeccf7` app: accept a typed address override for the lookup
  4. `13681eb` templates/static: add the address-lookup input box
  5. `7834ea1` csvlog: add an append-only CSV logger for lookups
  6. `a68d5b2` app: log each typed-address lookup to CSV
- Point the workflow trigger and the branch protection rule at the branch head. The last feature commit is `a68d5b2`. This doc is a docs-only commit on top of it.
- No new dependencies. `requirements.txt` is unchanged.

## Feature 1: look up a typed address (issue #1)

- Objective: a technician types an IP or address and sees the card for that address instead of the visitor's own.
- Why: it is the one typed-address flow the README says is missing.
- Changed: `app.py` (`_card_and_quiz(address)`, `_render(..., address)`, `index()`, `quiz_post()`), `templates/index.html` (the `#address-lookup` form and a hidden `address` field in the quiz form), `static/style.css`.
- Success: `GET /?address=8.8.8.8` calls `lookup("8.8.8.8")`. The page shows that card, the input keeps the typed value, and `POST /quiz` with `address=8.8.8.8` grades against the same card.
- Failure and edge: an address no provider resolves returns the typed value as `query_ip` with `PARTIAL_NOTICE` and no location. A blank or missing `address` falls back to the visitor lookup, the same as before. Nothing raises.

## Feature 2: show the raw JSON (issue #2)

- Objective: a toggle reveals the raw provider JSON behind the card.
- Why: it has a clean success case (data shown) and a clean failure case (fallback message).
- Changed: `ipinfo.py` (`LookupResult.raw`, `_result(..., raw=None)`, `_from_ipwho`, `_from_ipapi`), `templates/index.html` (a `<details class="raw">` block on the card back), `static/card.js` (the flip ignores clicks on `summary` and `pre`), `static/style.css`.
- Success: a lookup that ipwho.is or ipapi.co answers has `card.raw` set to that provider dict. The page shows it as indented JSON inside the Raw JSON toggle.
- Failure: when every provider fails, `card.raw is None`. The toggle shows the card's notice text, or "No provider data for this lookup." Nothing else shows.

## Feature 3: save a lookup to CSV (issue #4)

- Objective: each typed-address lookup appends one row to a CSV file.
- Why: it is a simple side effect with a clear good case and a clear bad case.
- Changed: new `csvlog.py` (`log_lookup(card, path=None)`), `app.py` (`index()` calls it only when `address` is non-empty), `.gitignore` (`data/`).
- File: `data/lookups.csv`, or the path in the `LOOKUP_LOG_PATH` env var, or the `path` argument. The header row is `timestamp,query_ip,ipv4,isp,country,city,latitude,longitude,source`.
- Success: a valid typed lookup creates the file with a header and appends one row. `log_lookup` returns `True`.
- Failure: a card with a `notice` (failed or partial lookup) writes nothing and `log_lookup` returns `False`. A visit with no `address` never logs. A disk error (`OSError`) is swallowed in `index()` so the page still renders.

## Awkward for testing or CI

- Live provider calls: `lookup(ip, timeout=4, get=None)` hits ipwho.is, ipapi.co, then api.ipify.org. Inject `get`, or monkeypatch `app.lookup`. Never let CI reach the real network.
- Worst case latency is about 12 seconds (three calls, 4 second timeout each). A typed address that fails every provider takes the full chain. Tests should mock the failure.
- `places.py` calls Nominatim live. Pass `fetch=` in tests.
- The IPv6 badge fetch (`api6.ipify.org`) runs in the browser, so pytest never sees it.
- CSV tests must set `LOOKUP_LOG_PATH` or pass `path=` to a temp dir. Otherwise they write into the repo's `data/` folder.
- `app.py` imports `lookup` by name. Patch `app.lookup`, not `ipinfo.lookup`.
- `map_embed` in `fun.py` is computed but the template never uses it. It is dead weight, not a bug.
