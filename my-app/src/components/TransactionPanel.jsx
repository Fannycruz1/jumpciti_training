import { useState } from 'react'
import AmountInput from './AmountInput'
import TransferForm from './TransferForm'
import ErrorAlert from './ErrorAlert'
import SuccessAlert from './SuccessAlert'
import { toCents, formatCents } from '../lib/money'

const TABS = [
  { id: 'deposit', label: 'Deposit' },
  { id: 'withdraw', label: 'Withdraw' },
  { id: 'transfer', label: 'Transfer' },
];

// Mount this with key={account.id} from the parent — switching accounts
// should reset the tab, amount, and any leftover error/success message
// rather than carrying them over to a different account's form.
function TransactionPanel({ otherAccounts, onDeposit, onWithdraw, onTransfer }) {
  const [tab, setTab] = useState('deposit');
  const [amount, setAmount] = useState('');
  const [toAccountId, setToAccountId] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const switchTab = (next) => {
    setTab(next);
    setAmount('');
    setToAccountId('');
    setError('');
    setSuccess('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    const cents = toCents(amount);
    if (cents == null) {
      setError('Enter a valid amount, like 25.00');
      return;
    }
    if (tab === 'transfer' && !toAccountId) {
      setError('Choose a destination account');
      return;
    }

    setSubmitting(true);
    try {
      if (tab === 'deposit') {
        await onDeposit(cents);
        setSuccess(`Deposited ${formatCents(cents)}`);
      } else if (tab === 'withdraw') {
        await onWithdraw(cents);
        setSuccess(`Withdrew ${formatCents(cents)}`);
      } else {
        await onTransfer(toAccountId, cents);
        setSuccess(`Transferred ${formatCents(cents)}`);
      }
      setAmount('');
      setToAccountId('');
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const noTransferTargets = tab === 'transfer' && otherAccounts.length === 0;

  return (
    <div className="rounded-xl border border-white/10 bg-navy-surface p-4">
      <div className="flex gap-1 rounded-lg bg-navy p-1">
        {TABS.map((t) => (
          <button
            key={t.id}
            type="button"
            onClick={() => switchTab(t.id)}
            className={`flex-1 rounded-md py-1.5 text-sm font-medium transition cursor-pointer ${
              tab === t.id ? 'bg-pink-400 text-navy' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      <form onSubmit={handleSubmit} className="mt-4 flex flex-col gap-4">
        <ErrorAlert message={error} />
        <SuccessAlert message={success} />

        {tab === 'transfer' ? (
          noTransferTargets ? (
            <p className="text-sm text-slate-400">
              You need a second account to transfer between your own accounts.
            </p>
          ) : (
            <TransferForm
              otherAccounts={otherAccounts}
              toAccountId={toAccountId}
              onToAccountChange={setToAccountId}
              amount={amount}
              onAmountChange={setAmount}
              disabled={submitting}
            />
          )
        ) : (
          <AmountInput label="Amount" value={amount} onChange={setAmount} disabled={submitting} />
        )}

        {!noTransferTargets && (
          <button
            type="submit"
            disabled={submitting}
            className="rounded-lg bg-pink-400 py-2 text-sm font-semibold text-navy hover:bg-pink-300 disabled:opacity-50 cursor-pointer"
          >
            {submitting ? 'Working…' : TABS.find((t) => t.id === tab).label}
          </button>
        )}
      </form>
    </div>
  );
}

export default TransactionPanel;
