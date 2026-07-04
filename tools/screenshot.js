#!/usr/bin/env node
/**
 * Screenshot tool using Puppeteer + system Microsoft Edge
 * Usage:
 *   node tools/screenshot.js <url> [filename.png]           # viewport (1440x900)
 *   node tools/screenshot.js <url> [filename.png] --full    # full-page
 *   node tools/screenshot.js <url> [filename.png] --mobile  # iPhone 14
 *
 * Output goes to .tmp/screenshots/
 */

let puppeteer;
try {
  puppeteer = require('puppeteer');
} catch {
  // Fall back to global install
  const { execSync } = require('child_process');
  const globalRoot = execSync('npm root -g').toString().trim();
  puppeteer = require(require('path').join(globalRoot, 'puppeteer'));
}
const path = require('path');
const fs = require('fs');

const EDGE_PATH = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const OUTPUT_DIR = path.join(__dirname, '..', '.tmp', 'screenshots');

async function main() {
  const args = process.argv.slice(2);
  if (args.length === 0) {
    console.error('Usage: node tools/screenshot.js <url> [filename.png] [--full|--mobile]');
    process.exit(1);
  }

  const url = args[0];
  const flags = args.filter(a => a.startsWith('--'));
  const nonFlags = args.filter(a => !a.startsWith('--'));
  const filename = nonFlags[1] || 'screenshot.png';
  const fullPage = flags.includes('--full');
  const mobile = flags.includes('--mobile');

  fs.mkdirSync(OUTPUT_DIR, { recursive: true });
  const outputPath = path.join(OUTPUT_DIR, filename);

  const browser = await puppeteer.launch({
    executablePath: EDGE_PATH,
    headless: true,
    args: ['--no-sandbox', '--disable-setuid-sandbox'],
  });

  const page = await browser.newPage();

  if (mobile) {
    await page.emulate(puppeteer.KnownDevices['iPhone 14']);
  } else {
    await page.setViewport({ width: 1440, height: 900, deviceScaleFactor: 2 });
  }

  await page.goto(url, { waitUntil: 'networkidle2', timeout: 30000 });

  if (fullPage) {
    // Scroll to trigger any scroll-reveal animations
    await page.evaluate(async () => {
      await new Promise(resolve => {
        let totalHeight = 0;
        const distance = 300;
        const timer = setInterval(() => {
          window.scrollBy(0, distance);
          totalHeight += distance;
          if (totalHeight >= document.body.scrollHeight) {
            clearInterval(timer);
            window.scrollTo(0, 0);
            resolve();
          }
        }, 100);
      });
    });
    await new Promise(r => setTimeout(r, 500));
  }

  await page.screenshot({ path: outputPath, fullPage });
  await browser.close();

  console.log(`Screenshot saved: ${outputPath}`);
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
