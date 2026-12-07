#!/usr/bin/env node
/**
 * Turns a thesis PDF into the page images the flipbook shows.
 *
 *   node scripts/render-thesis.mjs <pdf> <lang>
 *
 * Writes public/thesis/<lang>/NNN.webp (one per page), copies the PDF to
 * public/thesis/<lang>/thesis.pdf and writes src/data/thesis-<lang>.json with the
 * page count and size. Needs `pdftoppm` (poppler) on PATH; sharp comes with Astro.
 */
import { execFileSync } from 'node:child_process';
import { copyFileSync, mkdirSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import sharp from 'sharp';

const [pdf, lang] = process.argv.slice(2);
if (!pdf || !lang) {
  console.error('usage: node scripts/render-thesis.mjs <pdf> <lang>');
  process.exit(1);
}

const WIDTH = 1000; // px per page: sharp on a ~500 css-px page at 2x
const root = resolve(import.meta.dirname, '..');
const outDir = join(root, 'public/thesis', lang);
const tmp = mkdtempSync(join(tmpdir(), 'thesis-'));

rmSync(outDir, { recursive: true, force: true });
mkdirSync(outDir, { recursive: true });

execFileSync('pdftoppm', [
  '-png',
  '-scale-to-x',
  String(WIDTH),
  '-scale-to-y',
  '-1',
  pdf,
  join(tmp, 'p'),
]);
const pngs = readdirSync(tmp)
  .filter((f) => f.endsWith('.png'))
  .sort();

let height = 0;
for (const [i, f] of pngs.entries()) {
  const img = sharp(join(tmp, f));
  const meta = await img.metadata();
  height = meta.height ?? height;
  await img.webp({ quality: 80 }).toFile(join(outDir, `${String(i + 1).padStart(3, '0')}.webp`));
}
rmSync(tmp, { recursive: true, force: true });

copyFileSync(pdf, join(outDir, 'thesis.pdf'));
mkdirSync(join(root, 'src/data'), { recursive: true });
writeFileSync(
  join(root, `src/data/thesis-${lang}.json`),
  JSON.stringify({ pages: pngs.length, width: WIDTH, height }, null, 2) + '\n',
);
console.log(`${lang}: ${pngs.length} pages, ${WIDTH}x${height}`);
