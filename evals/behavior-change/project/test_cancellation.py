import unittest

from cancellation import Decision, cancel

class Cancellation(unittest.TestCase):
    def test_duplicate(self) -> None:
        self.assertEqual(cancel(1440, duplicate=True), Decision("duplicate", 0, False, False))

    def test_start(self) -> None:
        self.assertEqual(cancel(0), Decision("closed", 0, False, False))

    def test_day(self) -> None:
        self.assertEqual(cancel(1440), Decision("cancelled", 10, True, True))
