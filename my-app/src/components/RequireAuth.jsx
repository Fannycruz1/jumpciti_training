import { Navigate } from 'react-router-dom'
import { useAuth } from '../useAuth'

// Mirrors the API's own rules: no session is a 401 (go log in), wrong role is
// a 403 (logging in again won't help, so say so instead of redirecting).
function RequireAuth({ role, children }) {
  const { customer, loading } = useAuth();

  // Checked first — otherwise every refresh flashes the login page while the
  // /me request is still in flight.
  if (loading) {
    return (
      <div className="min-h-screen bg-navy flex items-center justify-center text-slate-400">
        Checking your session...
      </div>
    );
  }

  if (!customer) {
    return <Navigate to="/login" replace />;
  }

  if (role && customer.role !== role) {
    return (
      <div className="min-h-screen bg-navy flex items-center justify-center px-4">
        <p className="text-slate-100">
          You need {role} access to view this page.
        </p>
      </div>
    );
  }

  return children;
}

export default RequireAuth
