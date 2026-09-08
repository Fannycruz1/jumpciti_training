import { formatCents } from '../lib/money'
import { ACCOUNT_TYPE_LABEL, CHECKING_OVERDRAFT_LIMIT_CENTS } from '../lib/accountTypes'

function AccountCard({ account, selected, onSelect }) {
  const isChecking = account.accounttype === 'checking';
  const availableCents = isChecking
    ? account.balance_cents + CHECKING_OVERDRAFT_LIMIT_CENTS
    : account.balance_cents;

  return (
    <button
      type="button"
      onClick={() => onSelect(account.id)}
      className={`w-full text-left rounded-xl border p-4 transition cursor-pointer ${
        selected
          ? 'border-pink-400 bg-navy-surface ring-1 ring-pink-400'
          : 'border-white/10 bg-navy-surface hover:border-white/20'
      }`}
    >
      <div className="flex items-center justify-between">
        <span className="text-sm font-medium text-slate-100">
          {ACCOUNT_TYPE_LABEL[account.accounttype] || account.accounttype}
        </span>
        <span className="text-xs text-slate-500">Branch {account.branch_id}</span>
      </div>
      <div className="mt-2 text-2xl font-bold text-slate-100 tabular-nums">
        {formatCents(account.balance_cents)}
      </div>
      {isChecking && (
        <div className="mt-1 text-xs text-slate-500">
          Up to {formatCents(availableCents)} available with overdraft
        </div>
      )}
    </button>
  );
}

export default AccountCard;
