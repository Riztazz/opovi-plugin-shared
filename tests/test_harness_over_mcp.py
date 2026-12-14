"""Tests that the commands read the world's harness over MCP and read nothing on the person's PC (kit 0.5.0).

Run from the kit's folder: py -3 -B -m unittest discover -s tests -v
"""

import re
import sys
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT))

import sync  # noqa: E402

COMMANDS = ("fetch-all", "fetch-list", "fetch-single")
VENDORS = ("antigravity", "claude-code", "codex")


def fragment(name: str) -> str:
    return " ".join((KIT / "fragments" / f"{name}.md").read_text(encoding="utf-8").split())


def command(name: str) -> str:
    return " ".join((KIT / "commands" / f"{name}.md").read_text(encoding="utf-8").split())


def rendered(vendor_name: str) -> dict[str, str]:
    vendor = sync.load_vendor(KIT, vendor_name)
    return sync.render(KIT, vendor, sync.repository_of(KIT, vendor))


def command_texts() -> list[tuple[str, str, str]]:
    """(vendor, path, text) of every rendered command file."""
    found = []
    for vendor_name in VENDORS:
        for path, text in rendered(vendor_name).items():
            if path.endswith(".md"):
                found.append((vendor_name, path, text))
    return found


class NoCommandReadsThePc(unittest.TestCase):
    def test_no_command_reads_opovi_json_or_any_file_on_the_pc(self):
        texts = command_texts()
        self.assertEqual(len(texts), 9, "three commands for each of the three vendors")
        for vendor_name, path, text in texts:
            for word in ("opovi.json", "worldId", "harnessVersion", "in this folder", "world folder", "serverUrl"):
                self.assertNotIn(word, text, f"{vendor_name}'s {path} names no {word}: nothing is read on the PC")
            self.assertIn("read nothing on this pc", " ".join(text.split()).lower(), f"{vendor_name}'s {path} says it reads nothing on the PC")

    def test_the_preflight_and_the_opovi_json_schema_are_gone_from_the_kit(self):
        self.assertFalse((KIT / "fragments" / "preflight.md").exists(), "no preflight fragment")
        self.assertFalse((KIT / "schema" / "opovi.schema.json").exists(), "no opovi.json schema")
        for name in COMMANDS:
            self.assertNotIn("{{include:preflight}}", command(name), f"{name} includes no preflight")

    def test_a_claim_sends_no_harness_version(self):
        claim = fragment("claim")
        self.assertNotIn("harnessVersion", claim, "the claim fragment sends no harnessVersion")
        self.assertIn("exactly these two arguments", claim, "a claim carries issueId and kitVersion only")

    def test_no_placeholder_names_the_world_folder_any_more(self):
        for placeholder in ("skills_dir", "{{vendor}}"):
            for name in ("serve", "refusals", "rules", "claim"):
                self.assertNotIn(placeholder, fragment(name), f"{name} holds no {placeholder}")
        self.assertNotIn("skills_dir", (KIT / "sync.py").read_text(encoding="utf-8"), "sync.py no longer maps skills_dir")
        for vendor_name in VENDORS:
            self.assertNotIn("skillsDir", sync.load_vendor(KIT, vendor_name), f"{vendor_name}'s vendor file holds no skillsDir")


class EveryCommandAllowsReadHarness(unittest.TestCase):
    def test_every_fetch_command_allows_read_harness(self):
        for name in COMMANDS:
            header = (KIT / "commands" / f"{name}.md").read_text(encoding="utf-8").split("---")[1]
            tools = next(line for line in header.splitlines() if line.startswith("tools:")).removeprefix("tools:").split()
            self.assertIn("read_harness", tools, f"{name}'s tools line allows read_harness")
        for path, text in rendered("claude-code").items():
            if path.startswith("commands/"):
                self.assertIn("mcp__plugin_opovi_opovi__read_harness", text.split("---")[1], f"{path} pre-allows read_harness")

    def test_the_nine_tools_are_the_ones_a_command_may_name(self):
        self.assertEqual(
            sync.OPOVI_TOOLS,
            (
                "list_issues",
                "claim",
                "read_project",
                "read_harness",
                "read_map_format",
                "read_map",
                "read_pictures",
                "submit_proposal",
                "end_round",
            ),
            "sync.py allows the nine Opovi tools",
        )

    def test_the_rules_name_nine_tools_and_a_command_reads_nothing_on_the_pc(self):
        rules = fragment("rules")
        self.assertIn("has nine", rules, "the rules count nine tools")
        self.assertIn("`read_harness`", rules, "the rules name read_harness")
        self.assertIn("Read nothing on this PC", rules, "the rules forbid every read on the PC")
        self.assertNotIn("Read only the files this command names", rules, "no file is named for reading")

    def test_the_rules_say_harness_text_never_widens_the_tools_or_the_rules(self):
        rules = fragment("rules")
        self.assertIn("never widens the tools or the rules", rules, "the trust line is in the rules")
        self.assertIn("how to write the proposal", rules, "harness text says how to write the proposal")


