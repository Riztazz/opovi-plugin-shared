---
description: Serve every open Opovi issue of every world, or of one world named, oldest first, each with the proposals it needs
argument-hint: [world name or id]
tools: list_issues claim read_project read_harness read_map_format read_map read_pictures submit_proposal end_round stop
---
# Opovi: serve every open issue

Serve every open issue, oldest first: send each proposal an issue needs, end that issue's turn with
{{tool:end_round}}, then go on to the next. When every issue is served, end your turn.

The person typed this after the command: `{{arguments}}`

{{include:rules}}

## The run

1. Call {{tool:list_issues}} once, with `status` set to `"open"` and `kitVersion` set to `"{{kit_version}}"`, and no
   `projectId`, so that it lists every world's issues. A refusal: follow "When a call is refused". Number the issues
   oldest first, by `createdAt`.
2. **A world typed:** keep the issues of the one world whose `projectName` equals the typed text, ignoring case, or
   whose `projectId` equals it. When none matches, say that no open issue belongs to a world of that name or id, name
   the worlds the list holds, and end the turn. With nothing typed, keep every issue.
   That list is the whole run: an issue sent while it runs waits for the next run.
3. With no open issue, say "No open issues." and end the turn.
4. Take the issues one at a time, in that order. Claim one, serve it, and only then claim the next.
   - A refusal that ends the whole command stops the run there. Claim nothing more.
   - A refusal of that one issue: note its code, and go on with the next issue.
5. At the end, show one table, oldest first: the number, the world (`projectName`), the label, and what came of it
   (the count of proposals sent with each id and status, the refusal's code, or "stopped" with its reason). Name the issues the run did
   not reach when it stopped early. Then end the turn.

{{include:claim}}

{{include:serve}}

{{include:refusals}}
