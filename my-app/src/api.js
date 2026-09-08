const BASE = import.meta.env.VITE_API_BASE;

// Every call needs credentials so the browser sends the httpOnly session
// cookie the API set at login. Nothing here reads the token itself — it isn't
// readable from JavaScript, which is the point.
export async function apiFetch(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    credentials: 'include',
    ...options,
    headers: { 'Content-Type': 'application/json', ...options.headers },
  });

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    const error = new Error(body.detail || `Request failed (${res.status})`);
    error.status = res.status;
    throw error;
  }

  return res.status === 204 ? null : res.json();
}
