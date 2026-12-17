"""Tests that a turn sends each proposal it needs, then end_round, and that a page holds world text only (kit 0.12.0).

Run from the kit's folder: py -3 -B -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT))

SERVING = ("fetch-all", "fetch-single")


def fragment(name: str) -> str:
    return " ".join((KIT / "fragments" / f"{name}.md").read_text(encoding="utf-8").split())


def command(name: str) -> str:
    return " ".join((KIT / "commands" / f"{name}.md").read_text(encoding="utf-8").split())


class ATurnSendsSeveralProposalsThenEndRound(unittest.TestCase):
    def test_the_serve_fragment_sends_each_proposal_then_ends_the_turn_with_end_round(self):
        serve = fragment("serve")
        step = serve[serve.index("**The turn's proposals.**") : serve.index("**A round of a world's build**")]
        self.assertIn("{{tool:submit_proposal}}", step, "the turn's step sends with submit_proposal")
        self.assertIn("{{tool:end_round}}", step, "the turn's step ends with end_round")
        self.assertLess(
            step.index("{{tool:submit_proposal}}"),
            step.index("{{tool:end_round}}"),
            "the turn's proposals come before its end",
        )
        self.assertIn("ai-handoff.turn-empty", step, "a turn with no proposal is stopped, not ended")
        self.assertNotIn("One issue gets one proposal", serve, "no line keeps an issue to one proposal")

    def test_every_serving_command_says_it_ends_each_turn_with_end_round(self):
        for name in SERVING:
            text = command(name)
            self.assertIn("{{tool:end_round}}", text, f"{name} names end_round")
            self.assertNotIn("one proposal each", text, f"{name} keeps no issue to one proposal")
            self.assertNotIn("with one proposal,", text, f"{name} keeps no issue to one proposal")

    def test_the_contract_says_end_round_answers_a_turn_with_its_count(self):
        contract = (KIT / "contract.md").read_text(encoding="utf-8")
        row = next(line for line in contract.splitlines() if line.startswith("| `end_round`"))
        for word in ("`proposals`", "`status`", "ai-handoff.turn-empty", "ai-handoff.turn-end-answers"):
            self.assertIn(word, row, f"the end_round row names {word}")


class APageHoldsWorldTextOnly(unittest.TestCase):
    def test_the_serve_fragment_names_questions_the_link_form_and_the_sections_about_the_page(self):
        serve = fragment("serve")
        for word in ("`questions`", "`[[slug|label]]`", "Links", "Notes", "Summary", "What the chapter does", "`why`"):
            self.assertIn(word, serve, f"serve names {word}")
        self.assertIn("lint.could-be-link", serve, "serve names the finding of a plain page name")

    def test_the_contract_names_questions_and_the_about_page_refusal(self):
        contract = (KIT / "contract.md").read_text(encoding="utf-8")
        submit = next(line for line in contract.splitlines() if line.startswith("| `submit_proposal`"))
        self.assertIn("`questions`", submit, "the submit_proposal row names questions")
        self.assertIn("ai-handoff.page-about-page", contract, "the contract names the about-page refusal")


if __name__ == "__main__":
    unittest.main()