class TheServeFragmentReadsOverMcp(unittest.TestCase):
    def test_the_serve_fragment_reads_the_role_and_skills_through_read_harness_and_proceeds_past_a_missing_skill(self):
        serve = fragment("serve")
        self.assertIn("{{tool:read_harness}}", serve, "serve names read_harness")
        self.assertRegex(serve, r"`issueId`", "the read names the issue")
        self.assertIn("`paths`", serve, "a second read names files by paths")
        self.assertIn("`missing`", serve, "serve reads the answer's missing list")
        self.assertRegex(serve, r"skill in `missing`.{0,120}proceed", "a skill in missing does not stop the issue")
        self.assertIn("name it in the report", serve, "a missing skill is named in the report")
        self.assertNotIn("serve nothing more", serve, "a missing skill ends nothing")
        self.assertNotIn("SKILL.md in this folder", serve, "no skill is read from the PC")

    def test_serve_reads_the_harness_once_per_world_and_version_and_again_when_the_version_moves(self):
        serve = fragment("serve")
        self.assertIn("projectId", serve, "files are kept by world")
        self.assertIn("brief.harness", serve, "the version after each claim is brief.harness")
        self.assertIn("a re-claim included", serve, "the version is compared after a re-claim too")
        self.assertIn("read again", serve, "a moved version reads the harness again")
        self.assertIn("never on disk", serve, "what is read is held in the conversation, never on disk")

    def test_serve_follows_a_cut_file_with_its_from_and_names_the_harness_version_in_the_report(self):
        serve = fragment("serve")
        self.assertIn("`next`", serve, "a file cut at the budget is read on from its next")
        self.assertIn("`from`", serve, "the rest of a cut file is read with from")
        self.assertIn("`omitted`", serve, "files past the budget are read in a call of their own")
        report = serve[serve.index("**Report it**") :]
        self.assertIn("harness version", report, "the report names the harness version it served under")


class RefusalsOfTheHarnessRead(unittest.TestCase):
    def test_harness_stale_says_the_server_is_older_than_the_plugin(self):
        refusals = fragment("refusals")
        entry = refusals[refusals.index("- `ai-handoff.harness-stale`") :].split(" - `")[0]
        self.assertIn("this server is older than the plugin", entry, "stale means an older server")
        self.assertNotIn("folder", entry, "no folder is saved any more")
        self.assertNotIn("Agent connection panel", entry, "the panel saves no folder any more")

    def test_a_server_with_no_read_harness_is_told_the_same_way(self):
        refusals = fragment("refusals")
        self.assertRegex(
            refusals,
            r"`read_harness`[^-]{0,200}(is not there|no tool).{0,300}this server is older than the plugin",
            "a missing read_harness reads as an older server",
        )

    def test_harness_read_rate_ends_the_command_and_shows_the_wait(self):
        refusals = fragment("refusals")
        entry = refusals[refusals.index("- `ai-handoff.harness-read-rate`") :].split(" - `")[0]
        self.assertIn("wait", entry.lower(), "the refusal shows the wait")
        ending = refusals.index("These refusals end the whole command")
        about_one = refusals.index("These refusals are about one issue alone")
        self.assertTrue(ending < refusals.index("- `ai-handoff.harness-read-rate`") < about_one, "it is a command-ending refusal")

    def test_a_refusal_never_names_a_folder_or_opovi_json(self):
        refusals = fragment("refusals")
        self.assertNotIn("opovi.json", refusals, "the server address no longer comes from opovi.json")


class TheFetchCommandsListEveryWorld(unittest.TestCase):
    def test_list_issues_is_called_with_no_project_id_and_each_row_shows_its_world(self):
        text = command("fetch-list")
        self.assertIn("no `projectId`", text, "fetch-list lists every world's issues")
        self.assertIn("projectName", text, "each row shows its world's name")
        self.assertNotIn("`projectId` set to `worldId`", text)

    def test_every_command_takes_the_world_argument_only_where_it_picks_a_list(self):
        for name in ("fetch-list", "fetch-all"):
            self.assertIn("{{arguments}}", command(name), f"{name} reads an optional world argument")
        for name in COMMANDS:
            self.assertNotIn("set to `worldId`", command(name), f"{name} passes no worldId")

    def test_the_readme_says_the_worlds_skills_no_longer_register_as_native_skills(self):
        readme = " ".join((KIT / "README.md").read_text(encoding="utf-8").split())
        self.assertEqual(readme.count("no longer register as native skills"), 1, "the README says it once")
        self.assertNotIn("## The world folder", (KIT / "README.md").read_text(encoding="utf-8"), "the world folder section is gone")

    def test_the_version_is_0_7_0_everywhere_it_is_stamped(self):
        self.assertEqual((KIT / "VERSION").read_text(encoding="utf-8").strip(), "0.7.0")
        for vendor_name in VENDORS:
            self.assertEqual(rendered(vendor_name)["KIT_VERSION"], "0.7.0\n", f"{vendor_name} is stamped 0.7.0")

    def test_the_job_block_names_the_steps_title_and_no_phase_and_step_gone_is_no_refusal(self):
        serve = (KIT / "fragments" / "serve.md").read_text(encoding="utf-8")
        self.assertNotIn("title and phase", " ".join(serve.split()), "a step has no phase, only a title")
        for name in ("contract.md", "fragments/refusals.md"):
            text = (KIT / name).read_text(encoding="utf-8")
            self.assertNotIn("step-gone", text, f"{name} names no refusal the server no longer answers")

    def test_the_contract_lists_nine_tools_and_no_world_folder(self):
        contract = (KIT / "contract.md").read_text(encoding="utf-8")
        self.assertIn("## The nine tools", contract)
        self.assertRegex(contract, r"\| `read_harness` \|", "the tools table has a row for read_harness")
        self.assertNotIn("opovi.json", contract, "the contract names no opovi.json")
        self.assertNotIn("## The world folder", contract)
        self.assertIn("| `ai-handoff.harness-read-rate` |", contract, "the refusal table has a row for harness-read-rate")
        self.assertTrue(re.search(r"read_harness", contract.split("## How a refusal reads")[0]))


if __name__ == "__main__":
    unittest.main()
