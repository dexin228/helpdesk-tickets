import argparse
import sys

from . import database


def print_table(tickets):
    if not tickets:
        print("No tickets found.")
        return
    print(f"{'ID':<4} {'Priority':<9} {'Status':<12} {'Requester':<14} Title")
    print("-" * 70)
    for t in tickets:
        print(
            f"{t['id']:<4} {t['priority']:<9} {t['status']:<12} "
            f"{t['requester']:<14} {t['title']}"
        )


def print_ticket(ticket):
    print(f"Ticket #{ticket['id']}: {ticket['title']}")
    print(f"  Requester:   {ticket['requester']}")
    print(f"  Priority:    {ticket['priority']}")
    print(f"  Status:      {ticket['status']}")
    print(f"  Created:     {ticket['created_at']}")
    if ticket["closed_at"]:
        print(f"  Closed:      {ticket['closed_at']}")
    if ticket["description"]:
        print(f"  Description: {ticket['description']}")


def build_parser():
    parser = argparse.ArgumentParser(
        prog="helpdesk", description="Simple helpdesk ticket tracker."
    )
    parser.add_argument(
        "--db", default=database.DEFAULT_DB, help="path to the database file"
    )
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="create a ticket")
    add.add_argument("title")
    add.add_argument("--requester", required=True, help="who reported the problem")
    add.add_argument("--priority", choices=database.PRIORITIES, default="medium")
    add.add_argument("--description", default="")

    list_cmd = commands.add_parser("list", help="list tickets")
    list_cmd.add_argument("--status", choices=database.STATUSES)
    list_cmd.add_argument("--priority", choices=database.PRIORITIES)

    show = commands.add_parser("show", help="show one ticket")
    show.add_argument("id", type=int)

    status = commands.add_parser("status", help="change the status of a ticket")
    status.add_argument("id", type=int)
    status.add_argument("status", choices=database.STATUSES)

    close = commands.add_parser("close", help="close a ticket")
    close.add_argument("id", type=int)

    search = commands.add_parser("search", help="search tickets by text")
    search.add_argument("text")

    commands.add_parser("stats", help="show ticket statistics")
    return parser


def run(args, conn):
    if args.command == "add":
        ticket_id = database.add_ticket(
            conn, args.title, args.requester, args.priority, args.description
        )
        print(f"Created ticket #{ticket_id}.")
    elif args.command == "list":
        print_table(database.list_tickets(conn, args.status, args.priority))
    elif args.command == "show":
        ticket = database.get_ticket(conn, args.id)
        if ticket is None:
            raise ValueError(f"Ticket #{args.id} does not exist.")
        print_ticket(ticket)
    elif args.command in ("status", "close"):
        new_status = "closed" if args.command == "close" else args.status
        if not database.set_status(conn, args.id, new_status):
            raise ValueError(f"Ticket #{args.id} does not exist.")
        print(f"Ticket #{args.id} is now {new_status}.")
    elif args.command == "search":
        print_table(database.search_tickets(conn, args.text))
    elif args.command == "stats":
        stats = database.get_stats(conn)
        print("Tickets by status:")
        for status in database.STATUSES:
            print(f"  {status:<12} {stats['by_status'].get(status, 0)}")
        print("Unresolved tickets by priority:")
        for priority in database.PRIORITIES:
            print(f"  {priority:<12} {stats['open_by_priority'].get(priority, 0)}")


def main(argv=None):
    args = build_parser().parse_args(argv)
    conn = database.connect(args.db)
    try:
        run(args, conn)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
    finally:
        conn.close()
