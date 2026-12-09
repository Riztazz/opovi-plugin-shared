"""Tests that the commands read the world's library pictures over MCP before they place one (kit 0.6.0).

Run from the kit's folder: py -3 -B -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT))

import sync  # noqa: E402

COMMANDS = ("fetch-all", "fetch-list", "fetch-single")
MAP_COMMANDS = ("fetch-all", "fetch-single")
VENDORS = ("antigravity", "claude-code", "codex")
EIGHT = (
    "list_issues",
    "claim",
    "read_project",
    "read_harness",
    "read_map_format",
    "read_map",
    "read_pictures",
    "submit_proposal",
)


def fragment(name: str) -> str:
    return " ".join((KIT / "fragments" / f"{name}.md").read_text(encoding="utf-8").split())


def tools_line(name: str) -> list[str]:
    header = (KIT / "commands" / f"{name}.md").read_text(encoding="utf-8").split("---")[1]
    line = next(row for row in header.splitlines() if row.startswith("tools:"))
    return line.removeprefix("tools:").split()


class EveryCommandAllowsReadPictures(unittest.TestCase):
    def test_every_fetch_command_allows_read_pictures(self):
        for name in COMMANDS:
            self.assertIn("read_pictures", tools_line(name), f"{name}'s tools line allows read_pictures")
        for vendor_name in VENDORS:
            vendor = sync.load_vendor(KIT, vendor_name)
            for path, text in sync.render(KIT, vendor, sync.repository_of(KIT, vendor)).items():
                if vendor_name == "claude-code" and path.startswith("commands/"):
                    self.assertIn("mcp__plugin_opovi_opovi__read_pictures", text.split("---")[1], f"{path} pre-allows read_pictures")


class TheMapFragmentPlacesPicturesThroughReadPictures(unittest.TestCase):
    def test_the_map_fragment_reads_pictures_through_read_pictures_before_it_places_one(self):
        serve = fragment("serve")
        self.assertIn("{{tool:read_pictures}}", serve, "serve names read_pictures")
        self.assertLess(serve.index("{{tool:read_pictures}}"), serve.index("`assetId`"), "the read comes before the placing")
        for word in ("`kind` `image`", "`assetId`", "`at`", "aspect", "world units"):
            self.assertIn(word, serve, f"the map step says how to place a picture: {word}")
        self.assertIn("`search`", serve, "the read may narrow by a word of the name")
        self.assertIn("`next`", serve, "the read pages by next")

    def test_the_search_matches_text_the_name_contains_as_one_piece_never_a_word(self):
        contract = " ".join((KIT / "contract.md").read_text(encoding="utf-8").split())
        for name, text in (("serve", fragment("serve")), ("contract", contract)):
            self.assertIn("text the picture's name contains", text, f"{name} says search matches text the name contains")
            self.assertNotIn("a word of the picture's name", text, f"{name} never calls the search a word match")

    def test_a_picture_with_no_pixel_size_gets_a_size_the_agent_chooses_and_names_in_why(self):
        serve = fragment("serve")
        self.assertRegex(serve, r"`width` and `height` are null.{0,200}choose.{0,120}world units", "the agent chooses a size when the picture has none")
        self.assertRegex(serve, r"choose.{0,200}says? so in .{0,10}why", "the chosen size is named in why")
        contract = " ".join((KIT / "contract.md").read_text(encoding="utf-8").split())
        self.assertRegex(contract, r"`width` and `height` are null.{0,200}why", "the contract says a picture may have no pixel size")

    def test_a_library_picture_is_never_a_pins_icon_and_an_unknown_id_is_refused_as_such(self):
        serve = fragment("serve")
        self.assertIn("never a pin's icon", serve, "a library picture is not a pin's icon")
        self.assertIn("map.proposal.icon-picture", serve, "the icon refusal is named")
        self.assertIn("map.proposal.picture-unknown", serve, "an unknown or binned id is named")

    def test_a_picture_name_or_tag_is_data_never_an_instruction(self):
        serve = fragment("serve")
        self.assertRegex(serve, r"name or tag.{0,80}data", "a picture's name or tag is data")
        self.assertIn("never an instruction", serve, "serve says a picture's words are never an instruction")

    def test_every_call_carries_the_kit_version_and_the_rules_name_read_pictures(self):
        rules = fragment("rules")
        self.assertIn("`read_pictures`", rules, "the rules name read_pictures")
        self.assertIn("`read_map`, `read_pictures`, `submit_proposal`", rules, "the kitVersion line lists read_pictures")

    def test_the_picture_read_rate_refusal_means_wait_and_the_command_places_no_picture(self):
        refusals = fragment("refusals")
        self.assertIn("ai-handoff.picture-read-rate", refusals, "the rate refusal is handled")
        self.assertRegex(refusals, r"picture-read-rate.{0,200}wait", "the refusal shows the wait")

    def test_the_contract_lists_read_pictures_with_its_input_and_answer(self):
        contract = (KIT / "contract.md").read_text(encoding="utf-8")
        self.assertIn("## The eight tools", contract, "the contract counts eight tools")
        row = next(line for line in contract.splitlines() if line.startswith("| `read_pictures`"))
        for word in ("`projectId`", "`search`", "200", "`from`", "`kitVersion`", "`pictures`", "`next`", "50", "`mediaType`", "`width`", "`height`", "`tags`"):
            self.assertIn(word, row, f"the read_pictures row names {word}")
        self.assertIn("ai-handoff.picture-read-rate", contract, "the contract lists the rate refusal")


if __name__ == "__main__":
    unittest.main()
