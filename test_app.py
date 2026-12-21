import os
import tempfile
import unittest

from app import create


class AppCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create(os.path.join(self.tmp, "test.db"))
        self.app.config.update(TESTING=True)
        self.c = self.app.test_client()


class LibraryTests(AppCase):
    def test_catalog_availability(self):
        html = self.c.get("/catalog").data
        self.assertIn(b"0 of 1 available", html)
        self.assertIn(b"3 of 3 available", html)

    def test_borrow_and_return(self):
        self.c.post("/borrow", data={"book_id": "1", "member_id": "1"})
        self.assertIn(b"2 of 3 available", self.c.get("/catalog").data)
        self.c.post("/loans/2/return")
        self.assertIn(b"3 of 3 available", self.c.get("/catalog").data)

    def test_cannot_borrow_unavailable(self):
        self.c.post("/borrow", data={"book_id": "3", "member_id": "1"})
        self.assertIn(b"No copies available", self.c.get("/catalog").data)

    def test_overdue_list(self):
        self.assertIn(b"Weep Not, Child", self.c.get("/overdue").data)

    def test_borrow_rejects_unknown_book_or_member(self):
        self.c.post("/borrow", data={"book_id": "999", "member_id": "1"})
        self.assertIn(b"Choose a book and a member", self.c.get("/catalog").data)
        self.c.post("/borrow", data={"book_id": "1", "member_id": "999"})
        self.assertIn(b"Choose a book and a member", self.c.get("/catalog").data)

    def test_return_missing_loan_returns_404(self):
        response = self.c.post("/loans/999/return")
        self.assertEqual(response.status_code, 404)
        self.assertIn(b"Loan not found", response.data)

    def test_returning_same_loan_twice_is_rejected(self):
        self.c.post("/borrow", data={"book_id": "1", "member_id": "1"})
        first = self.c.post("/loans/2/return")
        self.assertEqual(first.status_code, 302)
        second = self.c.post("/loans/2/return", follow_redirects=True)
        self.assertIn(b"Already returned", second.data)

    def test_overdue_clears_after_return(self):
        before = self.c.get("/overdue").data
        self.assertIn(b"Weep Not, Child", before)
        self.c.post("/loans/1/return")
        after = self.c.get("/overdue").data
        self.assertNotIn(b"Weep Not, Child", after)
        self.assertIn(b"0 overdue loan(s)", after)
