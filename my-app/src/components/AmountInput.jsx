// Filters keystrokes to digits/decimal separators only, so a typo can't leave
// letters sitting in the field — but the real validation (is this a well-formed
// amount at all?) happens once, at submit, via lib/money's toCents.
function AmountInput({ label, value, onChange, disabled, placeholder = '0.00' }) {
  return (
    <div className="flex flex-col gap-1">
      <label className="text-sm text-slate-400">{label}</label>
      <div className="flex items-center gap-1 rounded-lg border border-white/10 bg-navy px-3 py-2 focus-within:ring-2 focus-within:ring-pink-400 focus-within:border-pink-400">
        <span className="text-slate-500">$</span>
        <input
          type="text"
          inputMode="decimal"
          value={value}
          onChange={(e) => onChange(e.target.value.replace(/[^0-9.,]/g, ''))}
          placeholder={placeholder}
          disabled={disabled}
          className="w-full bg-transparent text-slate-100 outline-none placeholder:text-slate-500 disabled:opacity-50"
        />
      </div>
    </div>
  );
}

export default AmountInput;
