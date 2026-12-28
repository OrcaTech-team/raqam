#!/usr/bin/env node
import fs from 'node:fs';
import process from 'node:process';
import { tafqeet, numberToWords, parseAmount, CURRENCIES, CURRENCY_CODES } from './raqam.js';

const VERSION = '0.1.0';

const HELP = `raqam ${VERSION}

Arabic number to words for invoices and cheques.

Usage
  raqam <amount> [options]
  raqam --file amounts.csv [options]
  raqam currencies

Options
  --currency CODE   EGP | SAR | AED | USD (default EGP)
  --checks          wrap the result the way a cheque is written: فقط … لا غير
  --words           spell the number only, no currency
  --file FILE       read amounts from a CSV column
  --column NAME     column to read (default: the first column named amount, else the first column)
  --out FILE        write the result CSV here (default: stdout)
  --json            machine-readable output
  --help            this page
  --version         print the version

Examples
  raqam 1500.75 --currency EGP --checks
  raqam ٢٥٠٠ --currency SAR
  raqam --file invoices.csv --column total --currency AED --out out.csv
`;

function parse(argv) {
  const options = { _: [] };
  for (let index = 0; index < argv.length; index++) {
    const arg = argv[index];
    if (!arg.startsWith('--')) {
      options._.push(arg);
      continue;
    }
    const [key, inline] = arg.slice(2).split('=');
    if (['checks', 'words', 'json', 'help', 'version'].includes(key)) {
      options[key] = true;
      continue;
    }
    const value = inline ?? argv[++index];
    if (typeof value === 'undefined') throw new Error(`missing value for --${key}`);
    options[key] = value;
  }
  return options;
}

function splitCsvLine(line) {
  const fields = [];
  let current = '';
  let quoted = false;
  for (let index = 0; index < line.length; index++) {
    const char = line[index];
    if (quoted) {
      if (char === '"' && line[index + 1] === '"') {
        current += '"';
        index++;
      } else if (char === '"') quoted = false;
      else current += char;
      continue;
    }
    if (char === '"') quoted = true;
    else if (char === ',') {
      fields.push(current);
      current = '';
    } else current += char;
  }
  fields.push(current);
  return fields;
}

function quoteField(value) {
  return /[",\n]/.test(value) ? `"${value.replace(/"/g, '""')}"` : value;
}

function commandFile(options) {
  const text = fs.readFileSync(options.file, 'utf8').replace(/^\uFEFF/, '');
  const lines = text.split(/\r?\n/).filter((line) => line.trim().length > 0);
  if (lines.length === 0) throw new Error('the CSV file is empty');
  const header = splitCsvLine(lines[0]);
  const columnName = options.column ?? header.find((name) => /amount|total|value|مبلغ|قيمة|إجمالي/i.test(name)) ?? header[0];
  const columnIndex = header.indexOf(columnName);
  if (columnIndex < 0) throw new Error(`column ${columnName} not found in ${options.file}`);

  const rows = [];
  const errors = [];
  for (const [offset, line] of lines.slice(1).entries()) {
    const fields = splitCsvLine(line);
    const raw = fields[columnIndex];
    try {
      const amount = parseAmount(raw);
      fields.push(tafqeet(amount, { currency: options.currency ?? 'EGP', checks: Boolean(options.checks) }));
    } catch (error) {
      errors.push({ line: offset + 2, value: raw, error: error.message });
      fields.push('');
    }
    rows.push(fields);
  }

  const outHeader = [...header, 'tafqeet'];
  const csv = [outHeader, ...rows].map((fields) => fields.map(quoteField).join(',')).join('\n');
  if (options.out) fs.writeFileSync(options.out, `${csv}\n`);
  else process.stdout.write(`${csv}\n`);

  if (options.json) {
    process.stdout.write(
      `${JSON.stringify({ rows: rows.length, errors, out: options.out ?? null }, null, 2)}\n`
    );
  } else if (errors.length) {
    process.stderr.write(`${errors.length} row(s) could not be read:\n`);
    for (const error of errors) process.stderr.write(`  line ${error.line}: ${error.error}\n`);
  }
  return errors.length ? 1 : 0;
}

function main() {
  const options = parse(process.argv.slice(2));
  if (options.version) {
    process.stdout.write(`${VERSION}\n`);
    return 0;
  }
  const command = options._[0];

  if (options.help || (!command && !options.file)) {
    process.stdout.write(HELP);
    return command && !options.help ? 2 : 0;
  }

  if (command === 'currencies') {
    for (const code of CURRENCY_CODES) {
      const table = CURRENCIES[code];
      process.stdout.write(`${code}\t${table.name}\t${table.singular} / ${table.dual} / ${table.plural} / ${table.accusative}\n`);
    }
    return 0;
  }

  if (options.file) return commandFile(options);

  const currency = options.currency ?? 'EGP';
  const results = [];
  for (const raw of options._) {
    const amount = parseAmount(raw);
    const text = options.words ? numberToWords(Math.round(amount)) : tafqeet(amount, { currency, checks: Boolean(options.checks) });
    results.push({ amount, currency: options.words ? null : currency, text });
  }
  if (options.json) process.stdout.write(`${JSON.stringify(results.length === 1 ? results[0] : results, null, 2)}\n`);
  else for (const result of results) process.stdout.write(`${result.text}\n`);
  return 0;
}

try {
  process.exitCode = main();
} catch (error) {
  process.stderr.write(`${error.message}\n`);
  process.exitCode = 2;
}
