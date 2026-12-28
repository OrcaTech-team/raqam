#!/usr/bin/env node
/**
 * Builds docs/banner.html and docs/terminal.html from the real CLI output.
 * Screenshot them with headless Chrome (see the commands in the README).
 */
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const ROOT = path.resolve(import.meta.dirname, '..');
const DOCS = path.join(ROOT, 'docs');
const CLI = path.join(ROOT, 'src', 'cli.js');

const run = (args) => execFileSync(process.execPath, [CLI, ...args], { cwd: ROOT, encoding: 'utf8' });
const escape = (value) => value.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

const FONT = "'JetBrains Mono', 'DejaVu Sans Mono', monospace";
const ARABIC = "'Noto Naskh Arabic', 'Amiri', 'DejaVu Sans', serif";

const sample = run(['1500.75', '--currency', 'EGP']).trim();
const currencies = ['EGP', 'SAR', 'AED', 'USD']
  .map((code) => {
    const words = run(['1234', '--currency', code]).trim();
    return `<div class="chip"><b>${code}</b><span>${escape(words)}</span></div>`;
  })
  .join('\n      ');

const banner = `<!doctype html><meta charset="utf-8">
<style>
  html, body { margin: 0; background: #0F0F14; }
  .wrap { width: 1600px; height: 600px; position: relative; overflow: hidden; font-family: ${FONT}; color: #F4F7FA; }
  .glow { position: absolute; width: 900px; height: 900px; right: -220px; top: -300px; border-radius: 50%;
          background: radial-gradient(circle, rgba(31,111,165,.45), rgba(15,15,20,0) 65%); }
  .grid { position: absolute; inset: 0; background-image: linear-gradient(rgba(31,111,165,.10) 1px, transparent 1px),
          linear-gradient(90deg, rgba(31,111,165,.10) 1px, transparent 1px); background-size: 60px 60px; opacity: .5; }
  .inner { position: relative; padding: 64px 80px; display: flex; gap: 60px; }
  .left { width: 900px; }
  .brand { display: flex; align-items: center; gap: 18px; }
  .brand img { width: 70px; height: 70px; background: #F4F7FA; border-radius: 14px; padding: 6px; }
  .name { font-size: 88px; font-weight: 800; letter-spacing: -.02em; line-height: 1; }
  .name span { color: #4EA3DA; }
  .ar { font-family: ${ARABIC}; font-size: 52px; color: #9FB3C4; margin-top: 2px; }
  .tag { margin-top: 24px; font-size: 25px; color: #C6D3DE; line-height: 1.35; }
  .sample { margin-top: 30px; display: flex; align-items: center; gap: 16px; background: rgba(31,111,165,.16);
            border: 1px solid rgba(78,163,218,.35); border-radius: 14px; padding: 16px 24px; width: 860px; box-sizing: border-box; }
  .sample .num { color: #4EA3DA; font-size: 28px; font-weight: 700; }
  .sample .arrow { color: #57C08A; font-size: 24px; }
  .sample .words { font-family: ${ARABIC}; font-size: 26px; color: #F4F7FA; direction: rtl; flex: 1; min-width: 0; text-align: right; }
  .right { padding-top: 12px; display: flex; flex-direction: column; gap: 12px; width: 520px; }
  .chip { display: flex; align-items: center; gap: 14px; background: rgba(255,255,255,.04);
          border: 1px solid rgba(78,163,218,.22); border-radius: 12px; padding: 12px 16px; box-sizing: border-box; }
  .chip b { color: #4EA3DA; font-size: 15px; letter-spacing: .1em; }
  .chip span { font-family: ${ARABIC}; direction: rtl; text-align: right; font-size: 18px; color: #E6EDF3; flex: 1; min-width: 0; }
  .foot { position: absolute; bottom: 42px; left: 80px; display: flex; align-items: center; gap: 14px;
          font-size: 19px; letter-spacing: .14em; color: #7A8B99; text-transform: uppercase; }
  .foot b { color: #F4F7FA; letter-spacing: .06em; }
</style>
<div class="wrap">
  <div class="grid"></div>
  <div class="glow"></div>
  <div class="inner">
    <div class="left">
      <div class="brand">
        <img src="mark.png" alt="OrcaTech">
        <div>
          <div class="name">raqam<span>.</span></div>
          <div class="ar">رقم</div>
        </div>
      </div>
      <div class="tag">Arabic numbers to words for invoices, cheques and receipts — with the right grammar.</div>
      <div class="sample">
        <span class="num">1500.75</span>
        <span class="arrow">→</span>
        <span class="words">${escape(sample)}</span>
      </div>
    </div>
    <div class="right">
      ${currencies}
    </div>
  </div>
  <div class="foot"><b>ORCATECH</b> · orcatech.online · MIT</div>
</div>`;

const csv = run(['--file', path.join(ROOT, 'fixtures', 'invoices.csv'), '--column', 'total', '--currency', 'EGP', '--checks']);
const [headerLine, ...rowLines] = csv.trimEnd().split('\n');
const header = headerLine.split(',');
const idIndex = header.indexOf('id');
const totalIndex = header.indexOf('total');
const wordsIndex = header.indexOf('tafqeet');

const rows = rowLines
  .map((line) => {
    const fields = line.split(',');
    return `<div class="row"><span class="muted">${escape(fields[idIndex])}</span><span>${escape(fields[totalIndex])}</span><span class="ar">${escape(fields[wordsIndex])}</span></div>`;
  })
  .join('\n  ');

const terminal = `<!doctype html><meta charset="utf-8">
<style>
  html, body { margin: 0; background: #0F0F14; }
  body { padding: 34px; }
  .window { background: #0F0F14; border: 1px solid #1F2A33; border-radius: 14px; overflow: hidden; box-shadow: 0 24px 60px rgba(0,0,0,.45); }
  .bar { display: flex; align-items: center; gap: 8px; padding: 12px 16px; background: #131820; border-bottom: 1px solid #1F2A33; }
  .dot { width: 11px; height: 11px; border-radius: 50%; }
  .title { margin-left: 12px; color: #7A8B99; font: 13px ${FONT}; }
  .body { padding: 22px 24px 26px; font: 15px/1.9 ${FONT}; color: #E6EDF3; }
  .cmd { margin-bottom: 10px; }
  .prompt { color: #57C08A; }
  .muted { color: #7A8B99; }
  .ar { font-family: ${ARABIC}; direction: rtl; text-align: right; font-size: 17px; }
  .row { display: grid; grid-template-columns: 64px 80px 1fr; gap: 14px; align-items: baseline; }
  .head { display: grid; grid-template-columns: 64px 80px 1fr; gap: 14px; color: #7A8B99; }
  .head .ar { font-family: ${FONT}; font-size: 13px; }
</style>
<div class="window">
  <div class="bar">
    <span class="dot" style="background:#E06C63"></span>
    <span class="dot" style="background:#D8A657"></span>
    <span class="dot" style="background:#57C08A"></span>
    <span class="title">raqam · invoices.csv</span>
  </div>
  <div class="body">
    <div class="cmd"><span class="prompt">$</span> raqam --file invoices.csv --column total --currency EGP --checks</div>
    <div class="head"><span>id</span><span>total</span><span class="ar">tafqeet</span></div>
  ${rows}
  </div>
</div>`;

fs.writeFileSync(path.join(DOCS, 'banner.html'), banner);
fs.writeFileSync(path.join(DOCS, 'terminal.html'), terminal);
console.log('wrote docs/banner.html and docs/terminal.html');
