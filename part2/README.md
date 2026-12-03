# Part 2 – Queue Service

## Requirements

- Python 3.12
- Development dependencies listed in `requirements-dev.txt`

## Setup

Run the following commands from the `part2` directory:

```bash
python -m pip install -r requirements-dev.txt
```

## Running Tests

From the `part2` directory, run:

```bash
python -m pytest
```

Pytest uses `pytest.ini` to locate the tests in the `tests/` directory.

## Application

The queue service is implemented in `app/` and can be run with Docker Compose.

```bash
docker compose up --build
```