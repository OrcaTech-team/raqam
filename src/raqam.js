/**
 * Arabic number-to-words (tafqeet / تفقيط) for invoices, cheques and receipts.
 *
 * The grammar rules implemented here are the standard ones for a counted noun:
 *   1        -> singular          جنيه واحد
 *   2        -> dual              جنيهان
 *   3..10    -> plural            ثلاثة جنيهات
 *   11..99   -> accusative sing.  أحد عشر جنيهًا
 *   100+     -> singular          مئة جنيه
 * A number that ends in a dual scale word takes the construct state:
 *   2000     -> ألفا جنيه            (not ألفان جنيه)
 *   2000000  -> مليونا جنيه
 */

const ONES = ['صفر', 'واحد', 'اثنان', 'ثلاثة', 'أربعة', 'خمسة', 'ستة', 'سبعة', 'ثمانية', 'تسعة'];

const TEENS = [
  'عشرة',
  'أحد عشر',
  'اثنا عشر',
  'ثلاثة عشر',
  'أربعة عشر',
  'خمسة عشر',
  'ستة عشر',
  'سبعة عشر',
  'ثمانية عشر',
  'تسعة عشر',
];

const TENS = {
  2: 'عشرون',
  3: 'ثلاثون',
  4: 'أربعون',
  5: 'خمسون',
  6: 'ستون',
  7: 'سبعون',
  8: 'ثمانون',
  9: 'تسعون',
};

const HUNDREDS = {
  1: 'مئة',
  2: 'مئتان',
  3: 'ثلاثمئة',
  4: 'أربعمئة',
  5: 'خمسمئة',
  6: 'ستمئة',
  7: 'سبعمئة',
  8: 'ثمانمئة',
  9: 'تسعمئة',
};

const SCALES = [
  { value: 1_000_000_000, one: 'مليار', two: 'ملياران', few: 'مليارات', many: 'مليارًا' },
  { value: 1_000_000, one: 'مليون', two: 'مليونان', few: 'ملايين', many: 'مليونًا' },
  { value: 1_000, one: 'ألف', two: 'ألفان', few: 'آلاف', many: 'ألفًا' },
];

export const CURRENCIES = {
  EGP: {
    code: 'EGP',
    name: 'الجنيه المصري',
    singular: 'جنيه مصري',
    dual: 'جنيهان مصريان',
    plural: 'جنيهات مصرية',
    accusative: 'جنيهًا مصريًا',
    sub: { singular: 'قرش', dual: 'قرشان', plural: 'قروش', accusative: 'قرشًا' },
  },
  SAR: {
    code: 'SAR',
    name: 'الريال السعودي',
    singular: 'ريال سعودي',
    dual: 'ريالان سعوديان',
    plural: 'ريالات سعودية',
    accusative: 'ريالًا سعوديًا',
    sub: { singular: 'هللة', dual: 'هللتان', plural: 'هللات', accusative: 'هللة' },
  },
  AED: {
    code: 'AED',
    name: 'الدرهم الإماراتي',
    singular: 'درهم إماراتي',
    dual: 'درهمان إماراتيان',
    plural: 'دراهم إماراتية',
    accusative: 'درهمًا إماراتيًا',
    sub: { singular: 'فلس', dual: 'فلسان', plural: 'فلوس', accusative: 'فلسًا' },
  },
  USD: {
    code: 'USD',
    name: 'الدولار الأمريكي',
    singular: 'دولار أمريكي',
    dual: 'دولاران أمريكيان',
    plural: 'دولارات أمريكية',
    accusative: 'دولارًا أمريكيًا',
    sub: { singular: 'سنت', dual: 'سنتان', plural: 'سنتات', accusative: 'سنتًا' },
  },
};

export const CURRENCY_CODES = Object.keys(CURRENCIES);

function groupToWords(value) {
  const parts = [];
  const hundreds = Math.floor(value / 100);
  const rest = value % 100;

  if (hundreds) parts.push(HUNDREDS[hundreds]);

  if (rest) {
    if (rest < 10) parts.push(ONES[rest]);
    else if (rest < 20) parts.push(TEENS[rest - 10]);
    else {
      const tens = Math.floor(rest / 10);
      const ones = rest % 10;
      parts.push(ones ? `${ONES[ones]} و${TENS[tens]}` : TENS[tens]);
    }
  }

  return parts.join(' و');
}

