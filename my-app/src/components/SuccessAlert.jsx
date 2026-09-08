function SuccessAlert({ message }) {
  if (!message) return null;

  return (
    <div className="rounded-lg border border-emerald-500/30 bg-emerald-500/10 text-emerald-300 text-sm px-3 py-2">
      {message}
    </div>
  );
}

export default SuccessAlert;
