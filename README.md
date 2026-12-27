# pr-link — one fixed way to hand over a pull-request link, for Claude Code

A Claude Code plugin and skill for a workflow where the assistant never opens a pull request itself: it gives the
owner a prefilled GitHub compare link, and the owner opens the pull request with one click. The skill fixes what
must be true before the link is given and what the title and the description look like, and a script builds the
link or refuses.

- Before the link: everything committed and pushed, the current `develop` merged into the branch, the full test
  run green on the pushed tip.
- The title: `type(scope): sentence`, like the commits of the branch.
- The description: 1–3 one-line points «what was wrong → what it is now», in English, with no endpoints, test
  totals or attribution.
- `build_pr_link.py` checks all of it against the repository and prints
  `https://github.com/<owner>/<repo>/compare/develop...<branch>?quick_pull=1&title=…&body=…`, or «NO LINK» with
  the rules that are broken.
- Needs `git` and `python3`.

## Install

```
/plugin marketplace add JashIbra/pr-link
/plugin install pr-link@pr-link-marketplace
```

Or copy `plugins/pr-link/skills/pr-link/` into `~/.claude/skills/`.

If the skill is useful to you, a star on [the repository](https://github.com/JashIbra/pr-link) helps others find it.

## The remote

By default the link is built for the remote named `origin`. A project that pushes only to its organisation's
repository can pin it: `--remote-containing <text>`, or the environment variable `PR_LINK_REMOTE_CONTAINING`.

## License

See [LICENSE](LICENSE).
