const asciiKey = /^[A-Za-z0-9._:-]+(?![\s\S])/;
const unpairedSurrogate = /[\uD800-\uDFFF]/u;

export function canonicalJson(value: unknown): string {
  if (value === null || typeof value === "boolean") {
    return JSON.stringify(value);
  }
  if (typeof value === "string" && !unpairedSurrogate.test(value)) {
    return JSON.stringify(value);
  }
  if (typeof value === "number" && Number.isSafeInteger(value)) {
    return JSON.stringify(value);
  }
  if (Array.isArray(value)) {
    return `[${Array.from(value, canonicalJson).join(",")}]`;
  }
  if (value !== null && typeof value === "object") {
    const prototype = Object.getPrototypeOf(value);
    if (prototype === null || prototype === Object.prototype) {
      const record = value as Record<string, unknown>;
      const fields = Object.keys(record).sort().map((key) => {
        if (!asciiKey.test(key)) {
          throw new TypeError("Canonical JSON keys must be nonempty ASCII identifiers");
        }
        return `${JSON.stringify(key)}:${canonicalJson(record[key])}`;
      });
      return `{${fields.join(",")}}`;
    }
  }
  throw new TypeError("Canonical JSON accepts scalars, lists and objects with safe integer numbers");
}

export async function canonicalDigest(value: unknown): Promise<string> {
  const bytes = new TextEncoder().encode(canonicalJson(value));
  const digest = await globalThis.crypto.subtle.digest("SHA-256", bytes);
  const hex = Array.from(new Uint8Array(digest), (byte) => byte.toString(16).padStart(2, "0")).join("");
  return `sha256:${hex}`;
}
