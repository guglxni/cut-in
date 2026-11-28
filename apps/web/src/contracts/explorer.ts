import { canonicalDigest } from "./canonical.ts";
import { parseReplayRecord } from "./replay.ts";
import type { ReplayRecords } from "./replay.ts";

const arms = ["full", "selected", "clean"] as const;
export { arms };

function list(value: unknown, limit: number): unknown[] {
  if (!Array.isArray(value) || value.length > limit)
    throw new Error("Unexpected number of evidence records");
  return value;
}

// The worker emits selection and variants together. Optional continuation and Router records
// can only be attached with their shared checkpoint. Every digest is checked before rendering.
export async function loadEvidence(input: unknown) {
  if (input === null || typeof input !== "object") throw new Error("Expected a worker report");
  const packet = input as Record<string, unknown>;
  const selection =
    packet.selection === undefined ? null : await parseReplayRecord("Selection", packet.selection);
  const task =
    packet.task === undefined ? null : await parseReplayRecord("PublicTask", packet.task);
  if (!selection && !task) throw new Error("A baseline report requires a public task");
  const variants = await Promise.all(
    list(packet.variants ?? [], 8).map((v) => parseReplayRecord("PatchVariant", v)),
  );
  const groups = [...new Set(variants.flatMap((v) => v.identity.group_ids))].sort();
  const chosen = selection?.result.status === "selected" ? selection.result.variant_digest : null;
  const base = variants[0]?.identity.base_digest;
  const index = new Map(variants.map((v) => [v.identity.group_ids.join(","), v]));
  if (
    (!selection && variants.length > 0) ||
    (selection &&
      (groups.length > 3 ||
        index.size !== variants.length ||
        variants.some(
          (v) =>
            v.identity.checkpoint_id !== selection.checkpoint_id || v.identity.base_digest !== base,
        ) ||
        selection.tested_variants !== variants.filter((v) => v.state === "measured").length ||
        (variants.length > 0 && variants.length !== selection.scheduled_variants) ||
        selection.probe_matrix_digest !== (await canonicalDigest(variants)) ||
        (chosen && !variants.some((v) => v.variant_digest === chosen && v.state === "measured"))))
  ) {
    throw new Error("The selection and stored variants disagree");
  }
  const checkpoint =
    packet.checkpoint === undefined
      ? null
      : await parseReplayRecord("DraftCheckpoint", packet.checkpoint);
  if (
    checkpoint &&
    (checkpoint.checkpoint_id !== selection?.checkpoint_id ||
      (base && checkpoint.base_digest !== base))
  ) {
    throw new Error("Checkpoint mismatch");
  }
  const attempts = await Promise.all(
    list(packet.attempts ?? [], 5).map((a) => parseReplayRecord("Attempt", a)),
  );
  const prices = await Promise.all(
    list(packet.prices ?? [], 1024).map((p) => parseReplayRecord("CostEvidence", p)),
  );
  const branch = new Map<string, ReplayRecords["Attempt"]>();
  const ids = new Set<string>();
  for (const a of attempts) {
    const expected =
      a.arm === "clean"
        ? index.get("")?.variant_digest
        : a.arm === "full"
          ? index.get(groups.join(","))?.variant_digest
          : chosen;
    if (
      a.task_digest !== (checkpoint?.task_digest ?? task?.task_digest) ||
      ids.has(a.attempt_id) ||
      (a.arm !== "baseline" &&
        (!checkpoint ||
          branch.has(a.arm) ||
          a.checkpoint_id !== checkpoint.checkpoint_id ||
          !expected ||
          a.starting_variant_digest !== expected))
    )
      throw new Error("Attempt lineage mismatch");
    ids.add(a.attempt_id);
    if (a.arm !== "baseline") branch.set(a.arm, a);
  }
  if (
    task &&
    checkpoint &&
    (task.task_digest !== checkpoint.task_digest || task.base_digest !== checkpoint.base_digest)
  )
    throw new Error("Task mismatch");
  if (
    !selection &&
    (attempts.length < 1 ||
      attempts.length > 2 ||
      attempts.some((a) => a.arm !== "baseline") ||
      new Set(attempts.map((a) => a.model_config_id)).size !== attempts.length ||
      attempts.some(
        (a) =>
          a.run_id !== attempts[0].run_id ||
          a.bounds.max_actions !== task?.bounds.max_actions ||
          a.bounds.timeout_seconds !== task?.bounds.timeout_seconds,
      ))
  )
    throw new Error("Invalid paired baseline");
  const compared = [...branch.values()];
  if (
    compared.some(
      (a) =>
        a.model_config_id !== compared[0].model_config_id ||
        a.bounds.max_actions !== compared[0].bounds.max_actions ||
        a.bounds.timeout_seconds !== compared[0].bounds.timeout_seconds ||
        a.run_id !== compared[0].run_id,
    ) ||
    new Set(compared.flatMap((a) => (a.observed_model ? [a.observed_model] : []))).size > 1
  ) {
    throw new Error("Continuation inputs differ");
  }
  const receipts = new Set<string>();
  for (const p of prices) {
    const a = attempts.find((a) => a.attempt_id === p.attempt_id);
    if (!a || p.period !== (a.arm === "baseline" ? "baseline" : "continuation"))
      throw new Error("Unlinked price");
    if (p.price.status === "settled") {
      if (receipts.has(p.price.ledger_row_id) || !a.trace_refs.includes(p.price.trace_id))
        throw new Error("Ledger lineage mismatch");
      receipts.add(p.price.ledger_row_id);
    }
  }
  const report =
    packet.report === undefined ? null : await parseReplayRecord("Report", packet.report);
  const staging =
    packet.staging === undefined ? null : await parseReplayRecord("StagingPointer", packet.staging);
  if (
    report &&
    (attempts.some((a) => !report.attempt_refs.includes(a.attempt_id)) ||
      prices.some(
        (p) => p.price.status === "settled" && !report.price_refs.includes(p.price.ledger_row_id),
      ))
  )
    throw new Error("Report lineage mismatch");
  if (staging && (!report || staging.evidence_digest !== report.report_digest))
    throw new Error("Staging evidence mismatch");
  return {
    selection,
    variants,
    groups,
    chosen,
    index,
    attempts,
    branch,
    prices,
    checkpoint,
    task,
    report,
    staging,
  };
}
export type Evidence = Awaited<ReturnType<typeof loadEvidence>>;
