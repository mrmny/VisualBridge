import unittest

from i18n import TranslationManager
from visual_abc import (
    HUNGARIAN_ABC,
    LETTER_WORDS,
    MILESTONE_MESSAGES,
    PRAISE_MESSAGES,
    get_active_alphabet,
    match_spoken_letter,
    render_visual_abc_html,
)


class TestVisualABC(unittest.TestCase):
    """
    Unit tests for the Vizuális ABC module and its i18n entries.
    """

    def test_hungarian_abc_has_44_letters_in_order(self):
        self.assertEqual(len(HUNGARIAN_ABC), 44)
        expected_order = [
            "A", "Á", "B", "C", "Cs", "D", "Dz", "Dzs", "E", "É",
            "F", "G", "Gy", "H", "I", "Í", "J", "K", "L", "Ly",
            "M", "N", "Ny", "O", "Ó", "Ö", "Ő", "P", "Q", "R",
            "S", "Sz", "T", "Ty", "U", "Ú", "Ü", "Ű", "V", "W",
            "X", "Y", "Z", "Zs",
        ]
        self.assertEqual([item["upper"] for item in HUNGARIAN_ABC], expected_order)
        for item in HUNGARIAN_ABC:
            self.assertEqual(item["lower"], item["upper"].lower())
            self.assertGreaterEqual(len(item["accepted"]), 1)

    def test_match_spoken_letter(self):
        letter_b = next(item for item in HUNGARIAN_ABC if item["upper"] == "B")
        letter_cs = next(item for item in HUNGARIAN_ABC if item["upper"] == "Cs")
        letter_w = next(item for item in HUNGARIAN_ABC if item["upper"] == "W")

        self.assertTrue(match_spoken_letter("bé", letter_b))
        self.assertTrue(match_spoken_letter("B!", letter_b))
        self.assertFalse(match_spoken_letter("cé", letter_b))

        self.assertTrue(match_spoken_letter("csé", letter_cs))
        self.assertTrue(match_spoken_letter("ez a cs", letter_cs))
        self.assertTrue(match_spoken_letter("dupla vé", letter_w))
        self.assertFalse(match_spoken_letter("", letter_w))

    def test_praise_and_milestones(self):
        self.assertGreaterEqual(len(PRAISE_MESSAGES), 5)
        self.assertIn(44, MILESTONE_MESSAGES)

    def test_get_active_alphabet_foreign_letter_filters(self):
        default_abc = get_active_alphabet()
        self.assertEqual(len(default_abc), 40)
        default_uppers = {item["upper"] for item in default_abc}
        self.assertIn("Dz", default_uppers)
        for foreign in ("Q", "W", "X", "Y"):
            self.assertNotIn(foreign, default_uppers)

        partial_abc = get_active_alphabet(include_q=True, include_y=True)
        self.assertEqual(len(partial_abc), 42)
        partial_uppers = {item["upper"] for item in partial_abc}
        self.assertIn("Q", partial_uppers)
        self.assertIn("Y", partial_uppers)
        self.assertNotIn("W", partial_uppers)
        self.assertNotIn("X", partial_uppers)

        full_abc = get_active_alphabet(
            include_q=True,
            include_w=True,
            include_x=True,
            include_y=True,
        )
        self.assertEqual(len(full_abc), 44)

    def test_render_visual_abc_html_structure(self):
        html_default = render_visual_abc_html(speech_rate=0.9)
        self.assertIn("Betűtanulás", html_default)
        self.assertIn("plaster-fall", html_default)
        self.assertIn("SpeechRecognition", html_default)
        self.assertIn("speechSynthesis", html_default)
        self.assertIn("Dzs", html_default)
        self.assertIn("0.9", html_default)
        self.assertIn("⭐ 0 / 40", html_default)
        self.assertIn("item.upper !== 'Dz'", html_default)

        html_full = render_visual_abc_html(
            speech_rate=1.0,
            include_q=True,
            include_w=True,
            include_x=True,
            include_y=True,
        )
        self.assertIn("⭐ 0 / 44", html_full)
        self.assertIn("Szótanulás", html_full)
        self.assertIn("btn-mode-words", html_full)

    def test_letter_words_complete_and_varied(self):
        self.assertEqual(len(LETTER_WORDS), 43)
        self.assertNotIn("Dz", LETTER_WORDS)
        for item in HUNGARIAN_ABC:
            upper = item["upper"]
            if upper == "Dz":
                continue
            self.assertIn(upper, LETTER_WORDS)
            pool = LETTER_WORDS[upper]
            self.assertGreaterEqual(len(pool), 2, f"{upper} should have >= 2 words")
            for entry in pool:
                self.assertTrue(entry["emoji"])
                self.assertTrue(entry["word"])
                self.assertTrue(
                    entry["word"].lower().startswith(upper.lower()),
                    f"{entry['word']} should start with {upper}",
                )

    def test_i18n_keys_loaded(self):
        mgr = TranslationManager()
        mgr.set_language("hu")
        self.assertEqual(mgr.gettext("Vizuális ABC"), "Vizuális ABC (csak magyarul)")
        mgr.set_language("en")
        self.assertEqual(mgr.gettext("Vizuális ABC"), "Visual ABC (Hungarian only)")


if __name__ == "__main__":
    unittest.main()
