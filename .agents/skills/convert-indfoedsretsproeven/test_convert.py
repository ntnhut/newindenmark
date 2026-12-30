import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from convert import convert


ROOT = Path(__file__).resolve().parents[3]
EXAMPLE_PAPER = ROOT / "resources/indfoedsretsproeven-2023-11.txt"
EXAMPLE_KEY = ROOT / "resources/indfoedsretsproeven-2023-11-retteark.txt"
EXPECTED = ROOT / "source/tests/2023.11.rst"
SCRIPT = Path(__file__).with_name("convert.py")

PAPER = """Indfødsretsprøven
Hjælpemidler: Ingen
Tid: 45 minutter
29. november 2023
Prøven består af 2 spørgsmål.
Eksempel:
A: Example
2 · Indfødsretsprøven · 29. november 2023
Spørgsmål 1-2 er spørgsmål
1. Første
spørgsmål? A: Et
 B: To
 C: Tre
3 · Indfødsretsprøven · 29. november 2023
2. Andet spørgsmål?
 A: Ja
 B: Nej
"""
KEY = """Indfødsretsprøven den 29. november 2023
Retteark
1
 C
2
 A
"""


class ConvertTest(unittest.TestCase):
    def test_converts_wrapped_and_inline_questions(self):
        result = convert(PAPER, KEY)
        self.assertIn("    ## Første spørgsmål?\n    1. [ ] Et\n"
                      "    2. [ ] To\n    3. [x] Tre\n", result)
        self.assertIn("    ## Andet spørgsmål?\n    1. [x] Ja\n    2. [ ] Nej\n", result)
        self.assertNotIn("Example", result)
        self.assertEqual(result.count("    ## "), 2)

    def test_rejects_mismatched_date(self):
        with self.assertRaisesRegex(ValueError, "dates do not match"):
            convert(PAPER, KEY.replace("29. november 2023", "28. november 2023"))

    def test_rejects_missing_or_invalid_answers(self):
        with self.assertRaisesRegex(ValueError, "Question count mismatch"):
            convert(PAPER, KEY.rsplit("2", 1)[0])
        with self.assertRaisesRegex(ValueError, "does not exist"):
            convert(PAPER, KEY.replace("2\n A", "2\n C"))

    def test_rejects_bad_question_number_or_option(self):
        with self.assertRaisesRegex(ValueError, "Expected question 2"):
            convert(PAPER.replace("\n2. Andet", "\n4. Andet"), KEY)
        with self.assertRaisesRegex(ValueError, "invalid answer labels"):
            convert(PAPER.replace(" B: To", " D: To"), KEY)
        with self.assertRaisesRegex(ValueError, "invalid answer labels"):
            convert(PAPER.replace(" C: Tre", " C: Tre\n D: Fire"), KEY)

    @unittest.skipUnless(EXAMPLE_PAPER.exists() and EXAMPLE_KEY.exists(), "example exports not available")
    def test_matches_existing_quiz(self):
        result = convert(EXAMPLE_PAPER.read_text(encoding="utf-8-sig"),
                         EXAMPLE_KEY.read_text(encoding="utf-8-sig"))
        self.assertEqual(result, EXPECTED.read_text(encoding="utf-8"))

    def test_cli_never_overwrites_or_creates_on_error(self):
        with tempfile.TemporaryDirectory() as directory:
            paper = Path(directory) / "paper.txt"
            key = Path(directory) / "key.txt"
            paper.write_text(PAPER, encoding="utf-8")
            key.write_text(KEY, encoding="utf-8")
            output = Path(directory) / "quiz.rst"
            command = [sys.executable, str(SCRIPT), str(paper), str(key), str(output)]
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(output.read_text(encoding="utf-8"), convert(PAPER, KEY))
            output.write_text("existing", encoding="utf-8")
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(output.read_text(encoding="utf-8"), "existing")
            missing = Path(directory) / "missing.rst"
            bad_key = Path(directory) / "bad-key.txt"
            bad_key.write_text(KEY.replace("29. november 2023", "28. november 2023"), encoding="utf-8")
            self.assertNotEqual(
                subprocess.run([sys.executable, str(SCRIPT), str(paper), str(bad_key), str(missing)],
                               capture_output=True).returncode,
                0,
            )
            self.assertFalse(missing.exists())


if __name__ == "__main__":
    unittest.main()
