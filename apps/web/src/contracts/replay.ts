import { Ajv2020 } from "ajv/dist/2020.js";
import schema from "./replay-v1.schema.json" with { type: "json" };
import type { ReplayRecords } from "./replay-v1.generated";

const validator = new Ajv2020({ ownProperties: true });
validator.addSchema(schema);

export type { ReplayRecords };

export function parseReplayRecord<K extends keyof ReplayRecords>(
  name: K,
  value: unknown,
): ReplayRecords[K] {
  const validate = validator.getSchema(`${schema.$id}#/$defs/${name}`);
  if (!validate?.(value)) {
    throw new TypeError(`Invalid v1 ${name} record: ${validator.errorsText(validate?.errors)}`);
  }

  const record = value as ReplayRecords[K];
  const identity = name === "PatchVariant"
    ? (record as ReplayRecords["PatchVariant"]).identity
    : name === "VariantIdentity"
      ? (record as ReplayRecords["VariantIdentity"])
      : undefined;
  if (identity?.group_ids.some((id, index, ids) => index > 0 && ids[index - 1] >= id)) {
    throw new TypeError("Group IDs must be unique and in ascending ASCII order");
  }
  return record;
}
