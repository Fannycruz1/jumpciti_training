// The API speaks whole cents. Nothing in the app should do arithmetic on
// dollar amounts — convert at the edges only: toCents() on the way in from a
// form field, formatCents() on the way out to the screen.

const currency = new Intl.NumberFormat('en-US', {
  style: 'currency',
  currency: 'USD',
});

// Safe despite the division: the result is rendered immediately and never fed
// back into a calculation, so there is nothing for a rounding error to
// accumulate across.
export function formatCents(cents) {
  return currency.format(cents / 100);
}

// Accepts what a person actually types: "10", "10.5", "10.50", "1,234.56",
// with optional surrounding spaces or a leading $. Returns whole cents, or
// null when the input isn't a valid money amount — callers should treat null
// as "don't submit yet" rather than as zero.
//
// Parsed as text rather than with parseFloat(x) * 100, because that route is
// wrong for ordinary values: 1.15 * 100 is 114.99999999999999 in binary
// floating point, which truncates to a silently missing cent.
export function toCents(input) {
  const cleaned = String(input).trim().replace(/^\$/, '').replace(/,/g, '');
  if (cleaned === '') return null;

  const match = /^(\d*)(?:\.(\d{0,2}))?$/.exec(cleaned);
  if (!match) return null;

  const [, whole, fraction = ''] = match;
  if (whole === '' && fraction === '') return null;

  const dollars = whole === '' ? 0 : Number(whole);
  if (!Number.isSafeInteger(dollars)) return null;

  return dollars * 100 + Number(fraction.padEnd(2, '0'));
}
