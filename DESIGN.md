# Cut In interface design

Open on the patch handoff explorer for a selected real checkpoint. Link to the report and staged policy in the same view. Show the selected corpus, both model names, run state, measured sample and candidate cost. Use plain outcome labels with color as a secondary cue.

- **Source funnel.** Scanned, linked, screened, qualified, attempted and complete counts. Link each drop stage to its reason and source class. Display snapshot and run IDs.
- **Paired evidence.** Show both pass, reference-only, candidate-only and neither cells. The reference-only cell expands into lost work. Family and failure filters update the table with their sample sizes. Keyboard users can reach the same filters and cases.
- **Case detail.** Show public provenance, candidate and reference outcomes, stable failure categories, artifact hashes and authorized Router links. Keep private overlays and exact hidden outputs behind their own access boundary.
- **Staging panel.** Display the active config and proposed config, policy/evidence versions and exact reason codes. A rejected switch leaves the current revision visible. A successful switch requires authorized confirmation. Expose retriable failures and unavailable evidence through text.
- **Density.** Keep aggregate comparison and actionable losses visible above the fold where possible. Tooltips supplement persistent names, units and row labels. Respect reduced motion and use a predictable focus order.

- **Patch handoff.** Show the frozen checkpoint, ordered change groups, keyboard-operable checkboxes and a matrix of reproduction and preservation probes. Toggling a group selects the exact subset and evidence hash. Mark untested and invalid variants and distinguish observed data from a newly enqueued probe. Render three matched successor rows with hidden outcomes and itemized Router costs. Keep observed and pending runs visually distinct. [Patch handoff design](docs/PATCH_HANDOFF.md)

For the demo, load a finished real run as a stable starting point and display the live staging audit action. Provide a labeled local synthetic example for offline development. [Demo walkthrough](docs/DEMO.md)
