# opovi-agent-kit

The shared source of the Opovi agent plugins. Each plugin repository holds a copy of what this kit makes, because an
installed plugin must stand alone: Claude Code, Codex and Antigravity install a plugin's own folder and nothing beside
it.

Status: built for Claude Code, Codex and Antigravity (`vendors/claude-code.json`, `vendors/codex.json`,
`vendors/antigravity.json`), at the version `VERSION` names. Not yet tried against a live Opovi server.

| Repository | Holds |
|---|---|
| https://github.com/Riztazz/opovi-plugin-shared | this kit |
| https://github.com/Riztazz/opovi-claude | the Claude Code plugin |
| https://github.com/Riztazz/opovi-codex | the Codex plugin |
| https://github.com/Riztazz/opovi-antigravity | the Antigravity plugin |

Each vendor file names its GitHub repository (`Riztazz/opovi-claude`, `Riztazz/opovi-codex`, `Riztazz/opovi-antigravity`),
and a local, git-ignored `plugins.local.json` maps each vendor to where its clone lives on this PC.

## What the plugins do

A person sends AI issues from their Opovi world, then types a fetch command in their own agent. The agent serves
that person's open issues and ends its turn. Nothing waits and nothing wakes, so nothing spends tokens while idle.

| Command | What the agent does |
|---|---|
| `fetch-list [world]` | Shows the person's open issues of every world, or of the one world named, numbered oldest first, with world, id, label, when sent and size. Serves none. |
| `fetch-single <id or number>` | Serves the one issue named by id or by its number in the last list. With none, the oldest open one of any world. |
| `fetch-all [world]` | Serves every open issue of every world, or of the one world named, oldest first, each with the proposals it needs, then ends the turn. |

No command reads a file on the person's PC. After each claim a command reads the world's role and skills from the
server with `read_harness`, once for each world and harness version, and keeps them in the conversation, never on disk.
A world's skills therefore no longer register as native skills in a folder: the agent reads them as the world's text
and never as its own skills. When the server is older than the plugin, `ai-handoff.harness-stale` tells the person to
update it and nothing is claimed.

## What the kit holds

```
commands/<name>.md          one procedure per command, the same words for every vendor
fragments/<name>.md         the parts several commands share: rules, claim, serve, refusals
contract.md                 the endpoint, the ten MCP tools, the sign-in header and every refusal a command handles
vendors/<vendor>.json       how one vendor names a command, a tool and an argument, and its GitHub repository
plugins.local.json          git-ignored map of vendor to local clone path (absolute or kit-relative)
sync.py                     writes the kit into each vendor's clone, checking its git origin URL
tests/test_sync.py          the tests of sync.py
VERSION                     the kit's version, stamped into each plugin as KIT_VERSION and sent to claim as kitVersion
```

## A command's source

A command file starts with a header and holds placeholders that `sync.py` fills in for each vendor:

```
---
description: Serve one open Opovi issue, ...
argument-hint: [id or number]
tools: list_issues claim read_project read_harness submit_proposal
---
The person typed this after the command: `{{arguments}}`
{{include:rules}}
Call {{tool:claim}} with ...
```

| Placeholder | Becomes |
|---|---|
| `{{include:<fragment>}}` | the text of `fragments/<fragment>.md`, placeholders filled |
| `{{tool:<tool>}}` | the vendor's name of that Opovi tool (`toolMention`). Only a tool the header's `tools` line names |
| `{{command:<command>}}` | how the person types that command (`commandName`) |
| `{{arguments}}` | the vendor's argument form (`arguments`) |
| `{{agent}}` | the vendor's display name |
| `{{configure}}`, `{{update}}` | the vendor's words for setting a new token and updating the plugin |
| `{{kit_version}}` | `VERSION` |

The header's `tools` line may name only the ten Opovi tools, and it is what the vendor pre-allows (`toolGrant`).
`sync.py` refuses an unknown placeholder, a tool outside the ten, a tool the `tools` line leaves out, a missing
fragment and an include cycle.

