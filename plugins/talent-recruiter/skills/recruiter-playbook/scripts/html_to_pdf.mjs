#!/usr/bin/env node
/**
 * html_to_pdf.mjs — Standalone HTML -> PDF renderer for Hat C (third-party CVs)
 * and custom ATS HTML outputs. Reuses career-ops' bundled Playwright/Chromium
 * without reading or writing ANY file inside career-ops (strict data isolation).
 *
 * Usage:
 *   node html_to_pdf.mjs <input.html> <output.pdf> [--paper a4|letter]
 */

import { existsSync, mkdirSync, statSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

function loadPlaywright() {
  const candidates = [
    process.env.CAREER_OPS_PROJECT_ROOT
      ? resolve(process.env.CAREER_OPS_PROJECT_ROOT, 'package.json')
      : null,
    resolve('C:\\Users\\aliff\\dev\\career-ops\\package.json'),
  ].filter(Boolean);

  for (const pkgPath of candidates) {
    if (existsSync(pkgPath)) {
      try {
        const req = createRequire(pkgPath);
        return req('playwright');
      } catch {
        // try next
      }
    }
  }
  const reqHere = createRequire(import.meta.url);
  return reqHere('playwright');
}

function parseArgs(argv) {
  const pos = [];
  let paper = 'a4';
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === '--paper' && i + 1 < argv.length) {
      paper = argv[++i].toLowerCase();
    } else if (arg.startsWith('--paper=')) {
      paper = arg.slice('--paper='.length).toLowerCase();
    } else if (arg === '-h' || arg === '--help') {
      console.log('Usage: node html_to_pdf.mjs <input.html> <output.pdf> [--paper a4|letter]');
      process.exit(0);
    } else {
      pos.push(arg);
    }
  }
  if (pos.length < 2) {
    console.error('Error: Expected <input.html> <output.pdf> [--paper a4|letter]');
    process.exit(2);
  }
  if (paper !== 'a4' && paper !== 'letter') {
    console.error(`Error: Unsupported --paper "${paper}" (use a4 or letter)`);
    process.exit(2);
  }
  return { inputPath: resolve(pos[0]), outputPath: resolve(pos[1]), paper };
}

async function main() {
  const { inputPath, outputPath, paper } = parseArgs(process.argv.slice(2));
  if (!existsSync(inputPath)) {
    console.error(`Error: Input HTML not found: ${inputPath}`);
    process.exit(2);
  }

  mkdirSync(dirname(outputPath), { recursive: true });
  const { chromium } = loadPlaywright();
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage();
    await page.goto(pathToFileURL(inputPath).href, { waitUntil: 'networkidle' });
    await page.pdf({
      path: outputPath,
      format: paper === 'letter' ? 'Letter' : 'A4',
      printBackground: true,
      preferCSSPageSize: true,
    });
  } finally {
    await browser.close();
  }

  const size = statSync(outputPath).size;
  console.log(JSON.stringify({ ok: true, input: inputPath, output: outputPath, paper, bytes: size }));
}

main().catch((err) => {
  console.error(`Error: ${err && err.message ? err.message : String(err)}`);
  process.exit(2);
});
