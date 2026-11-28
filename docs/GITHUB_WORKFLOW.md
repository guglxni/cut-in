# GitHub issue-to-PR workflow

Project repo: [guglxni/cut-in](https://github.com/guglxni/cut-in). The [Unit index](../planning/README.md) maps planned work to issues and blockers. Each issue contains objective, scope, requirements, acceptance criteria, verification and AI-DLC notes. GitHub Issues is the source of truth for blockers, status and discussion.

## Start one Unit

```bash
gh repo clone guglxni/cut-in
cd cut-in
gh issue list --limit 50 --label 'aidlc:unit'
gh issue view 1
gh api repos/guglxni/cut-in/issues/1/dependencies/blocked_by --jq '.[] | [.number,.state,.title] | @tsv'
git fetch origin
git switch -c unit/ci-01-bootstrap origin/main
```

Replace the example number and branch with the eligible Unit. Use an independent worktree when sharing a checkout. Do not start a blocked issue unless a maintainer changes its dependency.

## Update the issue and open a draft PR

GitHub native issue status is verified on this repository. The repository Issues board is a saved-view layout managed separately by GitHub. The CLI-created linked board and native statuses can be managed without a browser, using the commands below and the project URL in the repository README.

```bash
gh api -H 'X-GitHub-Api-Version: 2026-03-10' repos/guglxni/cut-in/planning-statuses
gh api --method PATCH -H 'X-GitHub-Api-Version: 2026-03-10' \
  repos/guglxni/cut-in/issues/1 -f status='In progress' --jq .status
git push -u origin HEAD
gh pr create --draft --base main --title '[CI-01] Bootstrap workspace' --body-file /path/to/reviewed-pr-body.md
gh pr checks
```

Prepare the body with the repository PR template and `Closes #<number>`. Use native Backlog, Todo, In progress, In review, and Done statuses. Record blockers using the issue dependency API and keep link references in the body. Use labels for lane and priority. GitHub can move native status after linked draft/open PR changes. A maintainer reviews and merges after verification. Use `gh pr ready <number>` when the Unit meets its criteria and the review process allows it.

A CLI-linked GitHub Project is a separate view of the same issue set. Use the [linked Board](https://github.com/users/guglxni/projects/3/views/1) or run `gh project item-list 3 --owner guglxni --limit 100`. After changing native status, run `python3 scripts/sync_github_board.py --apply` to mirror the issues and statuses to the linked Project. Native Issues is the authoritative status. To create the native Issues-tab Board layout, GitHub documents creating a saved Issues view, selecting Board in View options, grouping by Status, and saving. The published CLI and API expose the underlying statuses; they do not expose native repository saved-view creation. [GitHub native board release notes](https://github.blog/changelog/2026-11-23-issue-statuses-and-repository-boards-are-in-public-preview/) · [Status API](https://docs.github.com/en/rest/repos/planning-statuses) · [Issue dependencies](https://docs.github.com/en/rest/issues/issue-dependencies)

## Backlog maintenance

`python3 scripts/seed_github.py` validates requirements and blocker order without mutations. `python3 scripts/seed_github.py --apply` creates missing Units, native dependencies, labels, milestones and the issue index. Preserve existing issue numbers, owners, discussion and status. Read existing remote data before retrying.

For an approved revision of the Nasiko handoff plan, the maintainer can publish the revised docs and explicitly reconcile the open Units against the reviewed plan ref. This mode updates titles, bodies, planning labels, milestone names and native edges. It keeps custom labels. Use a published Git SHA for stable links while the plan PR is in review.

```bash
python3 scripts/seed_github.py
python3 scripts/seed_github.py --apply --reconcile --docs-ref <published-plan-sha>
python3 scripts/sync_github_board.py --apply
```

- Use the native graph to distinguish starting requirements. CI-09 owns subset selection, CI-25 owns continuations, and CI-16 depends on the pilot. See [the delivery plan](../PLAN.md).
- Human-defined labels: `aidlc:unit`, `priority:p0` through `p2`, and `lane:*`.
- Milestones reflect delivery phases M1–M5.
- Move a Unit to Todo when its blockers are complete and it is ready to start.
- Review APIs, actual acceptance checks, data boundaries, and cost evidence before closing.
