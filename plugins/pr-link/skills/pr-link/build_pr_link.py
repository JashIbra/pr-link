#!/usr/bin/env python3
"""Builds the pull-request link of a task branch, or refuses and says which rule of the pr-link skill is broken.

Usage: build_pr_link.py <repository folder> <title> <description file> [--base <branch>] [--remote-containing <text>]

The remote the pull request is opened on is the one whose URL contains --remote-containing (or the environment
variable PR_LINK_REMOTE_CONTAINING); without either it is the remote named origin.
"""
import argparse
import os
import re
import subprocess
import sys
import urllib.parse

REMOTE_CONTAINING_VARIABLE = "PR_LINK_REMOTE_CONTAINING"
DEFAULT_REMOTE_NAME = "origin"
PROTECTED_BRANCHES = {"main", "develop"}
TITLE_PATTERN = re.compile(r"^(feat|feature|fix|hotfix|refactor|chore|docs|test)(\([a-z0-9-]+\))?: \S.*$")
TITLE_LENGTH_MAX = 90
DESCRIPTION_POINTS_MAX = 3
DESCRIPTION_POINT_LENGTH_MAX = 320
WAS_TO_NOW_ARROW = "→"
CYRILLIC = re.compile(r"[А-Яа-яЁё]")
# A description says what changed for people; the address of the change and the test totals go to the owner's chat.
FORBIDDEN_IN_DESCRIPTION = [
    (re.compile(r"/api/"), "an endpoint path"),
    (re.compile(r"\b(GET|POST|PUT|PATCH|DELETE) /"), "an HTTP method with a path"),
    (re.compile(r"\b\d+ (passed|failed|skipped)\b|\ballTests\b|\bfull run\b", re.I), "test run totals"),
    (re.compile(r"Co-Authored-By|Generated with", re.I), "an attribution line"),
    (re.compile(r"\bTo check\b", re.I), "a «To check» section"),
]


def run_git(repository_folder, *arguments):
    return subprocess.run(["git", "-C", repository_folder, *arguments], capture_output=True, text=True)


def collect_refusals(repository_folder, title, description, base_branch, remote_url_part):
    refusals = []

    branch = run_git(repository_folder, "branch", "--show-current").stdout.strip()
    if not branch:
        return ["the folder is not on a branch"], branch, ""
    if branch in PROTECTED_BRANCHES:
        refusals.append(f"the folder is on {branch}: a pull request goes from a task branch")

    company_remote_url = ""
    company_remote_name = ""
    for remote_line in run_git(repository_folder, "remote", "-v").stdout.splitlines():
        remote_name, remote_url = remote_line.split()[:2]
        is_wanted_remote = remote_url_part in remote_url if remote_url_part else remote_name == DEFAULT_REMOTE_NAME
        if is_wanted_remote:
            company_remote_name, company_remote_url = remote_name, remote_url
            break
    if not company_remote_url:
        wanted_remote = f"whose URL contains {remote_url_part}" if remote_url_part else f"named {DEFAULT_REMOTE_NAME}"
        return refusals + [f"no remote {wanted_remote}"], branch, ""

    if run_git(repository_folder, "status", "--porcelain").stdout.strip():
        refusals.append("the working tree has uncommitted changes: the branch is not finished")
    run_git(repository_folder, "fetch", "--quiet", company_remote_name)
    local_tip = run_git(repository_folder, "rev-parse", "HEAD").stdout.strip()
    pushed_tip = run_git(repository_folder, "rev-parse", f"refs/remotes/{company_remote_name}/{branch}").stdout.strip()
    if local_tip != pushed_tip:
        refusals.append(f"the tip of the branch is not pushed to the remote {company_remote_name}")
    base_ref = f"refs/remotes/{company_remote_name}/{base_branch}"
    if run_git(repository_folder, "merge-base", "--is-ancestor", base_ref, "HEAD").returncode != 0:
        commits_behind = run_git(repository_folder, "rev-list", "--count", f"HEAD..{base_ref}").stdout.strip()
        refusals.append(f"the branch does not hold the current {base_branch} ({commits_behind} commits behind): merge it in, then the full run")
    if not run_git(repository_folder, "log", "--oneline", f"refs/remotes/{company_remote_name}/{base_branch}..HEAD").stdout.strip():
        refusals.append(f"the branch has no commits over {base_branch}")

    if not TITLE_PATTERN.match(title):
        refusals.append("the title is not «type(scope): sentence» like the commits of the branch")
    if len(title) > TITLE_LENGTH_MAX:
        refusals.append(f"the title is longer than {TITLE_LENGTH_MAX} characters")
    if CYRILLIC.search(title) or CYRILLIC.search(description):
        refusals.append("the title and the description are written in English")

    description_lines = [line for line in description.splitlines() if line.strip()]
    if not 1 <= len(description_lines) <= DESCRIPTION_POINTS_MAX:
        refusals.append(f"the description has {len(description_lines)} lines; it is 1 to {DESCRIPTION_POINTS_MAX} points")
    for description_line in description_lines:
        if not description_line.startswith("- "):
            refusals.append(f"a description line is not a point starting with «- »: {description_line[:60]}")
        if WAS_TO_NOW_ARROW not in description_line:
            refusals.append(f"a point does not say «what was wrong {WAS_TO_NOW_ARROW} what it is now»: {description_line[:60]}")
        if len(description_line) > DESCRIPTION_POINT_LENGTH_MAX:
            refusals.append(f"a point is longer than {DESCRIPTION_POINT_LENGTH_MAX} characters: {description_line[:60]}")
    for forbidden_pattern, forbidden_thing in FORBIDDEN_IN_DESCRIPTION:
        if forbidden_pattern.search(description):
            refusals.append(f"the description holds {forbidden_thing}")

    repository_path = company_remote_url.split("github.com")[-1].lstrip(":/").removesuffix(".git")
    return refusals, branch, repository_path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("repository_folder")
    parser.add_argument("title")
    parser.add_argument("description_file")
    parser.add_argument("--base", default="develop")
    parser.add_argument("--remote-containing", default=os.environ.get(REMOTE_CONTAINING_VARIABLE, ""))
    arguments = parser.parse_args()

    with open(arguments.description_file, encoding="utf-8") as description_file:
        description = description_file.read().strip()

    refusals, branch, repository_path = collect_refusals(
        arguments.repository_folder, arguments.title, description, arguments.base, arguments.remote_containing)
    if refusals:
        print("NO LINK. Fix and run again:")
        for refusal in refusals:
            print(f"- {refusal}")
        sys.exit(1)

    link = (f"https://github.com/{repository_path}/compare/{arguments.base}...{branch}?quick_pull=1"
            f"&title={urllib.parse.quote(arguments.title, safe='')}&body={urllib.parse.quote(description, safe='')}")
    print(link)
    print()
    print(arguments.title)
    print()
    print(description)


if __name__ == "__main__":
    main()
