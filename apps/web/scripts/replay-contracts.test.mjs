import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

import { canonicalDigest, canonicalJson } from "../src/contracts/canonical.ts";
import { parseReplayRecord } from "../src/contracts/replay.ts";

const fixture = JSON.parse(readFileSync(
  new URL("../../../contracts/examples/replay-v1.json", import.meta.url), "utf8",
));
const { records, digests } = fixture;

for (const [name, record] of Object.entries(records)) {
  test(`Python and TypeScript agree on ${name}`, async () => {
    assert.deepEqual(await parseReplayRecord(name, record), record);
    assert.equal(await canonicalDigest(record), digests[name]);
  });
}

test("empty and selected subsets have reproducible identity", async () => {
  assert.deepEqual(records.VariantIdentity.group_ids, []);
  await assert.rejects(() => parseReplayRecord("VariantIdentity", {
    ...records.VariantIdentity, patch_digest: records.VariantIdentity.base_digest,
  }));
  assert.equal(await canonicalDigest(records.PatchVariant.identity), records.PatchVariant.variant_digest);
  for (const group_ids of [["group-b", "group-a"], ["group-a", "group-a"], ["bad id"]]) {
    await assert.rejects(() => parseReplayRecord("VariantIdentity", { ...records.VariantIdentity, group_ids }));
  }
});

test("rejects stale versions, private fields and unearned zero prices", async () => {
  const { PublicTask: task, CostEvidence: cost, Attempt: attempt } = records;
  await assert.rejects(() => parseReplayRecord("PublicTask", { ...task, schema_version: 2 }));
  await assert.rejects(() => parseReplayRecord("PublicTask", { ...task, reference_fix_digest: task.task_digest }));
  await assert.rejects(() => parseReplayRecord("PublicTask", { ...task, bounds: { ...task.bounds, provider_key: "fixture" } }));
  await assert.rejects(() => parseReplayRecord("Attempt", { ...attempt, result: { status: "running", grade: "resolved" } }));
  const unavailable = { status: "unavailable", reason: "missing-ledger-row" };
  assert.deepEqual((await parseReplayRecord("CostEvidence", { ...cost, price: unavailable })).price, unavailable);
  await assert.rejects(() => parseReplayRecord("CostEvidence", { ...cost, price: { ...unavailable, amount: "0" } }));
  for (const amount of [0, -1, "1e-2", "02", "-0", "NaN"]) {
    await assert.rejects(() => parseReplayRecord("CostEvidence", { ...cost, price: { ...cost.price, amount } }));
  }
});

test("canonical JSON rejects nonportable data", () => {
  for (const value of [0.5, 9_007_199_254_740_992, { é: 1 }, { "key\n": 1 }, "\uD800", new Date(0)]) {
    assert.throws(() => canonicalJson(value));
  }
});

test("rejects contradictory lineage and coverage", async () => {
  const { ProbeSuite: suite, PatchVariant: variant, Selection: selection, Attempt: attempt, Report: report } = records;
  await assert.rejects(() => parseReplayRecord("ProbeSuite", {
    ...suite, probes: [suite.probes[0], suite.probes[0]],
  }), /unique/);
  await assert.rejects(() => parseReplayRecord("PatchVariant", {
    ...variant, variant_digest: variant.checkout_digest,
  }), /does not match/);
  await assert.rejects(() => parseReplayRecord("PatchVariant", {
    ...variant, probes: [variant.probes[0], variant.probes[0]],
  }), /unique/);
  await assert.rejects(() => parseReplayRecord("Selection", { ...selection, tested_variants: 0 }), /measured trial/);
  await assert.rejects(() => parseReplayRecord("Selection", {
    ...selection, tested_variants: selection.scheduled_variants + 1,
  }), /cannot exceed/);
  await assert.rejects(() => parseReplayRecord("Attempt", { ...attempt, checkpoint_id: null }), /requires/);
  await assert.rejects(() => parseReplayRecord("Attempt", { ...attempt, arm: "baseline" }), /independent start/);
  await assert.rejects(() => parseReplayRecord("Report", {
    ...report, complete_cases: report.eligible_cases + 1,
  }), /coverage/);
});
