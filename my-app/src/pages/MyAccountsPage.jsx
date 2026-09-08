import { useCallback, useEffect, useState } from 'react'
import { apiFetch } from '../api'
import { useAuth } from '../useAuth'
import AccountCard from '../components/AccountCard'
import TransactionPanel from '../components/TransactionPanel'
import TransactionHistory from '../components/TransactionHistory'

function MyAccountsPage() {
  const { customer, logout } = useAuth();

  const [accounts, setAccounts] = useState(null);
  const [accountsError, setAccountsError] = useState('');
  const [selectedId, setSelectedId] = useState(null);

  // Tagged with the account it belongs to, rather than reset to null up
  // front on every switch — that reset would be a setState call made
  // synchronously inside the effect below, which React flags as a smell
  // (it can cascade renders). Comparing accountId to selectedId gets the
  // same "show a skeleton while switching" behavior without it: the effect
  // only ever calls loadTransactions, and every setState happens inside its
  // then/catch, once the fetch actually resolves.
  const [transactionsState, setTransactionsState] = useState({ accountId: null, data: null, error: '' });

  useEffect(() => {
    let ignore = false;

    apiFetch('/accounts/me')
      .then((data) => {
        if (ignore) return;
        setAccounts(data);
        if (data.length > 0) setSelectedId(data[0].id);
      })
      .catch((err) => { if (!ignore) setAccountsError(err.message); });

    return () => { ignore = true; };
  }, []);

  const loadTransactions = useCallback((accountId) => {
    if (!accountId) return;
    apiFetch(`/accounts/${accountId}/transactions`)
      .then((data) => setTransactionsState({ accountId, data, error: '' }))
      .catch((err) => setTransactionsState({ accountId, data: null, error: err.message }));
  }, []);

  useEffect(() => {
    loadTransactions(selectedId);
  }, [selectedId, loadTransactions]);

  const transactionsLoading = transactionsState.accountId !== selectedId;
  const transactions = transactionsLoading ? null : transactionsState.data;
  const transactionsError = transactionsLoading ? '' : transactionsState.error;

  const replaceAccount = (updated) => {
    setAccounts((prev) => prev.map((a) => (a.id === updated.id ? updated : a)));
  };

  // Each handler re-fetches history after a successful write rather than
  // building the new row locally — the API is the only place that knows the
  // real balance_after_cents and created_at, and re-fetching means the UI
  // can never drift from what actually got committed.
  const handleDeposit = async (amountCents) => {
    const updated = await apiFetch(`/accounts/${selectedId}/deposit`, {
      method: 'POST',
      body: JSON.stringify({ amount_cents: amountCents }),
    });
    replaceAccount(updated);
    loadTransactions(selectedId);
  };

  const handleWithdraw = async (amountCents) => {
    const updated = await apiFetch(`/accounts/${selectedId}/withdraw`, {
      method: 'POST',
      body: JSON.stringify({ amount_cents: amountCents }),
    });
    replaceAccount(updated);
    loadTransactions(selectedId);
  };

  const handleTransfer = async (toAccountId, amountCents) => {
    const { from_account, to_account } = await apiFetch(`/accounts/${selectedId}/transfer`, {
      method: 'POST',
      body: JSON.stringify({ to_account_id: toAccountId, amount_cents: amountCents }),
    });
    replaceAccount(from_account);
    replaceAccount(to_account);
    loadTransactions(selectedId);
  };

  const loading = accounts === null && !accountsError;
  const selectedAccount = accounts?.find((a) => a.id === selectedId) || null;
  const otherAccounts = accounts?.filter((a) => a.id !== selectedId) || [];

  return (
    <div className="min-h-screen bg-navy px-4 py-10">
      <div className="mx-auto max-w-4xl">
        <header className="flex items-start justify-between gap-4">
          <div>
            <h1 className="text-xl font-bold text-slate-100">My accounts</h1>
            <p className="mt-1 text-sm text-slate-400">Signed in as {customer.name}</p>
          </div>
          <button
            onClick={logout}
            className="text-sm text-pink-400 hover:text-pink-300 cursor-pointer whitespace-nowrap"
          >
            Log out
          </button>
        </header>

        {accountsError && (
          <p className="mt-6 text-sm text-red-400">{accountsError}</p>
        )}

        {loading && (
          <div className="mt-6 grid gap-4 sm:grid-cols-2 animate-pulse">
            {[0, 1].map((i) => (
              <div key={i} className="h-28 rounded-xl border border-white/10 bg-navy-surface" />
            ))}
          </div>
        )}

        {!loading && !accountsError && accounts.length === 0 && (
          <p className="mt-6 text-sm text-slate-400">
            You don't have any accounts yet. Contact your branch to open one.
          </p>
        )}

        {!loading && !accountsError && accounts.length > 0 && (
          <>
            <div className="mt-6 grid gap-4 sm:grid-cols-2">
              {accounts.map((a) => (
                <AccountCard
                  key={a.id}
                  account={a}
                  selected={a.id === selectedId}
                  onSelect={setSelectedId}
                />
              ))}
            </div>

            {selectedAccount && (
              <div className="mt-6 grid gap-6 lg:grid-cols-2">
                {/* Remounts on account switch so tab/amount/error state
                    doesn't leak from one account's form into another's. */}
                <TransactionPanel
                  key={selectedAccount.id}
                  otherAccounts={otherAccounts}
                  onDeposit={handleDeposit}
                  onWithdraw={handleWithdraw}
                  onTransfer={handleTransfer}
                />

                <div className="rounded-xl border border-white/10 bg-navy-surface">
                  <h2 className="border-b border-white/10 p-4 text-sm font-semibold text-slate-100">
                    Recent activity
                  </h2>
                  <TransactionHistory
                    transactions={transactions}
                    loading={transactionsLoading}
                    error={transactionsError}
                  />
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}

export default MyAccountsPage;
