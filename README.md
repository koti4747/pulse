# Pulse — self-updating uptime monitor

A small Python tool that checks a list of websites and publishes a **live status
page**. A scheduled GitHub Actions pipeline re-runs the checks and redeploys the
page automatically — no server to run, no manual steps.

[![CI](https://github.com/koti4747/pulse/actions/workflows/ci.yml/badge.svg)](https://github.com/koti4747/pulse/actions/workflows/ci.yml)
[![Monitor](https://github.com/koti4747/pulse/actions/workflows/monitor.yml/badge.svg)](https://github.com/koti4747/pulse/actions/workflows/monitor.yml)

**Live status page:** https://koti4747.github.io/pulse/

---

## What it does

- Reads a list of URLs from `sites.txt`.
- Requests each one and records **up/down**, the **HTTP status code**, and the
  **response time** in milliseconds.
- Writes a clean `index.html` status page and a machine-readable `status.json`.
- GitHub Actions runs this every 6 hours and publishes the result to GitHub Pages.

## How it works

```
 sites.txt ──▶ generate_page.py ──▶ public/index.html + status.json
                     │                         │
              pulse/checker.py          GitHub Pages (live URL)
                                               ▲
   GitHub Actions ─ CI (lint + test + docker) ─┘
                  └ Monitor (cron: re-check & redeploy every 6h)
```

## DevOps highlights

- **CI** (`.github/workflows/ci.yml`): on every push and pull request — lint with
  `ruff`, run the `pytest` suite, then build the Docker image. The image only
  builds if the tests pass.
- **CD** (`.github/workflows/monitor.yml`): scheduled (cron) and manual runs that
  regenerate the page and deploy it to GitHub Pages.
- **Docker**: the app runs in a small `python:3.12-slim` container.
- **Tests**: `pytest`, written to run fully offline (the network call is mocked).
- **Config as code**: pinned dependencies, `ruff` config, and a `Makefile` for
  common tasks.

## Run it locally

```bash
python -m venv .venv
source .venv/bin/activate         # on Windows: .venv\Scripts\activate
make install                      # install dev dependencies
make test                         # run the tests
make lint                         # check code style
make run                          # generate public/index.html
```

Then open `public/index.html` in a browser.

### With Docker

```bash
make docker-build
docker run --rm -v "$PWD/public:/app/public" pulse
```

## Project layout

```
pulse/
├── pulse/checker.py          core up/down logic
├── scripts/generate_page.py  builds the HTML + JSON status page
├── tests/test_checker.py     pytest suite
├── sites.txt                 the sites to monitor
├── Dockerfile                container build
├── Makefile                  install / test / lint / run / docker-build
└── .github/workflows/        ci.yml (test) + monitor.yml (deploy)
```
