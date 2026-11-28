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

const {loadEvidence} = await import("../src/contracts/explorer.ts");
const sample = JSON.parse(readFileSync(new URL("../src/contracts/controlled-selector.json", import.meta.url)));
test("the hosted four-subset receipt selects the arithmetic fix and shows the preservation loss", async () => {
  const report = await loadEvidence(sample);
  assert.equal(report.index.get("g2").variant_digest, report.chosen);
  assert.deepEqual(report.index.get("g1,g2").probes.map(p => p.result), ["pass", "fail"]);
  assert.equal(report.branch.size, 0);
  await assert.rejects(loadEvidence({...sample, variants:sample.variants.slice(1)}));
});

test("a single checkpoint binds all three continuation grades and itemized Router rows", async () => {
  const checkpoint = {...records.DraftCheckpoint, checkpoint_id:sample.selection.checkpoint_id,
    base_digest:sample.variants[0].identity.base_digest};
  const attempts = ["full","selected","clean"].map((arm,i) => ({...records.Attempt, arm, attempt_id:arm,
    checkpoint_id:checkpoint.checkpoint_id, starting_variant_digest:sample.variants[[3,2,0][i]].variant_digest}));
  const prices = [{...records.CostEvidence,period:"continuation",attempt_id:"full"}];
  const packet = {...sample, checkpoint, attempts, prices};
  assert.equal((await loadEvidence(packet)).branch.size,3);
  await assert.rejects(loadEvidence({...packet, prices:[...prices,...prices]}));
  await assert.rejects(loadEvidence({...packet, attempts:[{...attempts[0], model_config_id:"different"},...attempts.slice(1)]}));
  await assert.rejects(loadEvidence({...packet, attempts:[{...attempts[0], starting_variant_digest:sample.variants[0].variant_digest}]}));
});

test("ordinary paired results need no draft and show only a linked staging pointer", async () => {
  const attempt = {...records.Attempt, arm:"baseline",checkpoint_id:null,starting_variant_digest:null};
  const second = {...attempt,attempt_id:"second",model_config_id:"candidate"};
  const report = {...records.Report,attempt_refs:[attempt.attempt_id,second.attempt_id]};
  const staging = {...records.StagingPointer,evidence_digest:report.report_digest};
  const packet = {task:records.PublicTask,attempts:[attempt,second],report,staging};
  const data = await loadEvidence(packet);
  assert.equal(data.selection,null);
  assert.equal(data.staging.revision,staging.revision);
  await assert.rejects(loadEvidence({...packet, report:{...report,attempt_refs:[]}}));
  await assert.rejects(loadEvidence({...packet, staging:{...staging,evidence_digest:attempt.task_digest}}));
});
