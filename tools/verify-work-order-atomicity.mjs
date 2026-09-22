#!/usr/bin/env node

import fs from "node:fs";
import path from "node:path";

const episodesRoot = path.join(process.cwd(), "specification-first", "episodes");
const workOrders = fs
  .readdirSync(episodesRoot, { withFileTypes: true })
  .filter((entry) => entry.isDirectory())
  .map((entry) => path.join(episodesRoot, entry.name, "R", "work-order.md"))
  .filter((file) => fs.existsSync(file))
  .sort();

const normativeVerb = /\b(?:MUST(?: NOT)?|MAY)\b/g;
const failures = [];
let provisionCount = 0;
let subprovisionCount = 0;
let keyedTableCount = 0;

function verbCount(value) {
  return (value.match(normativeVerb) ?? []).length;
}

for (const file of workOrders) {
  const source = fs.readFileSync(file, "utf8");
  const starts = [...source.matchAll(/^\*\*(\d+\.\d+)\*\* /gm)];

  for (let index = 0; index < starts.length; index += 1) {
    provisionCount += 1;
    const start = starts[index];
    const end = starts[index + 1]?.index ?? source.length;
    const body = source.slice(start.index + start[0].length, end);
    const location = `${path.relative(process.cwd(), file)}:${start[1]}`;
    const children = [...body.matchAll(/^\*\*\(([a-z])\)\*\* /gm)];

    if (body.includes("\n|") && !body.includes("Each row is independently addressable")) {
      failures.push(`${location} has a normative table without independently addressable rows`);
    } else if (body.includes("\n|")) {
      keyedTableCount += 1;
    }

    if (children.length === 0) {
      if (verbCount(body) > 1) {
        failures.push(`${location} contains multiple normative verbs without atomic subprovisions`);
      }
      continue;
    }

    const expectedLetters = children.map((_, childIndex) =>
      String.fromCharCode("a".charCodeAt(0) + childIndex),
    );
    const actualLetters = children.map((child) => child[1]);
    if (actualLetters.join("") !== expectedLetters.join("")) {
      failures.push(`${location} has a non-contiguous subprovision sequence`);
    }

    const introduction = body.slice(0, children[0].index);
    if (verbCount(introduction) > 1) {
      failures.push(`${location} has a compound normative introduction`);
    }

    for (let childIndex = 0; childIndex < children.length; childIndex += 1) {
      subprovisionCount += 1;
      const child = children[childIndex];
      const childEnd = children[childIndex + 1]?.index ?? body.length;
      const childBody = body.slice(child.index + child[0].length, childEnd);
      if (verbCount(childBody) > 1) {
        failures.push(`${location}(${child[1]}) contains multiple normative verbs`);
      }
    }
  }
}

if (failures.length > 0) {
  console.error(failures.join("\n"));
  process.exitCode = 1;
} else {
  console.log(
    `work-order atomicity valid: ${provisionCount} provisions, ${subprovisionCount} lettered atoms, ${keyedTableCount} keyed tables`,
  );
}
