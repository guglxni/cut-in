# Cut In interface design

## Product surface

Build a browser application that resembles an editing timeline and release evidence viewer. Make the user-facing workflow work with a laptop mic and speaker. The three data lanes share commit markers and a scrubber.

| Surface | Primary action | Data and alternate input |
| --- | --- | --- |
| Datasets | Select an admitted historical case | Source type, review state, neutral preview, evidence of reconstructability |
| Live | Start or stop voice and speak a correction | Listen/speak/paused status, caption of finalized input, explicit mic status; text fallback labeled |
| Timeline | Drag a correction relative to Commit | Speech playback, policy/approval, action/storage lanes. Provide keyboard buttons for Before and After |
| Compare | Compare matched attempts | Same checkpoint, selected model/harness, cost, outcome, state and ordered side-effect diffs |
| Evidence drawer | Inspect the first observed violation | Assertion, source event ID, actual vs expected values, trace link and redacted playback evidence |
| Report | Review paired result and explain release decision | Programmatically generated quality/cost table, exact denominators, excluded attempts, uncertainty |
| Release | Stage an exact approved configuration | Attempted candidate, evidence bundle ID, current/target values, eligibility status and explicit confirmation |

## Hero layout

Desktop: use a compact left case picker, a wide editing timeline, and a right evidence inspector. Put playback controls and the model selector on the timeline header. Make Commit a distinct marker and indicate if placement applies to draft vs committed state. The panel can show two copies of the booking as small diffs, with a secondary log of mutations. Default sort follows the server sequence. Use client-relative time only in the audio lane.

Small viewport: stack the controls, current branch, and evidence. Replace the spatial drag interaction with two distinct accessible buttons and an ordered event list. Give actions descriptive accessible names. Announce meaningful state changes in an aria-live region without streaming every token into it.

## Visual system

- Use a matte dark neutral or light neutral background with strong contrast, a single blue accent for selection, and green/amber/red for corroborated outcomes. Pair every color with text/icon and a state label.
- Use a readable interface font such as Inter for UI and a compact monospace font for event IDs, timings, and units.
- Render time and cost with consistent units; distinguish `pending`, `unpriced`, `excluded`, and actual zero.
- Use waveform only when audio evidence exists. Label source and absence. The board can still operate from chronology and captions.
- Animate the fork and active model state briefly, support reduced motion, and keep the comparison visible through asynchronous updates.

## UI states and truth boundaries

Voice: disconnected → requesting media → ready → listening/speaking → interrupted → awaiting finalized correction → ready. Report mic or provider errors and expose retry.

Attempt: queued → restoring → replaying → grading → collecting cost → complete, or failed with a typed diagnostic. Results distinguish rejected admission, outside scope, policy denial, committed, compensated, and incomplete evidence.

Approval: proposal with exact target and scope, pending, approved once, rejected, expired, or superseded. Approval annotations come from the server.

The backend renders live state via events and returns a snapshot after reconnection. Deduplicate using event ID. No provider credentials, raw private history, or hidden assertions travel to a model or browser. Live model words can cite the receipt supplied by the action service. The UI never turns a rhetorical confirmation into a mutation.

[Architecture](architecture.md) · [API](docs/API_CONTRACT.md) · [Demo](docs/DEMO.md)
