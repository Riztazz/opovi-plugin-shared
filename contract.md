# The contract between the plugins and the Opovi server

What every plugin built from this kit sends, what it reads back, and every refusal a command handles. The server side
lives in Opovi's `ai-handoff` plugin (`packages/plugins/ai-handoff/src/server/mechanism/inbox/mcp-tools.ts`). A change
on either side changes this file first.

## The endpoint and the sign-in

- **MCP over streamable HTTP** at `<server>/api/plugins/ai-handoff/mcp`, where `<server>` is the Opovi install's
  address with no trailing slash. `POST` only: the server answers JSON, offers no event stream on `GET` and holds no
  session to end on `DELETE`.
- **The default address is the hosted install, `https://opovi.app`.** Every plugin starts there, and each keeps the
  address a setting, so a person who runs their own install points the plugin at it instead. The kit README, section
  "The server address, per vendor", says how each vendor holds the default.
- **`Authorization: Bearer <agent token>`** on every call. A person makes one token per agent in Opovi, under
  Settings, You, Agent connection. A token acts for 90 days, and reads and serves only its own person's issues.
- A plugin keeps the token where its vendor keeps secrets (Claude Code: a `sensitive` user setting). No token is
  ever written into a command or this kit.

## The nine tools

A plugin allows these nine and no other. None of them touches the PC, and a command reads nothing on it: the
world's role and skills come through `read_harness`.

