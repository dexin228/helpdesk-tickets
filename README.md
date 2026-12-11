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

(Write this section in your own words.)

## Ideas for the next version

- Assign tickets to a technician
- Add comments to a ticket
- Export tickets to CSV
- A web interface with Flask
