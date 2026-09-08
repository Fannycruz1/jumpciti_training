export const ACCOUNT_TYPE_LABEL = {
  saving: 'Savings',
  checking: 'Checking',
};

// Mirrors CheckingAccount.OVERDRAFT_LIMIT_CENTS in bankapp_api/service.py.
// Display only — the API is the source of truth and enforces this limit
// server-side regardless of what this constant says.
export const CHECKING_OVERDRAFT_LIMIT_CENTS = 20_000; // $200.00