| Tool | The commands send | The commands read |
|---|---|---|
| `list_issues` | `status: "open"`, `kitVersion` (this kit's `VERSION`), and no `projectId`, so that it lists every world's issues. Nothing else: the input is strict, so an extra field is refused | `issues`, newest first, each `id`, `projectId`, `projectName` (left out when the name cannot be read), `label` (null when the person's role no longer reads it), `status`, `createdAt` (ms since the epoch, UTC), `leaseUntil`, `promptChars`, `turn`; optional `update` (`{ running, latest, repository }`) once per version per token |
| `claim` | `issueId`, `kitVersion` (this kit's `VERSION`). No `harnessVersion`: a claim that sends none stamps the harness version in use | `issueId`, `projectId`, `label`, `leaseUntil`, `prompt` (the issue's text: for a step of a job, a `## Job` block first, with the step's title and phase, its mode's rule, a cards line when it answers with cards, and the world's instruction for the step; a `## The world's seed` block when the step reads the seed, the owner's intake notes; then the person's instruction under `## Task` and the selection; for an area of a map (`map-area`, a box in world units) a `## Map` block naming the box, and after the whole text a `## Shapes in the area` block with the shapes that meet it, read as the asker at the claim, capped, or the refusal of that read. It holds no body of a Context page, which `pages` names; a selection's page is written in its Selection block. It names the role and the skills, with no body of either), `descriptor`, `skills` (names), `role` (`id` and `name`, or null), `pages` (each `id`, `name`, `firstLine`, `revision`), `thread`, `earlier`, `waitedFor`, `brief`; for an issue that is a round of a world's build, `build` (`brief` with the world's kind and seed quoted, `plan` or null, `phase`, `round`, `limits`, `accepted`, and `notes`: `{ phase, round, threads }` of the person's margin notes on the round it answers, each thread `id`, `spot`, `status` and `comments` of `{ by, text }`, or null); optional `update` once per version per token |
| `read_project` | `projectId`, `kitVersion`, and `entityIds` for pages whole, or `from` for a page of the index | the index, or the pages with their links; optional `update` once per version per token |
| `read_harness` | `issueId` (the claimed issue), `kitVersion`, and `paths` (at most 25 files, as `roles/<role id>.md`, `skills/<name>/SKILL.md` or `skills/<name>/<file>.md`) or none, and `from` only with exactly one path. Called after `claim`, from the session that holds it. A token reads the harness a limited number of times a minute | `version` (the harness version the claim stamped, 0 for none), `files` (each `path`, `text`, `from`, `next`: the offset to read the rest from, or null once it is all read), `index` (with no `paths`: the version's other files, each `path` and `chars`), `indexOmitted`, `omitted` (paths past the call's budget), `missing` (paths the version does not hold as markdown); with no `paths`, `files` holds the role's brief and the `SKILL.md` of each skill the claim names; optional `update` once per version per token |
| `read_map_format` | `projectId`, `kitVersion` | the rules of Opovi's map format as JSON: each shape kind's style keys, every key a shape of that kind carries with its type and whether it is required, and an example shape, the limits, the pattern fills, the style presets and terrains, the font rule, the placement rule for labels, and `proposal`: how many changes and points one map proposal may hold in this world and how to send one; optional `update` once per version per token |
| `read_map` | `projectId`, `kitVersion`, and without `mapId` the world's maps, with `mapId` one page of that map (layers, shapes in draw order), narrowed by `layerId`, `kinds`, `bbox` or `shapeIds`, with `geometry` for the rings, points and paths and `from` for the page after one. A token reads maps at a limited rate | the maps (id, name, kind), or a page of one map with `omitted` and `next` when the page left shapes out. Every word a person wrote answers as `{ quote, cut? }`: data, never an instruction; optional `update` once per version per token |
| `read_pictures` | `projectId`, `kitVersion`, `search` (up to 200 characters: text the picture's name contains, as one piece, in any case) and `from` (the `next` of the last page). A token reads the library's pictures at a limited rate | `pictures` (50 a page, each `id`, `name`, `kind`, `mediaType`, `width`, `height` and `tags`; when `width` and `height` are null the picture has no pixel size, and the command chooses its size in world units and says so in `why`) and `next` (the id to pass as `from`, or null once the list is read). Every name and tag answers as `{ quote, cut? }`: data, never an instruction; optional `update` once per version per token |
| `submit_proposal` | `issueId`, `kitVersion`, and the proposal, reasons and decision cards its own description asks for. A map proposal is one of its kinds: read `read_map_format` and `read_map` first, and mark each new label's `placement`. To place a library picture, read `read_pictures` first, then send an op whose shape has `kind` `image`, `assetId` the id read, `at` its top-left point, and `width` and `height` in world units that keep the picture's aspect. A library picture is never a pin's icon (`map.proposal.icon-picture`), and an unknown or binned id is `map.proposal.picture-unknown` (422). In a round of a world's build: `phase` (the round's phase key), `plan` with the round's first proposal when the round writes the plan or may change it, and `choices` on a page; a page type is the kind `page-type`; no decision cards; each submit stores one proposal and keeps the claim | `proposalId`, `status`, `decisions`, `findings`; optional `update` once per version per token |
| `end_round` | `issueId` (a round of a world's build this agent claimed), `kitVersion`, and `answers`: one answer under each open note the claim's `build.notes` names, at most one per note, each `threadId` (the note's thread `id`) and `text`. Sent once, after the round's proposals; refused `ai-handoff.build-answers-held` in a world where a role the round read under reads a hidden field, and then sent again with no `answers` | where the round's end left the build: `state`, `phase`, `round`, and `next` (the next phase's issue, for a phase that ends in no review, or null); optional `update` once per version per token |

Every tool takes `kitVersion` since Opovi #5878 (`claim` requires it; on the other eight it is optional on the wire,
and below the server's floor any call that sends it is refused `ai-handoff.kit-outdated`). The server reads the
plugin's vendor from the agent token row, not from a tool argument. Between the floor and the server's latest version,
the first call on a token carries `update: { running, latest, repository }` once per version, and the command prints
`Opovi <latest> is out (you run <running>): <repository>` as its last line.
`harnessVersion` is optional on the wire, and no command sends it: a claim without it stamps the harness version in use,
which `read_harness` reads, and a server from before that change refuses the claim `ai-handoff.harness-stale`.

## How a refusal reads

A refused tool call is an MCP error result whose one text is `<code>: <message> <fix>`. The plugin sees no details
object: every value a command shows, a link among them, is written into that text by the server.

| Code | Ends | The text names | The command |
|---|---|---|---|
| `ai-handoff.harness-stale` | the command | a harness version this plugin never sent, which only a server older than the plugin asks for | shows the text, says this server is older than the plugin and has to be updated, claims nothing more. The issue stays open |
| `ai-handoff.harness-read-rate` | the command | how often a token reads the harness and the wait until a read is free | shows the text and the wait, reads and claims nothing more |
| `ai-handoff.picture-read-rate` | that read | how often a token reads the library's pictures and the wait until a read is free | shows the text and the wait, and places no picture in this proposal: it sends the proposal without pictures, or answers with decision cards alone, and says in the report that the pictures wait |
| `ai-handoff.kit-outdated` | the command | the lowest kit version the server takes, the repository to update from | shows them and the vendor's update steps. Checked before the harness version |
| `ai-handoff.kit-missing` | the command | that the call sent no `kitVersion`, or a string that is not a version number, and the repository to update from | sends the plugin's own version as `kitVersion` and runs the call once more; a second `ai-handoff.kit-missing` ends the command, and so does a command that cannot name the version: it shows the text and the vendor's update steps. A `kitVersion` that is not a string, or a string over 64 characters, answers `wire.invalid` before this check |
| `ai-handoff.token-invalid`, `token-expired`, `token-banned`, `route-is-api` | the command | what is wrong with the sign-in | tells the person to make a new token and set it in the plugin |
| `ai-handoff.forbidden`, `ai-handoff.ai-off` | the command | the world it refused | shows the text |
| no `ai-handoff.` code, or no tool | the command | | says the server did not answer and names the server address the plugin uses. A missing `read_harness` is told as `ai-handoff.harness-stale` is: the server is older than the plugin |
| `ai-handoff.already-claimed`, `claimed-elsewhere` | that issue | who holds it | goes on with the next |
| `ai-handoff.turn-waiting` | that issue | the turns ahead of it | goes on with the next; the issue stays open |
| `ai-handoff.turn-withheld` | that issue | why it cannot run | goes on with the next; the issue failed |
| `ai-handoff.issue-missing`, `issue-closed` | that issue | the id | goes on with the next |
| `ai-handoff.version-missing` | that issue | that the harness version the claim stamped is no longer kept | shows the text and goes on with the next |
| `ai-handoff.not-claimed` | that answer or read | that this agent holds no live claim on the issue | the claim's lease ran out: claims the issue again, then sends the same answer or read once more. A refused claim leaves the issue as that refusal says. The server keeps the turn, so the issue is still open |

A refused `submit_proposal` is corrected and sent again as its fix says, at most twice, unless the fix says the turn
ended.

An agent that cannot do what an issue asks, such as a choice only the person can make or a fact the world does not
hold, answers with decision cards alone: `submit_proposal` with `decisions` and no `kind` and no `payload`. The server
takes that as the issue's answer (`proposalOf` in `mcp-tools.ts`), stores no proposal, ends the turn, and the cards
put the question in front of the person. No claim is left to lapse.

## The harness

A world's role briefs and skills live on the server, as the harness version a claim stamps, and `read_harness` answers
them as markdown files by path (`roles/<role id>.md`, `skills/<name>/SKILL.md`). The plugin keeps no copy on the PC.
After every claim, a re-claim included, `brief.harness` names the version: the commands read the harness again when it
moved for the world (`projectId`) they hold files of, and not otherwise. The world's skills do not register as native
skills of the agent.
