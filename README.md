# Helpdesk Tickets

A command-line helpdesk ticket tracker written in Python with an SQLite database. Create tickets, change their status, search and see statistics, all from the terminal. It uses only the Python standard library, so there is nothing to install.

## Features

- Create tickets with a title, requester, priority and description
- Statuses: open, in_progress, closed
- List tickets, filtered by status or priority (high priority first)
- Search by text in the title, description or requester
- Statistics: tickets by status and unresolved tickets by priority
- Input validation and clear error messages
- Unit tests for the database layer

## Requirements

Python 3.9 or newer.

## Usage

Run the commands from the project folder:

```bash
python -m helpdesk add "Printer offline" --requester Anna --priority high --description "Office printer shows an error"
python -m helpdesk add "Reset password" --requester Piotr
python -m helpdesk list
python -m helpdesk list --status open
python -m helpdesk show 1
python -m helpdesk status 2 in_progress
python -m helpdesk close 1
python -m helpdesk search printer
python -m helpdesk stats
```

By default the data is stored in `tickets.db` in the current folder. Use `--db other.db` before the command to choose another file.

## Run the tests

```bash
python -m unittest -v
```

## Project structure

```
helpdesk/
  database.py   SQL queries and validation
  cli.py        command-line interface (argparse)
  __main__.py   entry point for python -m helpdesk
tests/
  test_database.py
```

## What I learned

- **Working with SQL in Python:** I used the built-in `sqlite3` module to create a table, insert, update and select data, and I always passed values as `?` parameters instead of building queries from strings, which protects against SQL injection.
- **Designing a table:** I added `CHECK` constraints for priority and status, so the database itself rejects invalid values, not only my Python code.
- **SQL queries:** I used `WHERE` with optional filters, `ORDER BY CASE` to show high-priority tickets first, `LIKE` for search and `GROUP BY` with `COUNT` for statistics.
- **Building a command-line tool:** I used `argparse` with subcommands (`add`, `list`, `show`, `status`, `close`, `search`, `stats`) and a `--db` option to choose the database file.
- **Separating responsibilities:** SQL and validation live in `database.py`, and the user interface lives in `cli.py`, so I can test the logic without the terminal.
- **Error handling:** The code raises `ValueError` with clear messages, and the CLI prints them and exits with a non-zero code.
- **Unit testing:** I wrote 10 tests with `unittest` and an in-memory SQLite database (`:memory:`), so tests run fast and never touch real data.
- **IT support context:** I based the tool on my experience as an ICT system administrator, where I handled user requests and needed a way to prioritize and track them.

## Ideas for the next version

- Assign tickets to a technician
- Add comments to a ticket
- Export tickets to CSV
- A web interface with Flask
