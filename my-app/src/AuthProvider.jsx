import { useEffect, useState } from 'react'
import { apiFetch } from './api'
import { AuthContext } from './useAuth'

export function AuthProvider({ children }) {
  const [customer, setCustomer] = useState(null);
  // Starts true so guards wait for the session check instead of briefly
  // deciding the user is logged out on every page load.
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let ignore = false;

    // The cookie is invisible to JavaScript, so asking the API who we are is
    // the only way to restore a session after a refresh.
    apiFetch('/me')
      .then((data) => { if (!ignore) setCustomer(data); })
      .catch(() => { if (!ignore) setCustomer(null); })
      .finally(() => { if (!ignore) setLoading(false); });

    return () => { ignore = true; };
  }, []); 

  const login = async (username, password) => {
    const data = await apiFetch('/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    });
    setCustomer(data);
    return data;
  };

  const logout = async () => {
    try {
      await apiFetch('/logout', { method: 'POST' });
    } finally {
      setCustomer(null);
    }
  };

  return (
    <AuthContext.Provider value={{ customer, loading, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}
