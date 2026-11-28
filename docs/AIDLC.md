# AI-DLC v2 workflow for agent implementation

Cut In uses [AWS Labs AI-DLC Workflows](https://github.com/awslabs/aidlc-workflows/releases/tag/v2.11.5) and adapts its Units and stage evidence to native GitHub Issues. GitHub issue status tracks shared delivery. The native engine's stage record is authoritative about which workflow stages ran and which approvals were recorded. This repository starts with a plan and GitHub Units. Its upstream harness is installed on demand, and installing it can project files into the workspace.

## Install the verified release

Download outside the repo, verify the signed attestation, then install and configure from the repo root. The command assumes installed GitHub CLI with auth. Check the [official lifecycle guide](https://awslabs.github.io/aidlc-workflows/guide/18-install-and-lifecycle/) if artifacts or verification details change.

```bash
aidlc_version=2.11.5
aidlc_install_dir="$(mktemp -d)"
gh release download "v$aidlc_version" --repo awslabs/aidlc-workflows \
  --dir "$aidlc_install_dir" --pattern install.sh --pattern aidlc-release.intoto.jsonl
gh attestation verify "$aidlc_install_dir/install.sh" \
  --bundle "$aidlc_install_dir/aidlc-release.intoto.jsonl" \
  --repo awslabs/aidlc-workflows \
  --signer-workflow awslabs/aidlc-workflows/.github/workflows/release.yml \
  --hostname github.com --source-ref "refs/tags/v$aidlc_version"
sh "$aidlc_install_dir/install.sh" --version "$aidlc_version"
aidlc config --pin "$aidlc_version"
aidlc config --harness codex
aidlc doctor
```

Claude Code users select `aidlc config --harness claude` and use `/aidlc`. Codex users use `$aidlc`. Start the harness at the project root. Inspect the files the installer modifies. Keep reviewed project pins and shared rules in git when needed, and keep credentials and unredacted local workflow records out of git. Aim to use the official workflow with whichever installed harness the owner authorized. [Getting started](https://awslabs.github.io/aidlc-workflows/guide/01-getting-started/) · [Codex support](https://awslabs.github.io/aidlc-workflows/guide/harnesses/codex-cli/)

## Translating AI-DLC into a Cut In Unit

| Lifecycle phase | Expected work or artifact |
| --- | --- |
| Initialization | Read issue, dependencies, branch/worktree, repo and provider context. Select the engine's appropriate profile and verify access and tools. |
| Ideation | Record options and stakeholder decision when the Unit changes direction. Follow the selected profile for this phase. |
| Inception | Capture intent, requirement IDs, scope, non-goals, affected code, risks, acceptance criteria and verification plan. The issue is the durable starting brief. |
| Construction | Document functional and nonfunctional design where relevant, boundaries and contracts, implement the scoped Unit, execute build/tests and record evidence. |
| Operation | Provide reproduction, changed operational behavior, limit and rollback notes, and review using the linked draft PR. |

The upstream engine selects stages according to its profile and rules. Avoid substituting a manually written PR checklist for mandatory stage approvals. Select an appropriate documented profile for feature, bug fix, experiment or operational work. If the harness cannot run, preserve the information above in issue and PR evidence and say that the native engine was unavailable. [AI-DLC introduction](https://awslabs.github.io/aidlc-workflows/guide/00-introduction/) · [Stage protocol](https://github.com/awslabs/aidlc-workflows/blob/v2.11.5/docs/reference/04-stage-protocol.md)

## Working prompt

```text
$aidlc Implement GitHub issue #7, Unit CI-07. Read its dependencies,
REQUIREMENTS.md R-05 and R-10, docs/INTEGRATIONS.md and architecture.md.
Keep scope to the two-config A2A smoke and settled router evidence. Record
candidate identity, real priced traces, failure behavior and test commands.
Open a draft PR with Closes #7 after evidence is available.
```

Use the real issue number from the [Unit index](../planning/README.md). A reviewer checks acceptance, tests, redaction and operational impact. If a requirement expands, update product and architecture records through an intentional decision and separate Unit when appropriate.

## Repo-specific rules and learning

Store reusable project rules in reviewed `AGENTS.md` or the engine's active-space memory when installed. Use a short decision record for a change that spans lanes, with context, decision, alternatives, outcome and version impact. Validate stable schema, test and data boundaries through CI once Unit CI-01 establishes it. Record corrections through the engine's approved learning flow rather than silently changing global rules. Run only nonconflicting Units in parallel and coordinate shared schema and migration ownership. [Upstream learning loop](https://awslabs.github.io/aidlc-workflows/guide/09-rules-and-the-learning-loop/)
