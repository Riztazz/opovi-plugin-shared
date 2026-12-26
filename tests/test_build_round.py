"""Tests that the commands work a round of a world's build: several proposals, then end_round (kit 0.7.0).

Run from the kit's folder: py -3 -B -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT))

import sync  # noqa: E402

SERVING = ("fetch-all", "fetch-single")
VENDORS = ("antigravity", "claude-code", "codex")


def fragment(name: str) -> str:
    return " ".join((KIT / "fragments" / f"{name}.md").read_text(encoding="utf-8").split())


def tools_line(name: str) -> list[str]:
    header = (KIT / "commands" / f"{name}.md").read_text(encoding="utf-8").split("---")[1]
    line = next(row for row in header.splitlines() if row.startswith("tools:"))
    return line.removeprefix("tools:").split()


class EveryServingCommandAllowsEndRound(unittest.TestCase):
    def test_end_round_is_an_opovi_tool_and_every_serving_command_allows_it(self):
        self.assertIn("end_round", sync.OPOVI_TOOLS, "sync.py allows end_round")
        for name in SERVING:
            self.assertIn("end_round", tools_line(name), f"{name}'s tools line allows end_round")
        for vendor_name in VENDORS:
            vendor = sync.load_vendor(KIT, vendor_name)
            for path, text in sync.render(KIT, vendor, sync.repository_of(KIT, vendor)).items():
                if vendor_name == "claude-code" and path.startswith("commands/fetch-s"):
                    self.assertIn("mcp__plugin_opovi_opovi__end_round", text.split("---")[1], f"{path} pre-allows end_round")


class TheServeFragmentWorksABuildRound(unittest.TestCase):
    def test_a_claim_that_answers_build_is_served_with_several_proposals_then_end_round(self):
        serve = fragment("serve")
        self.assertIn("`build`", serve, "serve reads the claim's build")
        self.assertIn("{{tool:end_round}}", serve, "serve ends a round with end_round")
        round_step = serve[serve.index("**A round of a world's build**") :]
        self.assertLess(
            round_step.index("{{tool:submit_proposal}}"),
            round_step.index("{{tool:end_round}}"),
            "the round's proposals come before its end",
        )
        for word in ("`phase`", "`plan`", "`choices`", "`answers`", "`notes`"):
            self.assertIn(word, serve, f"the build step names {word}")

    def test_a_round_writes_each_pick_of_the_person_into_its_pages(self):
        round_step = fragment("serve").split("**A round of a world's build**")[1].split("6. **A refused answer.**")[0]
        self.assertIn("`picks`", round_step, "the build step reads the person's picks")
        self.assertIn("write each pick into the pages this round sends", round_step, "the picks reach the pages")

    def test_the_rules_name_ten_tools_and_the_kit_version_sentence_lists_end_round_and_stop(self):
        rules = fragment("rules")
        self.assertIn("has ten", rules, "the rules count ten tools")
        sentence = rules[rules.index("Identify this plugin on every call.") : rules.index("Update note.")]
        self.assertIn("`submit_proposal`, `end_round` and `stop`)", sentence, "the kitVersion sentence lists end_round and stop")


class TheContractListsEndRound(unittest.TestCase):
    def test_the_contract_lists_end_round_and_the_build_fields_of_claim_and_submit(self):
        contract = (KIT / "contract.md").read_text(encoding="utf-8")
        self.assertIn("## The ten tools", contract, "the contract counts ten tools")
        row = next(line for line in contract.splitlines() if line.startswith("| `end_round`"))
        for word in ("`issueId`", "`kitVersion`", "`answers`", "`threadId`", "`text`", "`state`", "`phase`", "`round`"):
            self.assertIn(word, row, f"the end_round row names {word}")
        self.assertNotIn("`next`", row, "every end opens a review, so the end_round answer names no next phase")
        submit = next(line for line in contract.splitlines() if line.startswith("| `submit_proposal`"))
        for word in ("`phase`", "`plan`", "`choices`"):
            self.assertIn(word, submit, f"the submit_proposal row names {word}")
        claim = next(line for line in contract.splitlines() if line.startswith("| `claim`"))
        for word in ("`build`", "`notes`", "`picks`"):
            self.assertIn(word, claim, f"the claim row names {word}")


if __name__ == "__main__":
    unittest.main()
