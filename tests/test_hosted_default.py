"""Tests that every plugin defaults to the hosted Opovi install, https://opovi.app, and keeps a self-hosted address possible.

Each vendor holds the default the way its config format allows: Claude Code as `userConfig.server_url.default`,
Codex as the url of `config.toml.example`, and Antigravity, whose `variables` take no default, in the words of the
address variable's description. The files these tests read are each plugin's own, not written by sync.py.

Run from the kit's folder: py -3 -B -m unittest discover -s tests -v
"""

import json
import re
import sys
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT))

import sync  # noqa: E402

HOSTED = "https://opovi.app"
ENDPOINT = "/api/plugins/ai-handoff/mcp"
# Built from two halves, so this file never holds the address it looks for.
RETIRED_EXAMPLE = "opovi." + "example.com"
ANTIGRAVITY_VARIABLE_FIELDS = {"name", "title", "description", "link"}


def repo_of(vendor_name: str) -> Path:
    return sync.repository_of(KIT, sync.load_vendor(KIT, vendor_name))


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def text_files(root: Path):
    for path in sorted(root.rglob("*")):
        if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
            continue
        try:
            yield path, path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue


class NoRepositoryNamesTheRetiredExampleAddress(unittest.TestCase):
    def test_no_file_of_the_kit_or_of_a_plugin_names_the_example_address(self):
        roots = [KIT] + [repo_of(name) for name in ("claude-code", "codex", "antigravity")]
        for root in roots:
            for path, text in text_files(root):
                self.assertNotIn(RETIRED_EXAMPLE, text, f"{path} names {HOSTED}, not the retired example address")

    def test_the_contract_names_the_hosted_install(self):
        self.assertIn(HOSTED, read(KIT / "contract.md"), "contract.md says which address the plugins default to")


class ClaudeCodeDefaultsToTheHostedInstall(unittest.TestCase):
    def setUp(self):
        self.repo = repo_of("claude-code")
        self.readme = read(self.repo / "README.md")

    def test_the_server_url_setting_defaults_to_the_hosted_install(self):
        manifest = json.loads(read(self.repo / ".claude-plugin" / "plugin.json"))
        option = manifest["userConfig"]["server_url"]
        self.assertEqual(option.get("default"), HOSTED, "server_url defaults to the hosted install")
        self.assertEqual(option["type"], "string", "server_url stays a setting a person can change")
        self.assertNotEqual(option.get("required"), True,
                            "server_url is not required: Claude Code 2.1.332 counts a required option with a default as not set")
        self.assertIn(HOSTED, option["description"], "the settings dialog names the default address")

    def test_the_mcp_url_reads_the_setting_so_a_self_hosted_address_still_reaches_the_server(self):
        server = json.loads(read(self.repo / ".mcp.json"))["mcpServers"]["opovi"]
        self.assertEqual(server["url"], "${user_config.server_url}" + ENDPOINT, "the address comes from server_url, never a fixed host")

    def test_the_readme_installs_with_the_token_alone_and_names_the_default(self):
        self.assertIn("claude plugin install opovi@opovi --config token=<your token>", self.readme,
                      "the install line needs no address for the hosted install")
        self.assertIn(f"`{HOSTED}`", self.readme, "the README names the default address")

    def test_the_readme_says_how_to_point_at_a_self_hosted_install(self):
        self.assertIn("--config server_url=https://<your install>", self.readme, "an install line for a self-hosted address")
        self.assertIn('{"server_url":"https://<your install>"}', self.readme, "a configure line that moves to a self-hosted address")
        self.assertIn(f'{{"server_url":"{HOSTED}"}}', self.readme, "a configure line that moves back to the hosted install")


class CodexPointsAtTheHostedInstall(unittest.TestCase):
    def setUp(self):
        self.repo = repo_of("codex")
        self.readme = read(self.repo / "README.md")

    def test_the_config_example_url_is_the_hosted_installs_endpoint(self):
        example = read(self.repo / "config.toml.example")
        self.assertIn(f'url = "{HOSTED}{ENDPOINT}"', example, "config.toml.example points at the hosted install")

    def test_the_readme_gives_the_same_url_as_the_example(self):
        self.assertIn(f'url = "{HOSTED}{ENDPOINT}"', self.readme, "the README's toml block equals config.toml.example's")
        self.assertNotIn("<your Opovi install>", self.readme, "the README holds no placeholder in place of the default")

    def test_the_readme_says_how_to_point_at_a_self_hosted_install(self):
        self.assertIn(f'url = "https://<your install>{ENDPOINT}"', self.readme, "the README shows the url for a self-hosted install")


class AntigravityNamesTheHostedInstall(unittest.TestCase):
    def setUp(self):
        self.repo = repo_of("antigravity")
        self.readme = read(self.repo / "README.md")
        self.server = json.loads(read(self.repo / "mcp_config.json"))["mcpServers"]["opovi"]

    def address_variable(self) -> dict:
        return next(variable for variable in self.server["variables"] if variable["name"] == "OPOVI_SERVER_URL")

    def test_the_address_variable_tells_the_person_the_hosted_address(self):
        self.assertIn(HOSTED, self.address_variable()["description"], "the setup dialog names the address to paste")

    def test_a_variable_holds_only_the_fields_antigravitys_docs_name(self):
        for variable in self.server["variables"]:
            extra = set(variable) - ANTIGRAVITY_VARIABLE_FIELDS
            self.assertEqual(extra, set(), f"{variable['name']} holds no field the Antigravity docs leave out, a default among them")

    def test_the_server_url_still_reads_the_variable_so_a_self_hosted_address_works(self):
        self.assertEqual(self.server["serverUrl"], "${OPOVI_SERVER_URL}" + ENDPOINT, "the address comes from OPOVI_SERVER_URL")

    def test_the_readme_names_the_hosted_address_and_a_self_hosted_one(self):
        row = next((line for line in self.readme.splitlines() if line.startswith("| `OPOVI_SERVER_URL`")), "")
        self.assertIn(f"`{HOSTED}`", row, "the README's variable table names the hosted address")
        self.assertIn("your own install", row, "the README's variable table says what a self-hosted person pastes")


class EveryReadmeNamesTheDefault(unittest.TestCase):
    def test_each_plugin_readme_names_the_hosted_install(self):
        for name in ("claude-code", "codex", "antigravity"):
            readme = read(repo_of(name) / "README.md")
            self.assertTrue(re.search(re.escape(HOSTED) + r"(?![\w.])", readme), f"the {name} README names {HOSTED}")

    def test_the_kit_readme_names_the_hosted_install(self):
        self.assertIn(HOSTED, read(KIT / "README.md"), "the kit README says which address the plugins default to")


if __name__ == "__main__":
    unittest.main()
