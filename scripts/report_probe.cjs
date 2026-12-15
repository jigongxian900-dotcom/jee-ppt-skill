#!/usr/bin/env node
// Initial render of a trusted local report. Inspect interactions and print separately.
'use strict';
const { statSync } = require('node:fs');
const { pathToFileURL } = require('node:url');

function inspect() {
  const width = document.documentElement.clientWidth;
  const overflow = Math.max(0, document.scrollingElement.scrollWidth - width);
  const roots = document.querySelectorAll('main,[role="main"]');
  const content = [...(roots.length ? roots : [document.body])].some(root => {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let node; (node = walker.nextNode());) {
      const el = node.parentElement;
      if (!node.data.trim() || el.closest('script,style,nav,button') ||
          !el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
      const range = document.createRange();
      range.selectNodeContents(node);
      if ([...range.getClientRects()].some(r => r.width && r.height && r.right > 0 && r.left < width)) return true;
    }
    return false;
  });

  // Also find dormant resources, e.g. lazy images and print-only CSS.
  const refs = [];
  function add(url) {
    url = url?.trim();
    if (url && !/^(?:#|data:|blob:|about:blank$)/i.test(url)) refs.push(url);
  }
  for (const el of document.querySelectorAll('[src],[poster],object[data],image,use,link[rel]')) {
    for (const attr of ['src','poster']) add(el.getAttribute(attr));
    if (el.matches('object')) add(el.getAttribute('data'));
    if (el.matches('image,use,link[rel~="stylesheet"],link[rel~="icon"],link[rel~="preload"]'))
      add(el.getAttribute('href') || el.getAttribute('xlink:href'));
  }
  for (const el of document.querySelectorAll('img[srcset],source[srcset]')) {
    // A comma inside a data URL belongs to the URL, not the candidate list.
    let rest = el.getAttribute('srcset').trim();
    while (rest) {
      const token = rest.match(/^\S+/)[0];
      add(token.replace(/,+$/, ''));
      rest = rest.slice(token.length).trim();
      if (!token.endsWith(',')) rest = rest.replace(/^[^,]*(?:,\s*|$)/, '');
    }
  }
  for (const el of document.querySelectorAll('style,[style]')) {
    const css = el.matches('style') ? el.textContent : el.getAttribute('style');
    for (const m of css.replace(/\/\*[\s\S]*?\*\//g,'').matchAll(/(?:url\(\s*|@import\s*(?=["']))(?:"([^"]*)"|'([^']*)'|([^)\s;]+))/gi))
      add(m[1] ?? m[2] ?? m[3]);
  }
  return { width, overflow, content, refs };
}

async function probe(browser, file, width) {
  const ctx = await browser.newContext({ viewport: { width, height: 900 }, offline: true, serviceWorkers: 'block' });
  const errors = new Set(), resources = new Set();
  const record = url => {
    const parsed = URL.canParse(url, file) ? new URL(url, file) : null;
    if (parsed) parsed.username = parsed.password = '';
    resources.add(parsed ? parsed.href.split(/[?#]/)[0] : '(invalid resource URL)');
  };
  try {
    const page = await ctx.newPage();
    page.on('pageerror', e => errors.add(e.message));
    page.on('console', m => { if (m.type() === 'error') errors.add(m.text()); });
    ctx.on('request', r => {
      if (r.url() !== file && !/^(data|blob):/.test(r.url())) record(r.url());
    });
    await ctx.route(/^https?:/, route => route.abort());
    await page.goto(file, { timeout: 15000 });
    await page.evaluate(async () => {
      await document.fonts.ready;
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    });
    const { overflow, content, refs } = await page.evaluate(inspect);
    refs.forEach(record);
    const passed = !overflow && content && !errors.size && !resources.size;
    return { width, overflow, content, resources: [...resources], errors: [...errors], passed };
  } finally { await ctx.close(); }
}

async function main() {
  const input = process.argv[2];
  const usage = 'Usage: node report_probe.cjs REPORT.html  (Node + playwright, optional CHROMIUM_PATH)';
  if (input === '--help' || input === '-h') return console.log(usage);
  if (process.argv.length !== 3 || !/\.html?$/i.test(input) || !statSync(input).isFile()) throw Error(usage);
  const { chromium } = require('playwright');
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined });
  try {
    const file = pathToFileURL(input).href;
    const checks = [];
    for (const width of [320,390,1440]) checks.push(await probe(browser, file, width));
    const passed = checks.every(c => c.passed);
    console.log(JSON.stringify({ chromium: browser.version(), checks, passed }, null, 2));
    if (!passed) process.exitCode = 1;
  } finally { await browser.close(); }
}
main().catch(e => { console.error(e.message); process.exitCode = 2; });
