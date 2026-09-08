// Where a signed-in customer belongs by default. An admin can still open
// /accounts directly (an admin may hold a personal account too), so this only
// decides the default destination, not who is allowed where — RequireAuth
// still owns that.
export function landingPathFor(customer) {
  return customer?.role === 'admin' ? '/admin/accounts' : '/accounts';
}
