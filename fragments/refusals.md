## When a call is refused

A refused call answers one line of text: a code such as `ai-handoff.harness-stale:`, then what happened and what to
do. Tell the person both in a sentence or two, and copy every address in it whole, character for character.

These refusals end the whole command. Claim nothing more, and end the turn. When one of them answers a call made after a
claim, and the command still holds that claim, stop the claimed issue first, as the serving steps say, with the
refusal's text as its reason, then end the turn. The sign-in refusals (`ai-handoff.token-invalid`,
`ai-handoff.token-expired`, `ai-handoff.token-banned`, `ai-handoff.route-is-api`), `ai-handoff.forbidden`,
`ai-handoff.kit-outdated` and `ai-handoff.kit-missing` refuse a stop too, so none is sent for them:

- `ai-handoff.harness-stale`: this server is older than the plugin. It asks a claim for the harness version of a local
  copy, and this plugin keeps none, since it reads the harness through `read_harness`. Show the text, and tell the
  person that the Opovi install this plugin points at has to be updated to a version that reads the harness over MCP,
  or that the plugin's server address has to name a newer install. Nothing was claimed, and the issue stays open.
- `ai-handoff.harness-read-rate`: this token has read the harness too often. Show the text with the wait it names, and
  tell the person to run the command again after that wait. Read no more of the harness, and claim nothing more.
- `ai-handoff.kit-outdated`: this plugin is older than the Opovi server takes. Show the lowest version the text names
  and the repository it names, and tell the person to {{update}}.
- `ai-handoff.kit-missing`: the call sent no `kitVersion`, or a string that is not a version number such as `0.3.2`.
  Send this plugin's version as `kitVersion` and run the call once more. A second `ai-handoff.kit-missing` ends the
  command, and so does a command that cannot name that version: show the text and the repository it names, and tell
  the person to {{update}}.
- `ai-handoff.token-invalid`, `ai-handoff.token-expired`, `ai-handoff.token-banned`, `ai-handoff.route-is-api`: the
  agent's sign-in does not work. Show the text, and tell the person to make a new agent token in Opovi, under
  Settings, You, Agent connection, then {{configure}}.
- `ai-handoff.forbidden`, `ai-handoff.ai-off`: the person may not run AI issues in this world, or its AI is off.
  Show the text.
- `read_harness` is not there, or answers with no `ai-handoff.` code: this server is older than the plugin, as for
  `ai-handoff.harness-stale`, and the same words and the same fix apply.
- Any other call that fails with no `ai-handoff.` code, or a tool that is not there: the Opovi server did not answer.
  Say so, name the server address the plugin uses, and tell the person to check that the plugin's server address
  names the same Opovi install: {{configure}}.

These refusals are about one issue alone. The issue is left as the text says, and a command that serves several
goes on with the next one:

- `ai-handoff.already-claimed`, `ai-handoff.claimed-elsewhere`: another agent or session holds it.
- `ai-handoff.turn-waiting`: an earlier turn of its conversation has not ended. It stays open.
- `ai-handoff.turn-withheld`: the issue cannot run any more, and it failed.
- `ai-handoff.issue-missing`, `ai-handoff.issue-closed`: no such issue is open for this person.
- `ai-handoff.turn-answered`: the turn's last claim ran out after it sent proposals, and the turn was answered with
  them. Send nothing more for it.
- `ai-handoff.picture-read-rate`, to a read of the library's pictures: this token has read them too often. Show the
  text with the wait it names, and place no picture in this proposal. Send the proposal without pictures, and say in
  the report that the pictures have to wait for that long.
- `ai-handoff.version-missing`, to a read of the harness: the harness version this claim stamped is no longer kept.
  Show the text. When this command holds the claim of the issue, stop it with the text as its reason, then go on with
  the next issue.
- `ai-handoff.claims-exhausted`, to a claim: the issue was claimed 3 times and no agent finished it, so it failed. Show
  the text, and go on with the next issue.
- `ai-handoff.not-claimed`, to a read of the harness or an answer sent: the claim's lease ran out before the call
  arrived. Claim the issue again, then send the same call once more. A refused claim leaves the issue as that refusal
  says. A refused stop is the exception: show the text, and claim nothing again.

Any other code: show the text, and treat it as a refusal of that one issue.
