import unittest

from i18n import TranslationManager
from visual_matek import (
    check_math_answer,
    generate_math_problem,
    render_visual_matek_html,
)


class TestVisualMatek(unittest.TestCase):
    """
    Unit tests for the Vizuális MATEK module and its i18n entries.
    """

    def test_addition_within_range(self):
        for max_val in (20, 100):
            for _ in range(50):
                p = generate_math_problem("add", max_val=max_val)
                self.assertGreaterEqual(p["a"], 0)
                self.assertGreaterEqual(p["b"], 0)
                self.assertLessEqual(p["answer"], max_val)
                self.assertEqual(p["answer"], p["a"] + p["b"])

    def test_subtraction_never_negative(self):
        for max_val in (20, 100):
            for _ in range(50):
                p = generate_math_problem("sub", max_val=max_val)
                self.assertGreaterEqual(p["a"], p["b"])
                self.assertGreaterEqual(p["b"], 0)
                self.assertGreaterEqual(p["answer"], 0)
                self.assertEqual(p["answer"], p["a"] - p["b"])

    def test_multiplication_table_bounds(self):
        for size in (10, 20):
            for _ in range(50):
                p = generate_math_problem("mul", table_size=size)
                self.assertGreaterEqual(p["a"], 1)
                self.assertLessEqual(p["a"], size)
                self.assertGreaterEqual(p["b"], 1)
                self.assertLessEqual(p["b"], size)
                self.assertEqual(p["answer"], p["a"] * p["b"])

    def test_division_exact_and_nonzero_divisor(self):
        for max_val in (20, 100):
            for _ in range(50):
                p = generate_math_problem("div", max_val=max_val)
                self.assertGreaterEqual(p["b"], 1)
                self.assertGreaterEqual(p["answer"], 0)
                self.assertLessEqual(p["a"], max_val)
                self.assertEqual(p["a"], p["b"] * p["answer"])

    def test_check_math_answer(self):
        self.assertTrue(check_math_answer("14", 14))
        self.assertTrue(check_math_answer(" 0 ", 0))
        self.assertFalse(check_math_answer("15", 14))
        self.assertFalse(check_math_answer("", 14))
        self.assertFalse(check_math_answer("abc", 14))

    def test_render_visual_matek_html(self):
        html = render_visual_matek_html(speech_rate=0.9, max_val=20, table_size=10)
        self.assertIn("Összeadás", html)
        self.assertIn("Kivonás", html)
        self.assertIn("Szorzás (Szorzótábla)", html)
        self.assertIn("Osztás", html)
        self.assertIn("MAX_VAL = 20", html)
        self.assertIn("TABLE_SIZE = 10", html)
        self.assertIn("lit-header", html)
        self.assertIn("lit-target", html)

    def test_i18n_keys_loaded(self):
        mgr = TranslationManager()
        mgr.set_language("hu")
        self.assertEqual(mgr.gettext("Vizuális MATEK"), "Vizuális MATEK (csak magyarul)")
        mgr.set_language("en")
        self.assertEqual(mgr.gettext("Vizuális MATEK"), "Visual MATH (Hungarian only)")


if __name__ == "__main__":
    unittest.main()
