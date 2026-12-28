import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { tafqeet, numberToWords, nounForm, parseAmount, CURRENCIES } from '../src/raqam.js';

const CLI = path.resolve(import.meta.dirname, '..', 'src', 'cli.js');

test('integers below one hundred', () => {
  const cases = [
    [0, 'صفر'],
    [1, 'واحد'],
    [2, 'اثنان'],
    [9, 'تسعة'],
    [10, 'عشرة'],
    [11, 'أحد عشر'],
    [12, 'اثنا عشر'],
    [19, 'تسعة عشر'],
    [20, 'عشرون'],
    [21, 'واحد وعشرون'],
    [40, 'أربعون'],
    [99, 'تسعة وتسعون'],
  ];
  for (const [value, expected] of cases) assert.equal(numberToWords(value), expected, String(value));
});

test('hundreds and scales', () => {
  const cases = [
    [100, 'مئة'],
    [200, 'مئتان'],
    [300, 'ثلاثمئة'],
    [999, 'تسعمئة وتسعة وتسعون'],
    [1000, 'ألف'],
    [2000, 'ألفان'],
    [3000, 'ثلاثة آلاف'],
    [11000, 'أحد عشر ألفًا'],
    [100000, 'مئة ألف'],
    [1000000, 'مليون'],
    [2000000, 'مليونان'],
    [3000000, 'ثلاثة ملايين'],
    [1000000000, 'مليار'],
    [1234567, 'مليون ومئتان وأربعة وثلاثون ألفًا وخمسمئة وسبعة وستون'],
  ];
  for (const [value, expected] of cases) assert.equal(numberToWords(value), expected, String(value));
});

test('the counted noun takes the right form', () => {
  const forms = { singular: 'جنيه', dual: 'جنيهان', plural: 'جنيهات', accusative: 'جنيهًا' };
  assert.equal(nounForm(1, forms), 'جنيه واحد');
  assert.equal(nounForm(2, forms), 'جنيهان');
  assert.equal(nounForm(3, forms), 'جنيهات');
  assert.equal(nounForm(10, forms), 'جنيهات');
  assert.equal(nounForm(11, forms), 'جنيهًا');
  assert.equal(nounForm(99, forms), 'جنيهًا');
  assert.equal(nounForm(100, forms), 'جنيه');
  assert.equal(nounForm(1000, forms), 'جنيه');
});

test('amounts with a currency', () => {
  const cases = [
    [0, 'صفر جنيه مصري'],
    [1, 'جنيه مصري واحد'],
    [2, 'جنيهان مصريان'],
    [3, 'ثلاثة جنيهات مصرية'],
    [11, 'أحد عشر جنيهًا مصريًا'],
    [25, 'خمسة وعشرون جنيهًا مصريًا'],
    [100, 'مئة جنيه مصري'],
    [200, 'مئتا جنيه مصري'],
    [1000, 'ألف جنيه مصري'],
    [2000, 'ألفا جنيه مصري'],
    [3000, 'ثلاثة آلاف جنيه مصري'],
    [1234, 'ألف ومئتان وأربعة وثلاثون جنيهًا مصريًا'],
    [11000, 'أحد عشر ألف جنيه مصري'],
    [1000000, 'مليون جنيه مصري'],
    [1500.75, 'ألف وخمسمئة جنيه مصري وخمسة وسبعون قرشًا'],
    [0.5, 'خمسون قرشًا'],
    [1.01, 'جنيه مصري واحد وقرش واحد'],
  ];
  for (const [amount, expected] of cases) assert.equal(tafqeet(amount, { currency: 'EGP' }), expected, String(amount));
});

test('each currency has its own forms', () => {
  assert.equal(tafqeet(3, { currency: 'SAR' }), 'ثلاثة ريالات سعودية');
  assert.equal(tafqeet(2, { currency: 'AED' }), 'درهمان إماراتيان');
  assert.equal(tafqeet(25.25, { currency: 'AED' }), 'خمسة وعشرون درهمًا إماراتيًا وخمسة وعشرون فلسًا');
  assert.equal(tafqeet(11, { currency: 'USD' }), 'أحد عشر دولارًا أمريكيًا');
  assert.equal(tafqeet(1, { currency: 'SAR' }), 'ريال سعودي واحد');
  for (const code of Object.keys(CURRENCIES)) assert.ok(CURRENCIES[code].sub.singular);
});

test('cheque wording wraps the result', () => {
  assert.equal(tafqeet(1500.75, { currency: 'EGP', checks: true }), 'فقط ألف وخمسمئة جنيه مصري وخمسة وسبعون قرشًا لا غير');
});

test('rounding never produces one hundred piastres', () => {
  assert.equal(tafqeet(10.999), 'أحد عشر جنيهًا مصريًا');
});

test('amounts are read with Arabic-Indic digits and separators', () => {
  assert.equal(parseAmount('٢٥٠٠'), 2500);
  assert.equal(parseAmount('1,500.75'), 1500.75);
  assert.equal(parseAmount('1 500٫5'), 1500.5);
  assert.throws(() => parseAmount('abc'), /not an amount/);
});

test('bad input is rejected with a clear message', () => {
  assert.throws(() => tafqeet(-1), /negative/);
  assert.throws(() => tafqeet(10, { currency: 'XYZ' }), /unknown currency/);
  assert.throws(() => numberToWords(1.5), /non-negative integer/);
});

test('the CLI prints one line per amount and JSON on request', () => {
  const plain = execFileSync(process.execPath, [CLI, '1500.75', '--currency', 'EGP'], { encoding: 'utf8' }).trim();
  assert.equal(plain, 'ألف وخمسمئة جنيه مصري وخمسة وسبعون قرشًا');

  const json = JSON.parse(
    execFileSync(process.execPath, [CLI, '2500', '--currency', 'SAR', '--json'], { encoding: 'utf8' })
  );
  assert.equal(json.currency, 'SAR');
  assert.equal(json.text, 'ألفان وخمسمئة ريال سعودي');
});

test('the CLI turns a CSV column into a tafqeet column', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'tafqeet-'));
  const input = path.join(dir, 'in.csv');
  const output = path.join(dir, 'out.csv');
  fs.writeFileSync(input, 'id,total\n1,1500.75\n2,250\n3,oops\n');
  const run = spawnSync(process.execPath, [CLI, '--file', input, '--column', 'total', '--out', output, '--json'], {
    encoding: 'utf8',
  });
  assert.equal(run.status, 1, 'a row that is not an amount makes the command exit 1');
  const report = JSON.parse(run.stdout);
  assert.equal(report.rows, 3);
  assert.equal(report.errors.length, 1);
  const lines = fs.readFileSync(output, 'utf8').trim().split('\n');
  assert.equal(lines[0], 'id,total,tafqeet');
  assert.equal(lines[1], '1,1500.75,ألف وخمسمئة جنيه مصري وخمسة وسبعون قرشًا');
  assert.equal(lines[3], '3,oops,');
});
