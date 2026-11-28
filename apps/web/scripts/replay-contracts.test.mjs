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
    assert.deepEqual(parseReplayRecord(name, record), record);
    assert.equal(await canonicalDigest(record), digests[name]);
  });
}

test("empty and selected subsets have reproducible identity", async () => {
  assert.deepEqual(records.VariantIdentity.group_ids, []);
  assert.throws(() => parseReplayRecord("VariantIdentity", {
    ...records.VariantIdentity, patch_digest: records.VariantIdentity.base_digest,
  }));
  assert.equal(await canonicalDigest(records.PatchVariant.identity), records.PatchVariant.variant_digest);
  for (const group_ids of [["group-b", "group-a"], ["group-a", "group-a"], ["bad id"]]) {
    assert.throws(() => parseReplayRecord("VariantIdentity", { ...records.VariantIdentity, group_ids }));
  }
});

test("rejects stale versions, private fields and unearned zero prices", () => {
  const { PublicTask: task, CostEvidence: cost, Attempt: attempt } = records;
  assert.throws(() => parseReplayRecord("PublicTask", { ...task, schema_version: 2 }));
  assert.throws(() => parseReplayRecord("PublicTask", { ...task, reference_fix_digest: task.task_digest }));
  assert.throws(() => parseReplayRecord("PublicTask", { ...task, bounds: { ...task.bounds, provider_key: "fixture" } }));
  assert.throws(() => parseReplayRecord("Attempt", { ...attempt, result: { status: "running", grade: "resolved" } }));
  const unavailable = { status: "unavailable", reason: "missing-ledger-row" };
  assert.deepEqual(parseReplayRecord("CostEvidence", { ...cost, price: unavailable }).price, unavailable);
  assert.throws(() => parseReplayRecord("CostEvidence", { ...cost, price: { ...unavailable, amount: "0" } }));
  for (const amount of [0, -1, "1e-2", "02", "-0", "NaN"]) {
    assert.throws(() => parseReplayRecord("CostEvidence", { ...cost, price: { ...cost.price, amount } }));
  }
});

test("canonical JSON rejects nonportable data", () => {
  for (const value of [0.5, 9_007_199_254_740_992, { é: 1 }, { "key\n": 1 }, "\uD800", new Date(0)]) {
    assert.throws(() => canonicalJson(value));
  }
});
