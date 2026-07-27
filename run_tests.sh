#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
source wilp-bits-api2/bin/activate
pytest -v
ruff check app tests
