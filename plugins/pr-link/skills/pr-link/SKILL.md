---
name: pr-link
description: The one way to hand the owner a pull-request link — the checks before it (everything committed and pushed, the current develop merged in, the full test run green on the pushed tip), the title and the description in a fixed form (English, 1–3 points «what was wrong → what it is now», no endpoints, no test totals), and the script that builds the GitHub compare link and refuses when a rule is broken. Use ALWAYS before giving a PR link, in every repository and every session — when a branch is finished, when the owner asks «дай ссылку на PR», «скинь PR», "give me the PR link", when a link is given again after new commits, and when briefing a session that will report a finished branch.
---

# Pull-request link

The owner opens the pull request himself from a link I give. The link carries the title and the description, and
he pastes nothing by hand. Every link is built by `build_pr_link.py` in this folder. A link typed or assembled any
other way is a mistake, however small the change.

Why this is a skill and not a remembered rule: a pull request once went out with a long description in the wrong
language, holding endpoints, class names and test totals. The rule was known, and after a context summary the link
was built «by judgement». One skill, called every time, leaves no room for judgement.

## 1. Before the link — all of it, or no link

1. **Everything of the branch is committed and pushed** to the remote the project's rules name.
2. **The branch holds the current `develop`.** `git fetch`, then merge the remote `develop` into the branch: a
   merge, never a rebase, in the session that owns the branch. A merge that changed files or had conflicts gets the
   project's check for hidden conflicts where the project has one, and the merge commit is pushed. `develop` moves
   while a branch waits, so this is done again right before every link, also a repeated one. The script refuses a
   branch that is behind.
3. **The FULL test run of the repository is green on the pushed tip**. The project's own
   instructions name the full run; failures shown to exist on `develop` too are named apart. A targeted run never
   counts. A run older than the tip does not count, with one exception: when nothing but a merge of `develop` without
   conflicts came after it, the build and the tests of the feature are enough, and the reply says so.
4. A link that passes on another session's report: the report names the full run and its totals on that tip. If it
   does not, order the full run first.
5. If the owner asks for the link earlier, answer what is not ready and when it will be, **without the link**.
6. The description never names something that is not in the pushed branch.
7. Where the project has an inspection (`.claude/inspection/records/`), compare the commit of the branch's last stamp
   with the tip. New work that is not a fix came after it → that part was never inspected: hold the sitting on it before
   the link, or, when the owner does not want one, say in the reply which part no inspector has seen.
   Why: 2026-12-29 the live updates of a screen were written two days after the last sitting and merged unseen; a
   missing signal in them was found by the owner by hand, and the inspector, once seated, named it at once.

## 2. The title

One line, in the style of the branch's commits: `type(scope): sentence`, English, at most 90 characters.
Example: `feat(schools): an admin moves a student to another school`.

## 3. The description

- **1 to 3 points**, each one line: `- what was wrong → what it is now.`
- English, short, about what changed for the people who use the product.
- **Never in it:** endpoint paths, class or file names, test totals, the commit hash, «To check», long sections,
  a signature, `Co-Authored-By`, «Generated with», a pointer to a working document that is not in the repository.
- The test totals, what was not checked on a device and anything else the owner must know go into **my reply to
  the owner**, in his language, next to the link. Not into the pull request.

## 4. Build the link

Write the description to a file in the scratchpad, then:

```bash
python3 ~/.claude/skills/pr-link/build_pr_link.py <repository folder> "<title>" <description file>
```

- `--remote-containing <text>` picks the remote whose URL contains the text, for a project whose rules name the
  remote that way (an organisation name, so a fork is never used). The environment variable
  `PR_LINK_REMOTE_CONTAINING` sets the same once for all runs. Without either, the remote is `origin`.
- `--base <branch>` only when the owner said in words that the pull request does not go into `develop`.

The script checks the branch (not `main`/`develop`), the clean tree, the pushed tip, that the current `develop` is
merged in, the title form, the language, the number and the form of the points and the forbidden content, then
prints the link, the title and the description. **«NO LINK» is the answer:** fix what it names and run it again.
Never build the link by hand to get around a refusal, and never give the bare `.../pull/new/<branch>` that
`git push` prints: its base is the repository's default branch.

The pull request itself is opened by the owner. I do not open it.

## 5. The reply to the owner

- The link whole, outside a code block, so it is clickable.
- Under it the same title and description as text, so he sees what goes into the pull request.
- In his language and within his length limit: the totals of the full run, the failures that exist on `develop`
  too, what was not checked on a device.
- Several repositories of one feature: one message, each link under the name of its repository, and the order of
  merging (the backend first).

## 6. After new commits on the branch

A new commit makes the old link's description stale. Run sections 1–5 again and give the link again. If the pull
request is already open, give the new title and description as two code blocks for him to paste.

## 7. Other sessions

Every brief to a session that will finish a branch says: «the PR link is built only by the `pr-link` skill». When a
session hands me a link, I run the script myself on the pushed tip before I pass the link on.
