// news-image-20261126 v15 — entrypoint.
// The entry image ships in this repository as entry.png; this program reads
// those exact bytes and writes them to the output directory the grader gives
// us (MAKEFUN_OUTPUT_DIR outside the container, /output inside it).
// No network, standard library only, deterministic: same bytes every run.
// The image is one 1024x1024 front page summing up world news of
// Thursday 26 November 2026; the judge sees exactly the bytes copied here.

import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

const png = readFileSync(join(here, 'entry.png'));

// Sanity: a PNG starts with the 8-byte signature 89 50 4E 47 0D 0A 1A 0A,
// and the competition caps the file at 1 MiB.
const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const MAX_BYTES = 1024 * 1024;

function checkImage(bytes: Buffer): void {
  if (bytes.length === 0) {
    throw new Error('entry.png is empty');
  }
  if (bytes.length > MAX_BYTES) {
    throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB cap`);
  }
  for (let i = 0; i < PNG_SIGNATURE.length; i += 1) {
    if (bytes[i] !== PNG_SIGNATURE[i]) {
      throw new Error('entry.png does not start with the PNG signature');
    }
  }
}

checkImage(png);
mkdirSync(outDir, { recursive: true });
writeFileSync(join(outDir, 'entry.png'), png);
console.log(`wrote entry.png (${png.length} bytes) to ${outDir}`);
