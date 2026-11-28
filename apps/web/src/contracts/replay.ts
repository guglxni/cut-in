import { Ajv2020 } from "ajv/dist/2020.js";
import schema from "./replay-v1.schema.json" with { type: "json" };
import type { ReplayRecords } from "./replay-v1.generated";
import { canonicalDigest } from "./canonical.ts";

const validator = new Ajv2020({ ownProperties: true });
validator.addSchema(schema);

export type { ReplayRecords };

function checkGroups(identity: ReplayRecords["VariantIdentity"]): void {
  if (identity.group_ids.some((id, index, ids) => index > 0 && ids[index - 1] >= id)) {
    throw new TypeError("Group IDs must be unique and in ascending ASCII order");
  }
}

function checkProbes(probes: readonly { probe_id: string }[]): void {
  if (new Set(probes.map((probe) => probe.probe_id)).size !== probes.length) {
    throw new TypeError("Probe IDs must be unique within a record");
  }
}

async function checkRelationships(name: keyof ReplayRecords, record: ReplayRecords[keyof ReplayRecords]): Promise<void> {
  switch (name) {
    case "ProbeSuite":
      checkProbes((record as ReplayRecords["ProbeSuite"]).probes);
      return;
    case "VariantIdentity":
      checkGroups(record as ReplayRecords["VariantIdentity"]);
      return;
    case "PatchVariant": {
      const variant = record as ReplayRecords["PatchVariant"];
      checkGroups(variant.identity);
      checkProbes(variant.probes);
      if (await canonicalDigest(variant.identity) !== variant.variant_digest) {
        throw new TypeError("Variant digest does not match its canonical identity");
      }
      return;
    }
    case "Selection": {
      const selection = record as ReplayRecords["Selection"];
      if (selection.tested_variants > selection.scheduled_variants) {
        throw new TypeError("Tested variants cannot exceed scheduled variants");
      }
      if (selection.result.status === "selected" && selection.tested_variants === 0) {
        throw new TypeError("Selecting a variant requires a measured trial");
      }
      return;
    }
    case "Attempt": {
      const attempt = record as ReplayRecords["Attempt"];
      if (attempt.arm === "baseline") {
        if (attempt.checkpoint_id !== null || attempt.starting_variant_digest !== null) {
          throw new TypeError("Baseline attempts use an independent start");
        }
      } else if (attempt.checkpoint_id === null || attempt.starting_variant_digest === null) {
        throw new TypeError("A continuation requires a checkpoint and starting variant");
      }
      return;
    }
    case "Report": {
      const report = record as ReplayRecords["Report"];
      if (report.complete_cases > report.eligible_cases || report.eligible_cases > report.scheduled_cases) {
        throw new TypeError("Report coverage must satisfy complete <= eligible <= scheduled");
      }
      return;
    }
  }
}

export async function parseReplayRecord<K extends keyof ReplayRecords>(
  name: K,
  value: unknown,
): Promise<ReplayRecords[K]> {
  const validate = validator.getSchema(`${schema.$id}#/$defs/${name}`);
  if (!validate?.(value)) {
    throw new TypeError(`Invalid v1 ${name} record: ${validator.errorsText(validate?.errors)}`);
  }

  const record = structuredClone(value) as ReplayRecords[K];
  await checkRelationships(name, record);
  return record;
}
