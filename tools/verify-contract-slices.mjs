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
  [...read(name).matchAll(/ID: ([A-Z]+-[0-9.]+(?:\[[^\]]+\])?)/g)].map((match) => match[1]),
);
const contractIds = new Set(annotatedIds);
const parseInlineList = (value) => value
  .split(",")
  .map((item) => item.trim())
  .filter(Boolean)
  .map((item) => {
    const quoted = item.match(/^(["'])(.*)\1$/);
    return quoted ? quoted[2] : item;
  });
const expandSelector = (selector) => {
  const result = new Set();
  if (selector.endsWith("*")) {
    const prefix = selector.slice(0, -1);
    for (const id of contractIds) if (id.startsWith(prefix)) result.add(id);
  } else if (contractIds.has(selector)) {
    result.add(selector);
  }
  return result;
};
const relationText = read("chain-relations.yaml");
const sliceText = read("effective-requirement-slices.yaml");
const chains = [...sliceText.matchAll(/^  - id: ([A-Z0-9-]+)$/gm)].map((m) => m[1]);
const relationChains = [...relationText.matchAll(/^  - id: ([A-Z0-9-]+)$/gm)].map((m) => m[1]);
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
const selectorFields = /(?:selectors|introduced|extended|superseded|final_gate|source_contract_ids|target_contract_ids): \[(.*)\]$/gm;
const selectors = [
  ...new Set(
    [
      ...sliceText.matchAll(selectorFields),
      ...relationText.matchAll(selectorFields),
    ].flatMap((match) =>
      parseInlineList(match[1]).filter((value) =>
        /^(?:SYS|RUNTIME|PLATFORM|DOMAIN|HTTP|EXTERNAL)-/.test(value),
      ),
    ),
  ),
];
const errors = [];

if (new Set(chains).size !== chains.length) errors.push("duplicate chain ID in effective slices");
if (new Set(relationChains).size !== relationChains.length) errors.push("duplicate chain ID in relation graph");
if (chains.length !== relationChains.length || chains.some((id) => !relationChains.includes(id))) {
  errors.push("effective slices and relation graph do not contain the same chains");
}

const ownerMatches = new Map();
let currentOwner = null;
for (const line of sliceText.split(/\r?\n/)) {
  const owner = line.match(/^  - owner_chain: ([A-Z0-9-]+)$/);
  if (owner) {
    currentOwner = owner[1];
    if (!chains.includes(currentOwner)) errors.push(`owner rule references unknown chain: ${currentOwner}`);
    continue;
  }
  const selectorList = line.match(/^    selectors: \[(.*)\]$/);
  if (!selectorList || !currentOwner) continue;
  for (const selector of parseInlineList(selectorList[1])) {
    for (const id of expandSelector(selector)) {
      const owners = ownerMatches.get(id) ?? [];
      owners.push(currentOwner);
      ownerMatches.set(id, owners);
    }
  }
}

for (const selector of selectors) {
  if (!expandSelector(selector).size) {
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

const edgeIds = [...relationText.matchAll(/^  - id: ([a-z0-9-]+)$/gm)].map((m) => m[1]);
if (new Set(edgeIds).size !== edgeIds.length) errors.push("duplicate edge ID in relation graph");

const edges = [...relationText.matchAll(
  /  - id: ([a-z0-9-]+)\n    from_chain: ([A-Z0-9-]+)\n    to_chain: ([A-Z0-9-]+)\n    relation: ([A-Z_]+)/g,
)].map((m) => ({ id: m[1], from: m[2], to: m[3], relation: m[4] }));
const adjacency = new Map(chains.map((chain) => [chain, []]));
for (const edge of edges) {
  if (edge.from !== edge.to) adjacency.get(edge.from)?.push(edge.to);
}
const hasPath = (from, to) => {
  const pending = [from];
  const seen = new Set();
  while (pending.length) {
    const current = pending.shift();
    if (current === to) return true;
    if (seen.has(current)) continue;
    seen.add(current);
    pending.push(...(adjacency.get(current) ?? []));
  }
  return false;
};
const chainSection = sliceText.split("\nchains:\n")[1] ?? "";
const expandSelectors = (values) => {
  const result = new Set();
  for (const selector of parseInlineList(values)) {
    for (const id of expandSelector(selector)) result.add(id);
  }
  return result;
};
const relationSection = relationText.split("\nedges:\n")[1]?.split("\nnotes:\n")[0] ?? "";
for (const block of relationSection.trim().split(/(?:^- id: |\n  - id: )/m).filter(Boolean)) {
  const edge = block.match(/^([a-z0-9-]+)\n    from_chain: ([A-Z0-9-]+)\n    to_chain: ([A-Z0-9-]+)\n    relation: ([A-Z_]+)([\s\S]*)$/);
  if (!edge) {
    errors.push("malformed relation edge");
    continue;
  }
  const [, id, from, to, relation, body] = edge;
  const verification = body.match(/    verification_obligation: ([A-Z0-9_-]+)/)?.[1];
  if (!verification) errors.push(`edge has no verification obligation: ${id}`);
  if (from === to && !["FINAL_GATE", "INTEGRATES"].includes(relation)) {
    errors.push(`self-edge has invalid relation: ${id} (${relation})`);
  }
  if (body.includes("    contract_ids:")) errors.push(`legacy contract_ids field: ${id}`);
  for (const [field, expectedChain] of [["source_contract_ids", from], ["target_contract_ids", to]]) {
    const values = body.match(new RegExp(`^    ${field}: \\[(.*)\\]$`, "m"))?.[1];
    if (values === undefined) {
      errors.push(`edge missing ${field}: ${id}`);
      continue;
    }
    for (const selector of parseInlineList(values)) {
      if (selector === `${selector.split("-")[0]}-*`) errors.push(`namespace-only selector is invalid: ${id} ${selector}`);
      const selected = expandSelectors(selector);
      if (!selected.size) errors.push(`edge selector matches no provision: ${id} ${selector}`);
      for (const provision of selected) {
        const owners = ownerMatches.get(provision) ?? [];
        if (!owners.includes(expectedChain)) {
          errors.push(`${field} owner mismatch: ${id} ${provision} belongs to ${owners.join(",") || "none"}, expected ${expectedChain}`);
        }
      }
    }
  }
}
for (const block of chainSection.matchAll(/  - id: ([A-Z0-9-]+)([\s\S]*?)(?=\n  - id:|$)/g)) {
  const introduced = block[2].match(/^    introduced: \[(.*)\]$/m)?.[1] ?? "";
  const declared = expandSelectors(introduced);
  const owned = new Set([...ownerMatches].filter(([, owners]) => owners.includes(block[1])).map(([id]) => id));
  for (const id of owned) if (!declared.has(id)) errors.push(`owner provision omitted from introduced slice: ${id} (${block[1]})`);
  for (const id of declared) if (!owned.has(id)) errors.push(`introduced slice has non-owner provision: ${id} (${block[1]})`);
  const inherited = block[2].match(/^    inherited_from: \[(.*)\]$/m)?.[1] ?? "";
  for (const predecessor of parseInlineList(inherited)) {
    if (!hasPath(predecessor, block[1])) {
      errors.push(`inherited_from has no relation path: ${predecessor} -> ${block[1]}`);
    }
  }
}

for (const match of relationText.matchAll(/^    (?:from_chain|to_chain): ([A-Z0-9-]+)$/gm)) {
  if (!chains.includes(match[1])) errors.push(`relation references unknown chain: ${match[1]}`);
}

if (annotatedIds.length !== 986 || contractIds.size !== 986) {
  errors.push(
    `expected 986 annotations and 986 unique provision IDs, found ${annotatedIds.length} annotations and ${contractIds.size} unique IDs`,
  );
}

if (errors.length) {
  console.error(errors.join("\n"));
  process.exit(1);
}

console.log(`contract slices valid: ${contractIds.size} provisions, ${selectors.length} selectors, ${chains.length} chains`);
