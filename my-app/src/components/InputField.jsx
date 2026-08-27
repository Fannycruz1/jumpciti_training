function InputField({ label, type = 'text', value, onChange, placeholder }) {
  return (
    <div className="flex flex-col gap-1">
      <label className="text-sm text-slate-400">{label}</label>
      <input
        type={type}
        value={value}
        onChange={onChange}
        placeholder={placeholder}
        className="rounded-lg border border-white/10 bg-navy text-slate-100 px-3 py-2 outline-none focus:ring-2 focus:ring-pink-400 focus:border-pink-400"
      />
    </div>
  );
}

export default InputField;
