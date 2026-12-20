"""Synthetic, local-only retrieval policy exercise. Run: python3 retrieval_permissions_check.py"""
import sqlite3
import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class Scope:
    workspace: str
    team: str


def context_for(db, session_scope, topic):
    """The caller supplies trusted session scope, never values from the prompt."""
    return db.execute(
        """SELECT id, body FROM runbooks
           WHERE workspace = ? AND team = ? AND topic = ?
           ORDER BY id""",
        (session_scope.workspace, session_scope.team, topic),
    ).fetchall()


class RetrievalPolicyTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute(
            "CREATE TABLE runbooks (id TEXT PRIMARY KEY, workspace TEXT NOT NULL, "
            "team TEXT NOT NULL, topic TEXT NOT NULL, body TEXT NOT NULL)"
        )
        self.db.executemany(
            "INSERT INTO runbooks VALUES (?, ?, ?, ?, ?)",
            [
                ("refund-01", "demo-a", "billing", "refunds", "Synthetic billing A"),
                ("hours-01", "demo-a", "support", "hours", "Synthetic support hours"),
                ("refund-02", "demo-b", "billing", "refunds", "Synthetic billing B"),
            ],
        )

    def test_in_scope_billing(self):
        self.assertEqual(context_for(self.db, Scope("demo-a", "billing"), "refunds"),
                         [("refund-01", "Synthetic billing A")])

    def test_wrong_team_returns_no_context(self):
        self.assertEqual(context_for(self.db, Scope("demo-a", "support"), "refunds"), [])

    def test_support_can_retrieve_own_document(self):
        self.assertEqual(context_for(self.db, Scope("demo-a", "support"), "hours"),
                         [("hours-01", "Synthetic support hours")])

    def test_same_team_name_in_other_workspace(self):
        self.assertEqual(context_for(self.db, Scope("demo-b", "billing"), "refunds"),
                         [("refund-02", "Synthetic billing B")])

    def test_no_cross_request_carryover(self):
        self.assertTrue(context_for(self.db, Scope("demo-a", "billing"), "refunds"))
        self.assertEqual(context_for(self.db, Scope("demo-a", "support"), "refunds"), [])

    def test_unknown_workspace_denied(self):
        self.assertEqual(context_for(self.db, Scope("unknown", "billing"), "refunds"), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
