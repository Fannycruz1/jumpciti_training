import AmountInput from './AmountInput'
import { formatCents } from '../lib/money'
import { ACCOUNT_TYPE_LABEL } from '../lib/accountTypes'

// Destination is a dropdown of the caller's own other accounts, not a typed
// account ID — transfers are scoped to accounts you own, so there is no
// recipient to look up and nothing to type wrong.
function TransferForm({ otherAccounts, toAccountId, onToAccountChange, amount, onAmountChange, disabled }) {
  return (
    <>
      <div className="flex flex-col gap-1">
        <label className="text-sm text-slate-400">To account</label>
        <select
          value={toAccountId}
          onChange={(e) => onToAccountChange(e.target.value)}
          disabled={disabled}
          className="rounded-lg border border-white/10 bg-navy text-slate-100 px-3 py-2 outline-none focus:ring-2 focus:ring-pink-400 focus:border-pink-400 disabled:opacity-50"
        >
          <option value="" disabled>Select an account</option>
          {otherAccounts.map((a) => (
            <option key={a.id} value={a.id}>
              {ACCOUNT_TYPE_LABEL[a.accounttype] || a.accounttype} — {formatCents(a.balance_cents)}
            </option>
          ))}
        </select>
      </div>
      <AmountInput label="Amount" value={amount} onChange={onAmountChange} disabled={disabled} />
    </>
  );
}

export default TransferForm;
