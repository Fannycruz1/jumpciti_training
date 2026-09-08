import { useEffect, useMemo, useState } from 'react'
import { apiFetch } from '../api'
import { useAuth } from '../useAuth'
import { formatCents } from '../lib/money'
import { ACCOUNT_TYPE_LABEL } from '../lib/accountTypes'

function AccountsPage() {
  const { customer, logout } = useAuth();

  const [accounts, setAccounts] = useState(null);
  const [customers, setCustomers] = useState(null);
  const [error, setError] = useState('');
  const [query, setQuery] = useState('');

  useEffect(() => {
    let ignore = false;

    Promise.all([apiFetch('/accounts'), apiFetch('/customers')])
      .then(([accountsData, customersData]) => {
        if (ignore) return;
        setAccounts(accountsData);
        setCustomers(customersData);
      })
      .catch((err) => {
        if (!ignore) setError(err.message);
      });

    return () => { ignore = true; };
  }, []);

  // Accounts only store a username; look the display name up from the
  // customer list rather than storing a derived copy in state.
  const nameByUsername = useMemo(() => {
    if (!customers) return new Map();
    return new Map(customers.map((c) => [c.username, c.name]));
  }, [customers]);

  const visibleAccounts = useMemo(() => {
    if (!accounts) return [];
    const q = query.trim().toLowerCase();
    if (!q) return accounts;
    return accounts.filter((a) => {
      const name = nameByUsername.get(a.username) || '';
      return a.username.toLowerCase().includes(q) || name.toLowerCase().includes(q);
    });
  }, [accounts, nameByUsername, query]);

  const loading = accounts === null && !error;

  return (
    <div className="min-h-screen bg-navy px-4 py-10">
      <div className="mx-auto max-w-4xl">
        <header className="flex items-start justify-between gap-4">
          <div>
            <h1 className="text-xl font-bold text-slate-100">All accounts</h1>
            <p className="mt-1 text-sm text-slate-400">
              Signed in as {customer.name} ({customer.role})
            </p>
          </div>
          <button
            onClick={logout}
            className="text-sm text-pink-400 hover:text-pink-300 cursor-pointer whitespace-nowrap"
          >
            Log out
          </button>
        </header>

        <div className="mt-6 rounded-xl border border-white/10 bg-navy-surface">
          <div className="border-b border-white/10 p-4">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search by name or username"
              disabled={loading || !!error}
              className="w-full rounded-md border border-white/10 bg-navy px-3 py-2 text-sm text-slate-100 placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-pink-400 disabled:opacity-50"
            />
          </div>

          {error && (
            <p className="p-6 text-sm text-red-400">{error}</p>
          )}

          {loading && (
            <div className="animate-pulse divide-y divide-white/5">
              {[0, 1, 2].map((i) => (
                <div key={i} className="flex gap-4 p-4">
                  <div className="h-4 w-32 rounded bg-white/10" />
                  <div className="h-4 w-24 rounded bg-white/10" />
                  <div className="h-4 w-20 rounded bg-white/10" />
                </div>
              ))}
            </div>
          )}

          {!loading && !error && accounts.length === 0 && (
            <p className="p-6 text-sm text-slate-400">No accounts yet.</p>
          )}

          {!loading && !error && accounts.length > 0 && (
            visibleAccounts.length === 0 ? (
              <p className="p-6 text-sm text-slate-400">No accounts match "{query}".</p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="text-left text-slate-400">
                      <th className="px-4 py-3 font-medium">Customer</th>
                      <th className="px-4 py-3 font-medium">Username</th>
                      <th className="px-4 py-3 font-medium">Type</th>
                      <th className="px-4 py-3 font-medium">Branch</th>
                      <th className="px-4 py-3 text-right font-medium">Balance</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-white/5">
                    {visibleAccounts.map((a) => (
                      <tr key={a.id} className="text-slate-100">
                        <td className="px-4 py-3">{nameByUsername.get(a.username) || '—'}</td>
                        <td className="px-4 py-3 text-slate-400">{a.username}</td>
                        <td className="px-4 py-3">{ACCOUNT_TYPE_LABEL[a.accounttype] || a.accounttype}</td>
                        <td className="px-4 py-3 text-slate-400">{a.branch_id}</td>
                        <td className="px-4 py-3 text-right tabular-nums">
                          {formatCents(a.balance_cents)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )
          )}
        </div>
      </div>
    </div>
  );
}

export default AccountsPage
