---
description: List the person's open Opovi issues of every world, numbered, and serve none
argument-hint: [world name or id]
tools: list_issues read_harness read_pictures
---
# Opovi: list the open issues

Show the person's open issues, numbered, with each one's world, and serve none of them.

The person typed this after the command: `{{arguments}}`

{{include:rules}}

## The list

1. Call {{tool:list_issues}} with `status` set to `"open"` and `kitVersion` set to `"{{kit_version}}"`, and no
   `projectId` and no other argument, so that it lists every world's issues. A refusal: follow "When a call is refused".
2. The answer's `issues` come newest first. Each carries `projectId` and `projectName` (left out when the name cannot be
   read). Number them oldest first: number 1 is the issue that has waited longest, the one with the smallest
   `createdAt`.
3. **A world typed:** keep the issues of the one world whose `projectName` equals the typed text, ignoring case, or
   whose `projectId` equals it. Keep the numbers the whole list gave them. When no issue matches, say that no open
   issue belongs to a world of that name or id, name the worlds the list holds, and end the turn.
4. Show one table, oldest first, with these columns: the number, the world (`projectName`, or the `projectId` when the
   name is left out), the `id` whole, the `label` (write "(closed to your role)" when it is null), when it was sent
   (`createdAt` is milliseconds since 1970-01-01 UTC, written as a UTC date and time) and its size (`promptChars`
   characters).
5. With no open issue, say "No open issues." instead of the table.
6. End with one line: `{{command:fetch-single}} <number or id>` serves one, and `{{command:fetch-all}}` serves them
   all. When `list_issues` carried `update`, print `Opovi <latest> is out (you run <running>): <repository>` after that
   line as the last line. Claim nothing, and end the turn.

{{include:refusals}}
