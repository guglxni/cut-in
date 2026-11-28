import { readFile, writeFile } from "node:fs/promises";
import { compile } from "json-schema-to-typescript";

const schemaFile = new URL("../src/contracts/replay-v1.schema.json", import.meta.url);
const outputFile = new URL("../src/contracts/replay-v1.generated.ts", import.meta.url);
const schema = JSON.parse(await readFile(schemaFile, "utf8"));
const content = await compile(schema, "ReplayRecords", {
  bannerComment: "// Generated from replay-v1.schema.json. Edit the Python records instead.",
  unreachableDefinitions: false,
});

if (process.argv.includes("--check")) {
  if (await readFile(outputFile, "utf8") !== content) {
    throw new Error("Generated replay contract types are stale");
  }
} else {
  await writeFile(outputFile, content);
}
