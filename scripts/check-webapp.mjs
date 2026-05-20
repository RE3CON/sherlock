#!/usr/bin/env node
import { readFileSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';

const files = ['index.html', 'docs/index.html'];
const required = [
  'RE3CON Sherlock Operator GUI',
  'Run Builder',
  'Source Filters',
  'Artifacts',
  'Report Builder',
  'Compliance',
  'https://re3con.github.io/sherlock/',
  'manual-run.yml'
];

let errors = 0;

for (const file of files) {
  const path = resolve(process.cwd(), file);
  if (!existsSync(path)) {
    console.error(`missing: ${file}`);
    errors += 1;
    continue;
  }

  const text = readFileSync(path, 'utf8');
  for (const item of required) {
    if (!text.includes(item)) {
      console.error(`${file}: missing ${item}`);
      errors += 1;
    }
  }
}

if (errors > 0) {
  console.error(`webapp check failed with ${errors} error(s)`);
  process.exit(1);
}

console.log('webapp check passed');
