import { formatCents } from '../lib/money'

const KIND_LABEL = {
  deposit: 'Deposit',
  withdrawal: 'Withdrawal',
  transfer_in: 'Transfer received',
  transfer_out: 'Transfer sent',
};

// deposit/transfer_in add money to this account; withdrawal/transfer_out
// remove it. Drives the sign and color of each row.
const CREDIT_KINDS = new Set(['deposit', 'transfer_in']);

const dateFormat = new Intl.DateTimeFormat('en-US', {
  month: 'short',
  day: 'numeric',
  hour: 'numeric',
  minute: '2-digit',
});

function TransactionHistory({ transactions, loading, error }) {
  if (error) {
    return <p className="p-4 text-sm text-red-400">{error}</p>;
  }

  if (loading) {
    return (
      <div className="animate-pulse divide-y divide-white/5">
        {[0, 1, 2].map((i) => (
          <div key={i} className="flex items-center justify-between gap-4 p-4">
            <div className="h-3 w-28 rounded bg-white/10" />
            <div className="h-3 w-16 rounded bg-white/10" />
          </div>
        ))}
      </div>
    );
  }

  if (!transactions || transactions.length === 0) {
    return <p className="p-4 text-sm text-slate-400">No activity yet.</p>;
  }

  return (
    <div className="divide-y divide-white/5">
      {transactions.map((t) => {
        const credit = CREDIT_KINDS.has(t.kind);
        return (
          <div key={t.id} className="flex items-center justify-between gap-4 p-4 text-sm">
            <div>
              <div className="text-slate-100">{KIND_LABEL[t.kind] || t.kind}</div>
              <div className="text-xs text-slate-500">{dateFormat.format(new Date(t.created_at))}</div>
            </div>
            <div className="text-right">
              <div className={`tabular-nums ${credit ? 'text-emerald-400' : 'text-red-400'}`}>
                {credit ? '+' : '-'}{formatCents(t.amount_cents)}
              </div>
              <div className="text-xs text-slate-500 tabular-nums">
                Balance {formatCents(t.balance_after_cents)}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}

export default TransactionHistory;
