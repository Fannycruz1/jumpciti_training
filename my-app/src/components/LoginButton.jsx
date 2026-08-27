function LoginButton({ onClick, disabled, loading }) {
  return (
    <button
      type="submit"
      onClick={onClick}
      disabled={disabled || loading}
      className="w-full rounded-lg bg-pink-300 text-navy font-semibold py-2 transition-colors hover:bg-pink-400 disabled:bg-pink-500/40 disabled:text-navy/60 disabled:cursor-not-allowed"
    >
      {loading ? 'Signing in...' : 'Sign In'}
    </button>
  );
}

export default LoginButton;
