import unittest
from app import health


class TestHealth(unittest.TestCase):

    def test_status(self):
        self.assertEqual(health()["status"], "ok")

    def test_service_name(self):
        self.assertEqual(health()["service"], "cdr-api")


if __name__ == "__main__":
    unittest.main()
