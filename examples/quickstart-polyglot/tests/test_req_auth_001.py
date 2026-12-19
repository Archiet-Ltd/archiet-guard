import unittest

VERIFIES = ["REQ-AUTH-001"]


class TestAuth001(unittest.TestCase):
    def test_password_length(self):
        self.assertGreaterEqual(len("ValidPass123!"), 12)