/**
 * The scale word follows the same counted-noun rules as the currency:
 * three thousands, eleven thousands, but a hundred thousand.
 */
function scaleWord(count, scale) {
  if (count === 1) return scale.one;
  if (count === 2) return scale.two;
  const form = nounForm(count, { singular: scale.one, dual: scale.two, plural: scale.few, accusative: scale.many });
  return `${groupToWords(count)} ${form}`;
}

/** Spells a non-negative integer in Modern Standard Arabic. */
export function numberToWords(value) {
  if (!Number.isInteger(value) || value < 0) throw new Error('numberToWords takes a non-negative integer');
  if (value === 0) return ONES[0];

  const parts = [];
  let remaining = value;
  for (const scale of SCALES) {
    const count = Math.floor(remaining / scale.value);
    if (!count) continue;
    parts.push(scaleWord(count, scale));
    remaining -= count * scale.value;
  }
  if (remaining) parts.push(groupToWords(remaining));
  return parts.join(' و');
}

const CONSTRUCT_ENDINGS = [
  ['مئتان', 'مئتا'],
  ['ألفان', 'ألفا'],
  ['مليونان', 'مليونا'],
  ['ملياران', 'مليارا'],
  ['ألفًا', 'ألف'],
  ['مليونًا', 'مليون'],
  ['مليارًا', 'مليار'],
];

/** Puts the final word into the construct state, the shape a counted noun needs. */
function constructForm(words) {
  for (const [from, to] of CONSTRUCT_ENDINGS) {
    if (words.endsWith(from)) return words.slice(0, words.length - from.length) + to;
  }
  return words;
}

/**
 * Picks the form of a counted noun for a given integer, following the rules in
 * the file header. `forms` carries singular/dual/plural/accusative.
 */
export function nounForm(count, forms) {
  if (count === 0) return forms.singular;
  if (count === 1) return `${forms.singular} واحد`;
  if (count === 2) return forms.dual;
  const lastTwo = count % 100;
  if (lastTwo >= 3 && lastTwo <= 10) return forms.plural;
  if (lastTwo >= 11 && lastTwo <= 99) return forms.accusative;
  return forms.singular;
}

/**
 * Tafqeet: an amount to Arabic words with its currency.
 *
 * @param {number} amount
 * @param {{currency?: string, checks?: boolean}} options
 * @returns {string} e.g. "ألف وخمسمئة جنيه مصري وخمسون قرشًا"
 */
export function tafqeet(amount, { currency = 'EGP', checks = false } = {}) {
  const table = CURRENCIES[currency];
  if (!table) throw new Error(`unknown currency ${currency} (use ${CURRENCY_CODES.join(', ')})`);
  if (typeof amount !== 'number' || !Number.isFinite(amount)) throw new Error('amount must be a finite number');
  if (amount < 0) throw new Error('amount must not be negative');

  const rounded = Math.round(amount * 100) / 100;
  let whole = Math.floor(rounded);
  let fraction = Math.round((rounded - whole) * 100);
  if (fraction === 100) {
    whole += 1;
    fraction = 0;
  }

  const parts = [];

  if (whole === 1) parts.push(`${table.singular} واحد`);
  else if (whole === 2) parts.push(table.dual);
  else if (whole > 2) parts.push(`${constructForm(numberToWords(whole))} ${nounForm(whole, table)}`);
  if (fraction === 1) parts.push(`${table.sub.singular} واحد`);
  else if (fraction === 2) parts.push(table.sub.dual);
  else if (fraction > 2) parts.push(`${numberToWords(fraction)} ${nounForm(fraction, table.sub)}`);
  if (parts.length === 0) parts.push(`صفر ${table.singular}`);

  const text = parts.join(' و');
  return checks ? `فقط ${text} لا غير` : text;
}

/** Parses an amount that may carry Arabic-Indic digits, spaces or thousands separators. */
export function parseAmount(input) {
  const normalized = String(input)
    .replace(/[\u0660-\u0669]/g, (digit) => String(digit.charCodeAt(0) - 0x0660))
    .replace(/[\u06F0-\u06F9]/g, (digit) => String(digit.charCodeAt(0) - 0x06f0))
    .replace(/[,\s\u00A0]/g, '')
    .replace(/٫/g, '.');
  const value = Number(normalized);
  if (!Number.isFinite(value)) throw new Error(`not an amount: ${input}`);
  return value;
}
