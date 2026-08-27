function ErrorAlert({ message }) {
  if (!message) return null;

  return (
    <div className="rounded-lg border border-red-500/30 bg-red-500/10 text-red-300 text-sm px-3 py-2">
      {message}
    </div>
  );
}

export default ErrorAlert;
