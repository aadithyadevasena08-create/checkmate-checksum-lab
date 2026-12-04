import unittest

from algorithms import ean13, isbn10, luhn
from simulator.error_simulator import simulate


class LuhnTests(unittest.TestCase):
    def test_valid_and_invalid_values(self):
        self.assertTrue(luhn.is_valid("4242 4242 4242 4242"))
        self.assertFalse(luhn.is_valid("4242 4242 4242 4243"))

    def test_check_digit(self):
        self.assertEqual(luhn.calculate_check_digit("7992739871"), "3")

    def test_invalid_input_raises_value_error(self):
        with self.assertRaises(ValueError):
            luhn.normalize("not-a-number")


class Ean13Tests(unittest.TestCase):
    def test_valid_and_invalid_values(self):
        self.assertTrue(ean13.is_valid("4006381333931"))
        self.assertFalse(ean13.is_valid("4006381333932"))

    def test_check_digit(self):
        self.assertEqual(ean13.calculate_check_digit("400638133393"), "1")


class Isbn10Tests(unittest.TestCase):
    def test_valid_values_with_hyphens_and_x(self):
        self.assertTrue(isbn10.is_valid("0-306-40615-2"))
        self.assertTrue(isbn10.is_valid("080442957X"))

    def test_invalid_value(self):
        self.assertFalse(isbn10.is_valid("0306406153"))

    def test_x_only_appears_at_the_end(self):
        with self.assertRaises(ValueError):
            isbn10.normalize("X306406152")


class ErrorSimulationTests(unittest.TestCase):
    def test_single_digit_report_counts_all_positions(self):
        reports = simulate("4006381333931", ean13.is_valid)
        self.assertEqual(reports[0]["kind"], "single_digit")
        self.assertEqual(reports[0]["attempted"], 117)

    def test_luhn_report_can_hide_mutated_values(self):
        reports = simulate(
            "4242424242424242",
            luhn.is_valid,
            include_values=False,
            mutations=["single_digit"],
        )
        self.assertNotIn("original", reports[0]["examples"][0])
        self.assertNotIn("changed", reports[0]["examples"][0])


if __name__ == "__main__":
    unittest.main()
