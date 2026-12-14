"""Tests that no text an agent reads tells it about decision cards, the cards a change rests on, or a job (kit 0.8.0).

The Opovi server sends no card and reads none: a claim answers no `openCards` and no job block, and
`submit_proposal` refuses `restsOn` and `decisions` as unknown input.
Run from the kit's folder: py -3 -B -m unittest discover -s tests -v
"""

import re
import sys
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT))

import sync  # noqa: E402

VENDORS = ("antigravity", "claude-code", "codex")

CARD_WORDS = re.compile(r"decision cards?|cards only|restsOn|rests_on|openCards|moreCards|`decisions`|## Job|\*\*The job\.\*\*")


def agent_texts() -> dict[str, str]:
    """Every source an agent reads: the contract, the fragments and the commands."""
    paths = [KIT / "contract.md", *sorted((KIT / "fragments").glob("*.md")), *sorted((KIT / "commands").glob("*.md"))]
    return {path.relative_to(KIT).as_posix(): path.read_text(encoding="utf-8") for path in paths}


class NoTextAnAgentReadsNamesACard(unittest.TestCase):
    def test_no_source_names_a_decision_card_a_rests_on_or_the_job_block(self):
        for name, text in agent_texts().items():
            self.assertEqual(CARD_WORDS.findall(text), [], f"{name} names no decision card, restsOn or job block")

    def test_no_rendered_plugin_file_names_a_decision_card(self):
        for vendor_name in VENDORS:
            vendor = sync.load_vendor(KIT, vendor_name)
            for path, text in sync.render(KIT, vendor, sync.repository_of(KIT, vendor)).items():
                self.assertEqual(CARD_WORDS.findall(text), [], f"{vendor_name}'s {path} names no decision card")

    def test_the_submit_answer_lists_no_decisions(self):
        contract = (KIT / "contract.md").read_text(encoding="utf-8")
        submit = next(line for line in contract.splitlines() if line.startswith("| `submit_proposal`"))
        answer = submit.rsplit("|", 2)[1]
        self.assertIn("`proposalId`, `status`, `findings`", answer, "submit_proposal answers the proposal and its findings alone")


class AnAskTheAgentCannotDoIsAPageWithItsWhy(unittest.TestCase):
    def test_the_serving_order_answers_an_ask_it_cannot_do_with_a_page_and_its_why(self):
        serve = " ".join((KIT / "fragments" / "serve.md").read_text(encoding="utf-8").split())
        start = serve.index("**An ask you cannot do.**")
        step = serve[start:serve.index("**", start + len("**An ask you cannot do.**"))]
        self.assertIn("`why`", step, "an ask the agent cannot do says what is missing in the proposal's why")
        self.assertIn("`notes`", step, "in a build round it is said in the round's notes")

    def test_the_contract_answers_an_ask_it_cannot_do_without_a_card(self):
        contract = " ".join((KIT / "contract.md").read_text(encoding="utf-8").split())
        self.assertIn("An agent that cannot do what an issue asks", contract, "the contract keeps the case")
        self.assertIn("`why`", contract[contract.index("An agent that cannot do what an issue asks"):], "the case answers through the why")


if __name__ == "__main__":
    unittest.main()
