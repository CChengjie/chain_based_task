import fs from "node:fs";

const root = new URL("../compressed-chains/project-contract/", import.meta.url);
const read = (name) => fs.readFileSync(new URL(name, root), "utf8");
const contractFiles = [
  "city311-domain-contract.md",
  "city311-http-api-contract.md",
  "city311-system-specification.md",
  "external-systems-contract.md",
  "platform-boundaries.md",
  "runtime-and-delivery-contract.md",
];
const annotatedIds = contractFiles.flatMap((name) =>
  [...read(name).matchAll(/ID: ([A-Z]+-[0-9.]+)/g)].map((match) => match[1]),
);
const contractIds = new Set(annotatedIds);
const relationText = read("chain-relations.yaml");
const sliceText = read("effective-requirement-slices.yaml");
const chains = [...sliceText.matchAll(/^  - id: ([A-Z0-9-]+)$/gm)].map((m) => m[1]);
const allowedRelations = new Set([
  "INTRODUCES",
  "INHERITS",
  "EXTENDS",
  "SUPERSEDES",
  "DEPENDS_ON",
  "INTEGRATES",
  "REGRESSION_GATE",
  "FINAL_GATE",
]);
const selectors = [
  ...new Set(
    [...sliceText.matchAll(/(?:SYS|RUNTIME|PLATFORM|DOMAIN|HTTP|EXTERNAL)-[0-9.]+\*/g)].map(
      (match) => match[0],
    ),
  ),
];
const errors = [];

const ownerMatches = new Map();
let currentOwner = null;
for (const line of sliceText.split(/\r?\n/)) {
  const owner = line.match(/^  - owner_chain: ([A-Z0-9-]+)$/);
  if (owner) {
    currentOwner = owner[1];
    continue;
  }
  const selectorList = line.match(/^    selectors: \[(.*)\]$/);
  if (!selectorList || !currentOwner) continue;
  for (const selector of selectorList[1].split(", ")) {
    const prefix = selector.trim().slice(0, -1);
    for (const id of contractIds) {
      if (!id.startsWith(prefix)) continue;
      const owners = ownerMatches.get(id) ?? [];
      owners.push(currentOwner);
      ownerMatches.set(id, owners);
    }
  }
}

for (const selector of selectors) {
  const prefix = selector.slice(0, -1);
  if (![...contractIds].some((id) => id.startsWith(prefix))) {
    errors.push(`selector matches no provision: ${selector}`);
  }
}

for (const id of contractIds) {
  const owners = ownerMatches.get(id) ?? [];
  if (owners.length === 0) errors.push(`provision has no owner chain: ${id}`);
  if (owners.length > 1) errors.push(`provision has multiple owner chains: ${id} (${owners.join(", ")})`);
}

for (const match of relationText.matchAll(/^    relation: ([A-Z_]+)$/gm)) {
  if (!allowedRelations.has(match[1])) errors.push(`unknown relation: ${match[1]}`);
}

for (const match of relationText.matchAll(/^    (?:from_chain|to_chain): ([A-Z0-9-]+)$/gm)) {
  if (!chains.includes(match[1])) errors.push(`relation references unknown chain: ${match[1]}`);
}

if (annotatedIds.length !== 822 || contractIds.size !== 637) {
  errors.push(
    `expected 822 annotations and 637 unique provision IDs, found ${annotatedIds.length} annotations and ${contractIds.size} unique IDs`,
  );
}

if (errors.length) {
  console.error(errors.join("\n"));
  process.exit(1);
}

console.log(`contract slices valid: ${contractIds.size} provisions, ${selectors.length} selectors, ${chains.length} chains`);
