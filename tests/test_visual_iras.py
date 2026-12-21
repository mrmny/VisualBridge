import unittest

from i18n import TranslationManager
from visual_abc import HUNGARIAN_ABC, OPTIONAL_FOREIGN_LETTERS
from visual_iras import (
    WRITING_ITEMS,
    evaluate_spelling_step,
    match_spoken_word,
    render_visual_iras_html,
    tokenize_hungarian_word,
)


class TestVisualIras(unittest.TestCase):
    """
    Unit tests for the Vizuális ÍRÁS module and its i18n entries.
    """

    def test_tokenize_hungarian_word(self):
        self.assertEqual(tokenize_hungarian_word("sapka"), ["S", "A", "P", "K", "A"])
        self.assertEqual(tokenize_hungarian_word("szék"), ["Sz", "É", "K"])
        self.assertEqual(tokenize_hungarian_word("tyúk"), ["Ty", "Ú", "K"])
        self.assertEqual(tokenize_hungarian_word("asztal"), ["A", "Sz", "T", "A", "L"])
        self.assertEqual(tokenize_hungarian_word("csillag"), ["Cs", "I", "L", "L", "A", "G"])

    def test_sapka_spelling_feedback_flow(self):
        target = tokenize_hungarian_word("sapka")

        step_s = evaluate_spelling_step(["S"], target)
        self.assertEqual(step_s["status"], "progress")
        self.assertEqual(step_s["message"], "Helyes, következő betű!")

        step_sp = evaluate_spelling_step(["S", "P"], target)
        self.assertEqual(step_sp["status"], "wrong_last")
        self.assertEqual(step_sp["first_wrong_index"], 1)
        self.assertEqual(step_sp["message"], "Jól gondold meg!")

        step_spa = evaluate_spelling_step(["S", "P", "A"], target)
        self.assertEqual(step_spa["status"], "check_earlier")
        self.assertEqual(step_spa["first_wrong_index"], 1)
        self.assertEqual(step_spa["message"], "Légyszíves, ellenőrizd le!")

        step_done = evaluate_spelling_step(["S", "A", "P", "K", "A"], target)
        self.assertEqual(step_done["status"], "complete")
        self.assertEqual(step_done["message"], "Tökéletes, telitalálat!")

    def test_all_writing_items_spellable_with_keyboard(self):
        keyboard = {
            item["upper"]
            for item in HUNGARIAN_ABC
            if item["upper"] not in OPTIONAL_FOREIGN_LETTERS
        }
        self.assertGreaterEqual(len(WRITING_ITEMS), 20)
        for item in WRITING_ITEMS:
            tokens = tokenize_hungarian_word(item["word"])
            self.assertTrue(tokens)
            for tok in tokens:
                self.assertIn(tok, keyboard, f"Token {tok} from {item['word']} missing on keyboard")

    def test_match_spoken_word(self):
        birka = next(it for it in WRITING_ITEMS if it["word"] == "birka")
        self.assertTrue(match_spoken_word("birka", birka))
        self.assertTrue(match_spoken_word("ez egy bárány", birka))
        self.assertFalse(match_spoken_word("kutya", birka))

    def test_render_visual_iras_html_structure(self):
        html = render_visual_iras_html(speech_rate=0.9)
        self.assertIn("Mit látsz a képen?", html)
        self.assertIn("Gratulálok, valóban", html)
        self.assertIn("⌫ Töröl", html)
        self.assertIn("Tökéletes, telitalálat!", html)
        self.assertIn("SpeechRecognition", html)
        self.assertIn("0.9", html)

    def test_i18n_keys_loaded(self):
        mgr = TranslationManager()
        mgr.set_language("hu")
        self.assertEqual(mgr.gettext("Vizuális ÍRÁS"), "Vizuális ÍRÁS (csak magyarul)")
        mgr.set_language("en")
        self.assertEqual(mgr.gettext("Vizuális ÍRÁS"), "Visual WRITING (Hungarian only)")


if __name__ == "__main__":
    unittest.main()
