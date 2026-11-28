# Verified upstreams and integration sequence

The links and commit pins below were checked against GitHub on 2026-11-28. A source pin identifies the reference reviewed. It does not assert that all versions work together. Record the exact toolchain, image digests, installed package versions, policy IDs and model configs in each qualification run.

## Checkouts

| Role | Upstream | Verified reference |
| --- | --- | --- |
| Required evaluator, A2A runtime and LLM router | [Nasiko-Labs/nasiko](https://github.com/Nasiko-Labs/nasiko) | `f9ad869d9940d1dd9fbf225612186bcc5df066e9` |
| Speech Engine SDK | [elevenlabs/elevenlabs-js](https://github.com/elevenlabs/elevenlabs-js) | `6c6b8e22464ece237f360f761a96fad487e2a303` |
| Browser React and client SDK examples | [elevenlabs/packages](https://github.com/elevenlabs/packages) | `57d8e25100258f0fa26b5f6721b359c59fa47817` |
| Voice integration skill references | [elevenlabs/skills](https://github.com/elevenlabs/skills) | `f828f8ee766036225b64c618fac1202337f5b486` |
| AgntID Python SDK and Compose reference | [AGNTID-AI/agntid-python](https://github.com/AGNTID-AI/agntid-python) | `69556717061960ca610051076f341288412ee50d` |
| Official AgntID event logistics | [AGNTID-AI/agntid-hackathon](https://github.com/AGNTID-AI/agntid-hackathon) | `2f028692ca77ef849d3418f7026f8422f426971d` |
| Optional tool server framework | [jlowin/fastmcp](https://github.com/jlowin/fastmcp) | `a337640e424b98cb452ed58f5af408c3cdb4bbed` |
| Existing coding runner | [anomalyco/opencode](https://github.com/anomalyco/opencode) | `eeeeaa0db3c18567bccbd2fca68b9cc6fe6227ee` reference only; use actual Nasiko image's runner version |
| Planned second coding runner | [Aider-AI/aider](https://github.com/Aider-AI/aider) | `5dc9490bb35f9729ef2c95d00a19ccd30c26339c` |
| Lifecycle tooling | [awslabs/aidlc-workflows](https://github.com/awslabs/aidlc-workflows) | [v2.11.5 release](https://github.com/awslabs/aidlc-workflows/releases/tag/v2.11.5) |
| Reference evaluation code | [sierra-research/tau2-bench](https://github.com/sierra-research/tau2-bench) | `768f3d8fe8528b4f32a5096f9ed008ae50f48ead` |
| Reference failure analysis | [microsoft/AgentRx](https://github.com/microsoft/AgentRx) | `7a18c79708e7671be15124460f4f7296107c2a55` |
| Reference interruption templates | [HenryPengZou/InterruptBench](https://github.com/HenryPengZou/InterruptBench) | `17da111e4858b93c0cab1d88f85e1735fbd1d423` |
| Reference coding eval procedures | [SWE-bench/SWE-bench](https://github.com/SWE-bench/SWE-bench) | `02e7a74ffd0b707aab73d203fe87bdc7c76afc8e` |

Clone the main project and only upstreams needed for your Unit. Install normal SDK packages through reviewed lockfiles. Reference repos remain sibling checkouts. Do not vendor their source or run copied installer scripts without checking their provenance and license.

```bash
gh auth status
gh repo clone guglxni/cut-in
mkdir -p cut-in-upstream

clone_pinned() {
  local slug="$1" dest="$2" revision="$3"
  gh api "repos/$slug/commits/$revision" --jq .sha || return 1
  gh repo clone "$slug" "$dest" -- --filter=blob:none || return 1
  git -C "$dest" checkout --detach "$revision"
}

clone_pinned Nasiko-Labs/nasiko cut-in-upstream/nasiko f9ad869d9940d1dd9fbf225612186bcc5df066e9
clone_pinned elevenlabs/elevenlabs-js cut-in-upstream/elevenlabs-js 6c6b8e22464ece237f360f761a96fad487e2a303
clone_pinned elevenlabs/packages cut-in-upstream/elevenlabs-packages 57d8e25100258f0fa26b5f6721b359c59fa47817
clone_pinned AGNTID-AI/agntid-python cut-in-upstream/agntid-python 69556717061960ca610051076f341288412ee50d
```

Apply the same function to the table for other source checks. Checkout detached for reading. Create a branch from the approved base for a native Nasiko contribution, then rebase and verify against the review target. `gh repo fork Nasiko-Labs/nasiko --clone=false` is the usual GitHub fork command once an upstream contribution is approved. Use `gh pr create --repo Nasiko-Labs/nasiko` with the reviewed head branch and a body file only when authorized to submit that PR.

## Nasiko first smoke

Prerequisites from the pinned source: Docker Compose v2, CLI, server credentials and two configured priced models. Rust 1.88+ is required for native eval work according to the event brief. For traffic between components, set explicit local endpoints and bind access as needed. A public Nasiko dashboard is not required.

1. Read the pinned [Evals guide](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/docs/EVALS.md) and the [deployment quickstart](https://docs.nasiko.com/quickstart-deploy). Use the official CLI installer after reviewing it, or build from the pinned source with `cargo install --path cli --force`.
2. In the upstream checkout copy `.env.example` to `.env` once, configure the provider key/admin password, and enable `EVAL_ENABLED=true` if working on native evals. Set `EVAL_ROUTER_URL` to the URL the isolated evaluator can reach, without `/v1`. For this Compose checkout, verify the service name with `docker compose config --services` and use that hostname and container port on the eval network. Apply documented service isolation. Run `docker compose up -d` and `docker compose ps`.
3. Run `nasiko connect http://localhost:8080` for the local dashboard or copy the event/workspace's actual connect command. Configure both models with pricing and no unplanned fallback, check `nasiko llm-config --help`, and record the exact config IDs. Use [Secrets](https://docs.nasiko.com/governance/secrets/agent-secrets) for production-style provider credentials.
4. Use `nasiko new openai cut-in-agent` in a scratch directory, add tightly scoped tools and immutable run/attempt correlation, and use `nasiko deploy .` or `nasiko upload .` according to the workspace. Smoke with `nasiko chat -a cut-in-agent "Describe the sandbox dataset"`. Deploy two candidate instances with different pinned configs so concurrent replays do not mutate a shared model config.
5. Dispatch through Nasiko's deployed A2A entry point, for example the documented `/api/orchestrator/a2a` direct-agent routing. Keep app identity and attempt IDs distinct from a trace ID. Propagate Nasiko's actual inbound `traceparent` to the model/router and MCP adapter. Reconcile actual settled router evidence through the workspace trace/usage API. Verify that the observed resolved model matches the requested arm. [A2A](https://docs.nasiko.com/build/a2a) · [Trace API and UI](https://docs.nasiko.com/dashboard/sessions-and-traces) · [Attribution contract](https://github.com/Nasiko-Labs/nasiko/blob/f9ad869d9940d1dd9fbf225612186bcc5df066e9/docs/TOKEN_ATTRIBUTION.md)
6. Register a Streamable HTTP MCP connector for read/proposal tools using documented grant controls. Keep the write under the separate AgntID path. Use documented A2A human input or a true Nasiko MCP `ask` according to which path the call traverses. [MCP registration](https://docs.nasiko.com/build/mcp/external-server) · [MCP identity](https://docs.nasiko.com/build/mcp/agent-integration) · [Approval API](https://docs.nasiko.com/governance/approvals)
7. Optional native coding path: configure GitHub and history capture in the exact pinned CLI using `nasiko github --help` and `nasiko eval harnesses`. Review consent before `nasiko integration install claude` and `nasiko integration sync`. Use `nasiko eval sessions --harness claude --limit 20`, then `nasiko eval datasets create --limit 20 --wait` and `nasiko eval runs create --dataset ... --model ... --model ... --wait` after checking help. Export with `nasiko eval report ... --format md`. Use public real commit evidence or the local pipeline for controlled cases when no consented sessions are available.

Free Cloud documents two deployed agents and sleeping agents. Native custom MAF workflows require Pro/Enterprise on Cloud or an enabled self-hosted server. Use direct A2A for the core. If adding a MAF debrief, report its costs separately. [Deployment plans](https://docs.nasiko.com/quickstart-deploy) · [MAF](https://docs.nasiko.com/build/workflows)

## ElevenLabs

Required for the live hero interaction once voice is cleared. Use the TypeScript Speech Engine SDK and `@elevenlabs/react`. Keep API keys in the voice server. Use a publicly reachable, authenticated WSS endpoint for the Speech Engine control connection, with the app's HTTP endpoints kept separate.

1. Read the [Speech Engine quickstart](https://elevenlabs.io/docs/eleven-api/guides/cookbooks/speech-engine). Create a Speech Engine resource pointing to the approved WSS bridge. Use its server-side conversation token route and the React SDK for WebRTC. Verify that the server authenticates provider connections per SDK behavior.
2. Bind provider session and app run IDs in the server. `onTranscript` receives conversation context. The documented TypeScript abort signal lets the server stop its current response on barge-in. Stream text from the app's Nasiko execution; never expose the raw router or provider credential to the browser.
3. Record the interrupt event and the finalized user turn independently. Pause or revalidate pending actions while awaiting finalized input. Also record actual playback when available. Send only a confirmed, meaningful revision into a new task.
4. Add captions, a text fallback and monotonic playback diagnostics. For controlled audio experiments, optional Scribe finalized word timings, timestamped TTS and Forced Alignment help align recorded playback to the expected transcript. Do not infer that buffered text was delivered. [Realtime transcripts](https://elevenlabs.io/docs/eleven-api/guides/how-to/speech-to-text/realtime/transcripts-and-commit-strategies) · [TTS timings](https://elevenlabs.io/docs/api-reference/text-to-speech/stream-with-timestamps) · [Alignment](https://elevenlabs.io/docs/overview/capabilities/forced-alignment)
5. For **hosted ElevenAgents**, separately ingest signed `post_call_transcription` callbacks, preserve branch/version metadata, and join to stored server tool records. Deduplicate audio callbacks separately and require permission to store audio. Hosted Workflows, language detection, client tools, multi-voice, test simulations and rollout branches are useful extensions. They are documented for that hosted integration. Do not imply that the Speech Engine client inherits every hosted feature. [Post-call webhooks](https://elevenlabs.io/docs/eleven-agents/workflows/post-call-webhooks) · [Versioning](https://elevenlabs.io/docs/eleven-agents/operate/versioning) · [Agent testing](https://elevenlabs.io/docs/eleven-agents/customization/agent-testing) · [Language](https://elevenlabs.io/docs/eleven-agents/customization/tools/system-tools/language-detection) · [Multi-voice](https://elevenlabs.io/docs/eleven-agents/customization/voice/multi-voice-support)

If using hosted ElevenAgents for reasoning, its [Custom LLM endpoint](https://elevenlabs.io/docs/eleven-agents/customization/llm/custom-llm) expects OpenAI-shaped SSE and is incompatible with hosted realtime model mode. Add a scoped adapter that exercises real Nasiko Router attribution rather than supplying a static browser-visible key. Treat the use of speech/hosted scoring under event rules as a separate approval question.

## AgntID

Use the event invite's runtime and versions where applicable. The public SDK is alpha and its release docs and current source may differ. The official [FastMCP example at the pinned revision](https://github.com/AGNTID-AI/agntid-python/tree/69556717061960ca610051076f341288412ee50d/examples/fastmcp) is the starting implementation reference. The public Compose setup takes a portal bootstrap token. Avoid port conflicts with Nasiko and keep both administrative planes private. [Compose reference](https://github.com/AGNTID-AI/agntid-python/blob/69556717061960ca610051076f341288412ee50d/docker-compose.yml)

1. Start the approved runtime and connect a narrow Streamable HTTP FastMCP endpoint backed by a per-attempt fixture. Begin with the authenticated allowed current-action test and a denied out-of-scope case. Use typed argument constraints and the server-known current revision.
2. Connect the server-side SDK client using the runtime MCP URL, commonly port 8082 with the documented local setup. Bootstrap and app/tool credentials have distinct scopes. Set them separately. Close task contexts when the confirmed intent is superseded.
3. Use `AgntidMCPClient`, the task context and wrapped execution APIs from the selected SDK version. Open a task with authenticated user and agent IDs and the current request; enumerate applicable tools; execute the protected call through the wrapped client; correlate the actual authorization and fixture result. Return a typed denial rather than using an unguarded route.
4. If using Nasiko HITL with direct AgntID writes, implement the A2A human-input pause and validate the approval against the action digest. Use a separate Nasiko connector for read/proposal tools. Route chaining requires a dedicated verified test before measuring it.
5. Optional intent classification and narrower per-call credentials must be independently verified. The current public Compose notes optional OpenAI-backed protection configured in the portal. List deterministic enforcement separately from model-based features in the submission. Inspect and compare policies only against fixtures. [AgntID runtime capabilities](https://agntid.ai/product) · [Attendee guide](https://agntid-ai.github.io/agntid-hackathon/nov-28/)

## Verification order

Complete one real priced Nasiko smoke, one real browser voice smoke, and allowed/denied AgntID fixture calls separately. Correlate them only after their contracts pass. Run the exact checklist in [EXPERIMENT_PROTOCOL.md](EXPERIMENT_PROTOCOL.md). Keep credentials in local ignored config, secret managers or private runtime settings. No sample contains real data.