## A vendor file

`vendors/<vendor>.json` holds `vendor` (its name), `agent` (its display name), `repository` (the GitHub
repository as `owner/name`), `commandFile` and
`commandName` (with `{name}`), `toolMention` and `toolGrant` (with `{tool}`), `toolSeparator`, `arguments`,
`configure`, `update`, `frontmatter` (the header each command file gets: `key`, a `value` with `{description}`,
`{argument-hint}` or `{tools}`, and `quoted`; an entry whose field a command lacks is left out), `versionFile`, and
`manifest` (the plugin manifest whose `versionKey` takes `VERSION`; the manifest itself is the plugin's own file).

A new vendor is one vendor file and its plugin repository beside this one. No procedure is copied by hand.

### How a person sets the token, per vendor

`configure` is the words a refusal gives for a new token, so each one is a way that was tried. The plugin's README
holds the full steps and says which were run and which only read (checked 2026-11-26).

| Vendor | Steps | Checked |
|---|---|---|
| Claude Code | The desktop app: the plugin page, the Opovi plugin, its Settings tab. A terminal: `echo '{"token":"<new token>"}' \| claude plugin configure opovi@opovi --values-stdin`. A first install in one line: `claude plugin install opovi@opovi --config token=...`, with `--config server_url=...` added for a self-hosted install. Then start Claude Code again. Not `/plugin configure opovi@opovi`: it did not open the settings in the desktop app | The two terminal lines run in `claude` 2.1.332 against a throwaway `CLAUDE_CONFIG_DIR`. The desktop app's page is the lead's report, not run |
| Codex | `OPOVI_TOKEN` in the environment and `[mcp_servers.opovi]` in `~/.codex/config.toml` | Read from the plugin's README, not run |
| Antigravity | Customizations, Installed, the plugin's setup dialog. `agy plugin` has no configure command (`agy` 1.5.16 `plugin --help`) | Not run |

### The server address, per vendor

Every plugin defaults to the hosted install, `https://opovi.app`, and keeps the address a setting, so a self-hosted
install stays one change away. Each vendor's config format holds a default its own way. These are each plugin's own
files, which `sync.py` does not write, and `tests/test_hosted_default.py` holds them to `https://opovi.app`.

| Vendor | What its format offers | What the plugin holds |
|---|---|---|
| Claude Code | `userConfig.<key>.default`: the value used when the person gives none (plugins reference). A `required` option with a default still counts as "not set" at install (`claude` 2.1.332, run) | `server_url` with `"default": "https://opovi.app"` and no `required`. `.mcp.json` reads `${user_config.server_url}`, which `claude mcp get` showed as `https://opovi.app/...` with nothing set (run 2026-12-03) |
| Codex | A plugin has no settings. The server is a `[mcp_servers.opovi]` table the person copies into `~/.codex/config.toml` | `config.toml.example` gives `url = "https://opovi.app/api/plugins/ai-handoff/mcp"`; the README shows the line to change for a self-hosted install |
| Antigravity | `variables` entries take `name`, `title`, `description` and `link`, and no default (build-plugins docs). `agy plugin validate --strict` does not check a variable's keys, so it cannot say more | `OPOVI_SERVER_URL` stays a variable the setup dialog asks for, and its description names `https://opovi.app` as the value for the hosted install |

## Running it

From this folder, with Python 3.10 or later and nothing else installed:

```
py -3 sync.py                     write every vendor's plugin
py -3 sync.py --check             write nothing; exit 1 when a plugin differs from what the kit makes
py -3 sync.py --vendor claude-code
py -3 sync.py --plugin claude-code=/path/to/clone
py -3 -B -m unittest discover -s tests -v
```

`sync.py` finds each vendor's clone in `plugins.local.json` (`{ "<vendor>": "<path>" }`). When a vendor has no entry,
an interactive run asks once (offering a sibling folder named like the repository as its default) and saves the answer;
`--check` and non-terminal runs ask nothing, exit 2, and print the line to add. Every run checks each folder's git
`origin` URL against the vendor's `repository` field and refuses a mismatch with exit 2. Use `--plugin <vendor>=<path>`
to override one vendor for a single run without saving.

`sync.py` writes LF only and leaves a command file the kit no longer makes in place, naming it as stale, for a person
to remove. Exit codes: 0 done or clean, 1 drift or a stale file, 2 a kit or setup error such as a missing or mismatched
plugin repository.

## The contract with the server

`contract.md` holds it whole. In short:

- **Ten tools, all on the server:** `list_issues`, `claim`, `read_project`, `read_harness`, `read_map_format`,
  `read_map`, `read_pictures`, `submit_proposal`, `end_round`, `stop`, at `<server>/api/plugins/ai-handoff/mcp`. A
  plugin allows these ten and no other.
  None of them can touch the PC.
- **Sign-in:** `Authorization: Bearer <agent token>` on every MCP call. The person makes one token per agent in
  Opovi, under Settings, You, Agent connection. OAuth replaces the pasted token later.
- **Own issues only.** A token reads and serves only its own person's issues.
- **The harness.** `claim` takes no `harnessVersion` and stamps the version in use. `read_harness` answers the role
  and skills of that version, and `brief.harness` after each claim says whether a command holds them already. A
  token reads the harness a limited number of times a minute: `ai-handoff.harness-read-rate` shows the wait and ends the
  command. A server older than the plugin answers `ai-handoff.harness-stale`, and the command tells the person to
  update it.
- **The plugin check.** `claim` takes `kitVersion`, and the server refuses a plugin under its floor with
  `ai-handoff.kit-outdated`, whose text names the repository to update from. A call with no `kitVersion`, or a string
  that is not a version number, is refused `ai-handoff.kit-missing`, and the command sends its version once and a second refusal ends it.
- **A refusal is text.** The agent reads `<code>: <message> <fix>` and no details object, so every link a command
  shows is in that text.

## Releasing a version

The four repositories share one version, `VERSION` here, and each release is a tag `v<version>` in all four. Opovi's
server tells a person once per version that a newer plugin is out, so a change that reaches no plugin's files needs no
release.

1. Change the kit, run `py -3 sync.py` (using `plugins.local.json` to reach each clone), then `py -3 sync.py --check` and the tests. Both clean.
2. Raise `VERSION` (semver, below 1.0): the patch for wording an agent reads, the minor for a change in what a command
   sends or reads, a new field or tool among them. Run `py -3 sync.py` again: it writes `KIT_VERSION` and each
   manifest's version.
3. Commit in each of the four repositories, one commit per change, a short subject and no body.
4. Tag `v<version>` in all four and push the commits and the tag: `git push origin main --tags`.
5. In Opovi, in the same wave: `DEFAULT_KIT_CONFIG.latest` in `packages/plugins/ai-handoff/src/policy/inbox-policy.ts`
   moves to the new version, and so does `KIT_VERSION` in `tools/capture/catalog.ts`. A host announces the release once
   it runs an image built with it. `<STUDIO_DATA>/plugins/ai-handoff/opovi-kit.json` is an override nothing writes: a
   host that holds one moves its `latest` by hand, and the server reads it again within 5 s, with no restart. A release
   an older plugin cannot work with also moves
   `KIT_VERSION_FLOOR`, which refuses the older plugins with `ai-handoff.kit-outdated`.

## Rules

- The kit and the plugins hold no secret and no part of the Opovi server.
- No hook and no script in any plugin. A command is instructions to the agent and nothing else.
- A command reads and changes nothing on the PC: it reads the harness over MCP and sends the proposals each issue
  needs, then ends the issue's turn with `end_round`.
- A change to a command's procedure lands here first, then `sync.py` copies it into every plugin.
