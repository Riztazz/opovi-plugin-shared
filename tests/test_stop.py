"""Tests that the commands call stop when a run ends with an error or nothing to propose (kit 0.10.0).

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
STEP_7 = "7. **A run that ends with no answer.**"
STEP_8 = "8. **Report it**"


def fragment(name: str) -> str:
    return " ".join((KIT / "fragments" / f"{name}.md").read_text(encoding="utf-8").split())


def step_seven() -> str:
    serve = fragment("serve")
    return serve[serve.index(STEP_7) : serve.index(STEP_8)]


def tools_line(name: str) -> list[str]:
    header = (KIT / "commands" / f"{name}.md").read_text(encoding="utf-8").split("---")[1]
    line = next(row for row in header.splitlines() if row.startswith("tools:"))
    return line.removeprefix("tools:").split()


def render(vendor_name: str) -> tuple[dict, dict[str, str]]:
    vendor = sync.load_vendor(KIT, vendor_name)
    return vendor, sync.render(KIT, vendor, sync.repository_of(KIT, vendor))


class EveryServingCommandAllowsStop(unittest.TestCase):
    def test_stop_is_an_opovi_tool_and_only_the_serving_commands_allow_it(self):
        self.assertIn("stop", sync.OPOVI_TOOLS, "sync.py allows stop")
        for name in SERVING:
            self.assertIn("stop", tools_line(name), f"{name}'s tools line allows stop")
        self.assertNotIn("stop", tools_line("fetch-list"), "the list command claims nothing, so it never stops an issue")

    def test_claude_code_pre_allows_stop_in_exactly_the_serving_commands(self):
        _, made = render("claude-code")
        granted = {path for path, text in made.items() if path.startswith("commands/") and "mcp__plugin_opovi_opovi__stop" in text.split("---")[1]}
        self.assertEqual(granted, {"commands/fetch-all.md", "commands/fetch-single.md"}, "only the serving commands pre-allow stop")

    def test_each_vendors_serving_commands_tell_the_agent_to_call_stop_in_that_vendors_words(self):
        for vendor_name in VENDORS:
            vendor, made = render(vendor_name)
            mention = vendor["toolMention"].format(tool="stop")
            served = [path for path in made if any(name in path for name in SERVING)]
            self.assertEqual(len(served), 2, f"{vendor_name} renders both serving commands, got {served}")
            for path in served:
                self.assertIn(f"call {mention} as your last call on the issue", " ".join(made[path].split()), f"{path} tells the agent to call stop")
            listing = next(text for path, text in made.items() if "fetch-list" in path)
            self.assertNotIn("as your last call on the issue", listing, f"{vendor_name}'s list command names no stop step")


class TheServeFragmentEndsARunWithStop(unittest.TestCase):
    def test_an_error_it_cannot_get_past_or_nothing_to_propose_ends_with_stop_and_a_reason(self):
        step = step_seven()
        self.assertIn("{{tool:stop}}", step, "step 7 names stop")
        for word in ("`reason`", "`issueId`", "`kitVersion`", "300", "last call", "nothing to propose", "error you cannot get past"):
            self.assertIn(word, step, f"step 7 names {word}")

    def test_an_answered_issue_needs_no_stop_and_a_round_that_fails_before_end_round_still_stops(self):
        step = step_seven()
        self.assertIn("needs no {{tool:stop}}", step, "an answered issue is never stopped")
        self.assertIn("A turn or a round that fails before {{tool:end_round}} still ends with {{tool:stop}}", step, "a half-done turn is stopped")

    def test_a_claim_is_never_left_to_lapse_in_silence_and_a_long_write_needs_no_keep_alive_call(self):
        step = step_seven()
        self.assertIn("never leave a claim to lapse in silence", step, "a claim is never left silently")
        self.assertIn("make no extra call to stay alive", step, "a long write keeps going with no extra call")
        self.assertIn("3 minutes", step, "the quiet rule is named")

    def test_a_refused_answer_after_two_tries_is_stopped_with_the_refusal_as_the_reason(self):
        serve = fragment("serve")
        step_six = serve[serve.index("6. **A refused answer.**") : serve.index(STEP_7)]
        self.assertIn("stop the issue as step 7 says, with the refusal's text as its `reason`", step_six, "step 6 stops what it gave up on")

    def test_a_no_proposal_ask_you_cannot_do_is_stopped_and_no_longer_left_to_lapse(self):
        serve = fragment("serve")
        step_four = serve[serve.index("4. **An ask you cannot do.**") : serve.index("5. **The turn's proposals.**")]
        self.assertIn("stop the issue, as step 7 says", step_four, "step 4 sends a no-proposal ask to step 7")
        self.assertNotIn("lapse", step_four, "a claim is stopped, never left to lapse")

    def test_the_stop_claim_cap_is_named_and_the_report_names_a_stop(self):
        serve = fragment("serve")
        self.assertIn("the 3 an issue is given", step_seven(), "a stop spends one of the issue's 3 claims")
        self.assertIn("ai-handoff.claims-exhausted", step_seven(), "the claim past the cap is named")
        self.assertIn("that you stopped it and the `reason` you gave", serve[serve.index(STEP_8) :], "the report names a stop")

    def test_a_refused_stop_is_sent_once_and_the_refusals_it_meets_are_named(self):
        step = step_seven()
        self.assertIn("**A refused stop** is never sent again", step.replace("{{tool:stop}}", "stop"), "a refused stop is sent once")
        for code in ("wire.invalid", "ai-handoff.not-claimed", "ai-handoff.claimed-elsewhere", "ai-handoff.issue-missing", "ai-handoff.issue-closed"):
            self.assertIn(code, step, f"{code} is handled for a stop")
        refused_anyway = step.split("**No call goes through.**")[1]
        for code in ("ai-handoff.kit-outdated", "ai-handoff.kit-missing", "ai-handoff.token-invalid", "ai-handoff.forbidden"):
            self.assertIn(code, refused_anyway, f"{code} refuses stop too, so none is sent")
        self.assertNotIn("ai-handoff.harness-read-rate", refused_anyway, "a rate refusal leaves the stop open")


class TheRefusalsStopWhatTheyLeaveClaimed(unittest.TestCase):
    def test_a_command_ending_refusal_after_a_claim_stops_the_claimed_issue_first(self):
        refusals = fragment("refusals")
        head = refusals[: refusals.index("- `ai-handoff.harness-stale`")]
        self.assertIn("stop the claimed issue first", head, "a refusal that ends the command stops the claim first")
        for code in ("ai-handoff.kit-outdated", "ai-handoff.kit-missing", "ai-handoff.token-invalid", "ai-handoff.forbidden"):
            self.assertIn(code, head, f"{code} is named as refusing a stop too")
        self.assertNotIn("ai-handoff.harness-read-rate", head, "the rate refusal is not one that refuses a stop")

    def test_a_missing_harness_version_stops_the_issue_it_holds_before_going_on(self):
        refusals = fragment("refusals")
        entry = refusals[refusals.index("- `ai-handoff.version-missing`") : refusals.index("- `ai-handoff.claims-exhausted`")]
        self.assertIn("stop it with the text as its reason, then go on with the next issue", entry, "version-missing stops the claim")

    def test_a_refused_stop_is_the_exception_to_claiming_again_on_not_claimed(self):
        refusals = fragment("refusals")
        entry = refusals[refusals.index("- `ai-handoff.not-claimed`") : refusals.index("Any other code")]
        self.assertIn("A refused stop is the exception: show the text, and claim nothing again", entry, "not-claimed on a stop claims nothing")

    def test_the_claim_cap_refusal_goes_on_with_the_next_issue(self):
        refusals = fragment("refusals")
        entry = refusals[refusals.index("- `ai-handoff.claims-exhausted`") : refusals.index("- `ai-handoff.not-claimed`")]
        self.assertIn("go on with the next issue", entry, "a failed issue is passed over")


class TheRulesAndCommandsNameStop(unittest.TestCase):
    def test_the_rules_say_what_stop_shows_the_person(self):
        rules = fragment("rules")
        self.assertIn("has ten", rules, "the rules count ten tools")
        self.assertIn("the reason `stop` shows the person when a run ends with no answer", rules, "the rules say what stop is for")

    def test_the_closing_words_of_the_serving_commands_name_a_stopped_outcome(self):
        text = " ".join((KIT / "commands" / "fetch-all.md").read_text(encoding="utf-8").split())
        self.assertIn('or "stopped" with its reason', text, "the run's table has a stopped outcome")
        text = " ".join((KIT / "commands" / "fetch-single.md").read_text(encoding="utf-8").split())
        self.assertIn("When the issue is served, refused or stopped, end the turn.", text, "a stopped issue ends the turn too")


class TheContractListsStop(unittest.TestCase):
    def row(self) -> str:
        contract = (KIT / "contract.md").read_text(encoding="utf-8")
        self.assertIn("## The ten tools", contract, "the contract counts ten tools")
        return next(line for line in contract.splitlines() if line.startswith("| `stop`"))

    def test_the_contract_lists_stop_with_its_input_answer_and_refusals(self):
        row = self.row()
        for word in ("`issueId`", "`reason`", "`kitVersion`", "300", "`status`", '"open"', "3 minutes"):
            self.assertIn(word, row, f"the stop row names {word}")
        for code in (
            "ai-handoff.not-claimed", "ai-handoff.claimed-elsewhere", "ai-handoff.issue-missing", "ai-handoff.issue-closed",
            "wire.invalid", "ai-handoff.kit-outdated", "ai-handoff.kit-missing", "ai-handoff.token-invalid", "ai-handoff.forbidden",
        ):
            self.assertIn(code, row, f"the stop row names the refusal {code}")

    def test_the_stop_row_says_a_failed_round_is_stopped_and_a_stop_spends_a_claim(self):
        row = self.row()
        self.assertIn("a round that fails before `end_round` still ends with `stop`", row, "a half-done round is stopped")
        self.assertIn("a claim that ended in a stop too", row, "a stop spends a claim")
        self.assertIn("ai-handoff.claims-exhausted", row, "the cap refusal is named")

    def test_the_refusal_table_has_the_cap_row_and_the_stop_exception_to_claiming_again(self):
        contract = (KIT / "contract.md").read_text(encoding="utf-8")
        self.assertTrue(any(line.startswith("| `ai-handoff.claims-exhausted`") for line in contract.splitlines()), "the table has the cap row")
        row = next(line for line in contract.splitlines() if line.startswith("| `ai-handoff.not-claimed`"))
        self.assertIn("A refused `stop` is the exception", row, "not-claimed on a stop claims nothing again")
        row = next(line for line in contract.splitlines() if line.startswith("| `ai-handoff.version-missing`"))
        self.assertIn("stops the issue it holds the claim of", row, "version-missing stops the claim")


if __name__ == "__main__":
    unittest.main()
