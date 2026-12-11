import unittest

from helpdesk import database


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.conn = database.connect(":memory:")

    def tearDown(self):
        self.conn.close()

    def test_add_and_get_ticket(self):
        ticket_id = database.add_ticket(
            self.conn, "Printer offline", "Anna", "high", "Office printer"
        )
        ticket = database.get_ticket(self.conn, ticket_id)
        self.assertEqual(ticket["title"], "Printer offline")
        self.assertEqual(ticket["status"], "open")
        self.assertEqual(ticket["priority"], "high")

    def test_empty_title_is_rejected(self):
        with self.assertRaises(ValueError):
            database.add_ticket(self.conn, "   ", "Anna")

    def test_invalid_priority_is_rejected(self):
        with self.assertRaises(ValueError):
            database.add_ticket(self.conn, "No Wi-Fi", "Anna", "urgent")

    def test_close_sets_closed_at(self):
        ticket_id = database.add_ticket(self.conn, "No Wi-Fi", "Piotr")
        self.assertTrue(database.set_status(self.conn, ticket_id, "closed"))
        ticket = database.get_ticket(self.conn, ticket_id)
        self.assertEqual(ticket["status"], "closed")
        self.assertIsNotNone(ticket["closed_at"])

    def test_reopen_clears_closed_at(self):
        ticket_id = database.add_ticket(self.conn, "No Wi-Fi", "Piotr")
        database.set_status(self.conn, ticket_id, "closed")
        database.set_status(self.conn, ticket_id, "open")
        ticket = database.get_ticket(self.conn, ticket_id)
        self.assertIsNone(ticket["closed_at"])

    def test_set_status_for_missing_ticket(self):
        self.assertFalse(database.set_status(self.conn, 999, "closed"))

    def test_list_puts_high_priority_first(self):
        database.add_ticket(self.conn, "Low one", "A", "low")
        database.add_ticket(self.conn, "High one", "B", "high")
        tickets = database.list_tickets(self.conn)
        self.assertEqual(tickets[0]["title"], "High one")

    def test_list_filters_by_status(self):
        first = database.add_ticket(self.conn, "One", "A")
        database.add_ticket(self.conn, "Two", "B")
        database.set_status(self.conn, first, "closed")
        open_tickets = database.list_tickets(self.conn, status="open")
        self.assertEqual([t["title"] for t in open_tickets], ["Two"])

    def test_search_finds_text_in_description(self):
        database.add_ticket(self.conn, "Slow laptop", "A", description="Needs more RAM")
        database.add_ticket(self.conn, "Printer", "B")
        found = database.search_tickets(self.conn, "ram")
        self.assertEqual(len(found), 1)

    def test_stats(self):
        database.add_ticket(self.conn, "One", "A", "high")
        closed = database.add_ticket(self.conn, "Two", "B", "low")
        database.set_status(self.conn, closed, "closed")
        stats = database.get_stats(self.conn)
        self.assertEqual(stats["by_status"], {"open": 1, "closed": 1})
        self.assertEqual(stats["open_by_priority"], {"high": 1})


if __name__ == "__main__":
    unittest.main()
