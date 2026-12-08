# Courier Client — Mihir

BridgeLabz Project 1: a Python client library and command-line tool for the
FastShip courier API.

The project will support shipment booking, tracking, address updates,
cancellation and listing, with authentication, timeouts, safe retries and tests.

## Current stage

Base project setup on `develop`. Courier methods and the CLI will be implemented
one milestone at a time.

## Base structure

```text
courier-client-mihir/
├── README.md
├── pyproject.toml
├── requirements-dev.txt
├── .env.example
├── .gitignore
├── src/
│   └── requests_with_httpbin/
│       └── __init__.py
└── tests/
```

The local `.venv/` folder contains the Python environment and is ignored by Git.
`tests/.gitkeep` keeps the empty test folder in Git until tests are added.

## Setup

Use Python 3.11 or newer.

From the project root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

`requirements-dev.txt` installs the package in editable mode with pinned
dependencies and development tools. Editable mode lets Python use code directly
from `src/` as it is changed.

The workbook's editable-install command is also supported:

```powershell
python -m pip install -e ".[dev]"
```

## Configuration

`.env.example` documents the configuration planned for the authenticated client.
It contains example values only. Real tokens belong in environment variables.

```powershell
$env:FASTSHIP_BASE_URL = "https://api.fastship.example/v1"
$env:FASTSHIP_TOKEN = "replace-with-your-token"
```

The FastShip URL is the workbook's example API contract. Automated tests will
simulate its responses. Creating an `.env` file alone does not load its values
into Python; no automatic `.env` loader is configured in this base setup.

## Development checks

```powershell
python -m ruff check .
python -m black --check .
python -m mypy src
```

Tests will be added alongside each milestone. Once tests exist, run:

```powershell
python -m pytest
```

The final workbook target is at least 25 tests, at least 90% coverage and no real
third-party HTTP requests from automated tests.

## Milestones

1. Explore HTTP using `requests`.
2. Create an authenticated session client.
3. Book a shipment using JSON and an idempotency key.
4. Track a shipment and parse its events.
5. Update an address and cancel shipments.
6. Map HTTP and network failures to custom exceptions.
7. Implement timeouts and safe retries with backoff.
8. Iterate through paginated shipment results.
9. Add CLI commands and safe logging.
10. Complete offline tests and release checks.

Each milestone uses a branch such as `feature/m01-explore-http` and a pull
request into `develop`. Commit messages follow the workbook's format, for
example `feat(m02): add authenticated courier client`.
