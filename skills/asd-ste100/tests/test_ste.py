import contextlib
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from standard import dictionary_uses, excerpt, install, verify
from ste_dictionary import headword_lists
from ste_lint import lint
from ste_text import blocks, sentences, word_count


class LintTests(unittest.TestCase):
    def rules(self, text, **options):
        return {finding["rule"] for finding in lint(text, **options)["findings"]}

    def test_no_compliance_claim_even_when_clean(self):
        result = lint("The check passed.")
        self.assertEqual(result["findings"], [])
        self.assertEqual(result["compliance"], "not-established")
        self.assertIn("semantic equivalence", result["unchecked"])

    def test_semicolon_and_contractions(self):
        self.assertEqual(self.rules("Don't stop; we’re ready."), {"4.2", "8.1"})

    def test_literals_are_preserved(self):
        source = 'Use `a;b`. The label is "don’t; touch".\n\n```python\na;b\n```\n'
        self.assertEqual(self.rules(source), set())

    def test_quotes_and_metadata_are_skipped(self):
        self.assertEqual(
            self.rules(
                '---\ntitle: "a;b"\n---\n> Don’t stop; continue.\n\nThe check passed.'
            ),
            set(),
        )

    def test_fence_with_language_and_closing_length(self):
        self.assertEqual(
            self.rules("~~~~sh\na;b\n~~~\nc;d\n~~~~\nThe check passed."), set()
        )

    def test_procedure_boundary_differs_from_description(self):
        text = "Install " + " ".join(["the"] * 20) + "."
        self.assertIn("5.1", self.rules(text, mode="procedure"))
        self.assertNotIn("6.3", self.rules(text))

    def test_lengths_are_review_not_false_certainty(self):
        result = lint(" ".join(["word"] * 26))
        self.assertEqual(result["findings"][0]["severity"], "review")

    def test_paragraph_limit(self):
        self.assertIn("6.6", self.rules("The check passed. " * 7))

    def test_terms_with_different_meanings_are_not_synonym_errors(self):
        self.assertEqual(self.rules("Validate the schema. Confirm receipt."), set())

    def test_may_have_is_not_rewritten(self):
        result = lint("The request may have failed.")
        self.assertEqual(result["findings"][0]["severity"], "review")

    def test_passive_and_ing_are_advisory(self):
        self.assertEqual(self.rules("The ring is damaged."), {"3.5", "3.6"})

    def test_approved_phrasal_verb_not_blanket_banned(self):
        self.assertEqual(self.rules("Put on the gloves."), set())

    def test_single_word_form_is_not_whole_dictionary_check(self):
        self.assertEqual(self.rules("Initiate the process."), set())

    def test_table_cells_and_list_steps_are_separate(self):
        source = "| Step | Result |\n| --- | --- |\n| Check; retry. | Pass. |\n\n1. Open the file.\n2. Read the file."
        self.assertEqual(self.rules(source), {"8.1"})

    def test_numbered_step_continuation_is_checked(self):
        source = "1. Check the valve.\n    If the valve leaks, stop; report the leak."
        self.assertEqual(self.rules(source, mode="procedure"), {"8.1"})

    def test_colon_in_list_label_does_not_add_a_sentence(self):
        self.assertNotIn("6.6", self.rules("- Note: " + "The valve is open. " * 6))

    def test_nested_steps_preserve_prose_and_skip_fenced_code(self):
        source = (
            "1. Open the file.\n"
            "   - Run the command.\n"
            "     ```sh\n"
            "     echo hello; echo world\n"
            "     ```\n"
            "     Check the file; record the result.\n"
            "2. Close the file."
        )
        findings = lint(source, mode="procedure")["findings"]
        self.assertEqual([(f["line"], f["rule"]) for f in findings], [(6, "8.1")])

    def test_inline_code_and_escaped_pipes_in_table_cells(self):
        source = (
            "| Example | Result |\n"
            "| --- | --- |\n"
            "| Use ``a` | b;c``. | Pass. |\n"
            r"| Keep a\|b. | Stop; report the result. |"
        )
        findings = lint(source)["findings"]
        self.assertEqual([(f["line"], f["rule"]) for f in findings], [(4, "8.1")])

    def test_action_noun_phrases_are_reviewed(self):
        for phrase in (
            "Perform an inspection of the valve.",
            "Make an adjustment to the valve.",
            "Carry out a test of the valve.",
            "The worker performed an inspection.",
            "She made an adjustment.",
        ):
            with self.subTest(phrase=phrase):
                findings = lint(phrase)["findings"]
                self.assertIn("3.7", {finding["rule"] for finding in findings})
                self.assertTrue(
                    all(finding["severity"] == "review" for finding in findings)
                )
        self.assertNotIn("3.7", self.rules("Inspect the valve. The inspection passed."))
        self.assertNotIn(
            "3.7", self.rules('Use `perform an inspection`. Read "make an adjustment".')
        )

    def test_trailing_conditions_are_reviewed_only_for_commands_in_procedures(self):
        for text in (
            "Stop the pump if the valve leaks.",
            "Do not open the cover unless the power is off.",
            "Close the cover when the task is complete.",
        ):
            with self.subTest(text=text):
                self.assertIn("5.4", self.rules(text, mode="procedure"))
                self.assertNotIn("5.4", self.rules(text))
        for text in (
            "If the valve leaks, stop the pump.",
            "You can stop the pump if the valve leaks.",
            "The indicator is red when the pump stops.",
            "Check `if (ready)`.",
        ):
            with self.subTest(text=text):
                self.assertNotIn("5.4", self.rules(text, mode="procedure"))

    def test_commands_in_inline_notes_are_reviewed(self):
        for text in (
            "Note: Remove the cover.",
            "NOTE: The pump is off. Open the valve.",
            "- **Note:** Do not open the cover.",
        ):
            with self.subTest(text=text):
                self.assertIn("5.5", self.rules(text))
        for text in (
            "Note: The cover is open.",
            "Note: You can remove the cover.",
            "Note: Readings are available.",
            'Note: The label is "Remove the cover".',
            "Remove the cover.",
        ):
            with self.subTest(text=text):
                self.assertNotIn("5.5", self.rules(text))
        self.assertNotIn("5.5", self.rules("> Note: Remove the cover."))

    def test_parentheses_quotes_measurements_hyphens(self):
        cases = {
            "The unit weighs 20 kg.": 4,
            'Select "Service Overview".': 2,
            "Remove the valve (10, Figure 1).": 4,
            "Use a high-pressure hose.": 4,
            "The temperature is 10 degrees Celsius.": 4,
            "Set `REQUEST_TIMEOUT` to 10 s.": 4,
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(word_count(text), expected)

    def test_proper_names_and_titles_can_be_supplied(self):
        self.assertEqual(
            word_count("Read the System Repair Manual.", ["System Repair Manual"]), 3
        )

    def test_abbreviations_and_decimals(self):
        self.assertEqual(len(sentences("Refer to Fig. 2. The value is 2.5.")), 2)

    def test_list_intro_colon_is_a_boundary(self):
        parts = list(blocks("Do these steps:\n- Open the file.\n- Read the file."))
        self.assertEqual(parts[0], (1, "Do these steps:"))
        self.assertEqual(len(parts), 3)


class ProcessTests(unittest.TestCase):
    def run_cli(self, *args, text=""):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "ste_lint.py"), *args],
            input=text,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_json_and_default_exit(self):
        result = self.run_cli("--json", text="Do this; then stop.")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)[0]["findings"][0]["rule"], "8.1")

    def test_review_exit_is_opt_in(self):
        self.assertEqual(self.run_cli(text="The result has changed.").returncode, 0)
        self.assertEqual(
            self.run_cli(
                "--fail-on", "review", text="The result has changed."
            ).returncode,
            1,
        )
        self.assertEqual(
            self.run_cli("--fail-on", "never", text="Do this; stop.").returncode, 0
        )

    def test_added_review_checks_keep_default_exit_behavior(self):
        text = (
            "Note: Remove the cover. Perform an inspection. Stop the pump if it leaks."
        )
        result = self.run_cli("--json", "--mode", "procedure", text=text)
        self.assertEqual(result.returncode, 0)
        findings = json.loads(result.stdout)[0]["findings"]
        self.assertEqual(
            {finding["rule"] for finding in findings}, {"3.7", "5.4", "5.5"}
        )
        self.assertTrue(all(finding["severity"] == "review" for finding in findings))
        self.assertEqual(self.run_cli("--fail-on", "review", text=text).returncode, 1)

    def test_missing_file_and_invalid_terms_fail_explicitly(self):
        self.assertEqual(self.run_cli("/nonexistent/ste-lint-input.md").returncode, 2)
        with tempfile.TemporaryDirectory() as temporary:
            terms = Path(temporary) / "terms.json"
            terms.write_text('{"word": "value"}')
            result = self.run_cli("--terms", str(terms))
            self.assertEqual(result.returncode, 2)
            self.assertIn("JSON array", result.stderr)

    def test_cli_does_not_modify_input(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "input.md"
            path.write_text("Do this; then stop.")
            before = path.read_bytes()
            self.run_cli(str(path))
            self.assertEqual(path.read_bytes(), before)


class ReferenceTests(unittest.TestCase):
    def test_changed_reference_is_rejected(self):
        with self.assertRaises(ValueError):
            verify(b"not the official PDF")

    def test_bounded_reference_reader(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "issue9.txt").write_text("Heading\nRule X\nDetail\nOther\n")
            with contextlib.redirect_stdout(io.StringIO()) as output:
                excerpt(root, "Rule X", 1)
            self.assertIn("Detail", output.getvalue())
            self.assertNotIn("Other", output.getvalue())

    def test_install_caches_extraction_for_later_reads(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            fixture = b"fixture"

            def convert(command, **kwargs):
                Path(command[-1]).write_text(
                    "Rule X\nDetail\n\fWord  Approved meaning/\n"
                    "DAMAGE (n)  Deterioration\ndamage (v)  Example\n"
                    "ensure (v)  Example\n"
                )

            with (
                patch("standard.SHA256", hashlib.sha256(fixture).hexdigest()),
                patch("standard.urllib.request.urlopen") as download,
                patch("standard.subprocess.run", side_effect=convert) as conversion,
                contextlib.redirect_stdout(io.StringIO()) as output,
            ):
                download.return_value.__enter__.return_value.read.return_value = fixture
                install(root)
                excerpt(root, "Rule X", 1)
            conversion.assert_called_once()
            self.assertIn("Detail", output.getvalue())
            self.assertEqual(
                {path.name for path in root.iterdir()},
                {"issue9.txt", "issue9-dictionary.json"},
            )
            (root / "issue9.txt").unlink()
            self.assertEqual(dictionary_uses(root), {"damage": True, "ensure": False})

    def test_missing_query_is_explicit(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "standard.py"), "read"],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 2)

    def test_download_change_preserves_existing_installation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            existing = root / "issue9.txt"
            existing.write_bytes(b"previous")
            with patch("standard.urllib.request.urlopen") as download:
                download.return_value.__enter__.return_value.read.return_value = (
                    b"changed source"
                )
                with self.assertRaises(ValueError):
                    install(root)
            self.assertEqual(existing.read_bytes(), b"previous")


class DictionaryTests(unittest.TestCase):
    def test_review_reports_listed_uses_but_skips_unknown_and_literal_words(self):
        entries = headword_lists(
            "unrelated (v)  Example\n"
            "\fWord               Approved meaning/\n"
            "DAMAGE (n)          Deterioration\n"
            "damage (v)          Example\n"
            "ensure (v)          Example\n"
            "avoid (v)           Example\n"
        )
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "issue9-dictionary.json").write_text(json.dumps(entries))
            dictionary = dictionary_uses(root)
        result = lint(
            "Ensure Kubernetes records the damage. Run `avoid`.",
            dictionary=dictionary,
        )
        self.assertTrue(result["dictionary_checked"])
        findings = result["findings"]
        self.assertEqual(len(findings), 2)
        self.assertTrue(all(item["severity"] == "review" for item in findings))
        self.assertIn("'damage' has approved and unapproved", findings[0]["message"])
        self.assertIn("'ensure' is listed as unapproved", findings[1]["message"])
        self.assertNotIn("unrelated", dictionary)

    def test_rejects_missing_dictionary_table(self):
        with self.assertRaisesRegex(ValueError, "headwords"):
            headword_lists("A corrupted or unsupported extraction")


if __name__ == "__main__":
    unittest.main()
