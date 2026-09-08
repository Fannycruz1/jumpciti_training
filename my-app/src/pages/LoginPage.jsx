import { Navigate } from 'react-router-dom'
import { useAuth } from '../useAuth'
import { landingPathFor } from '../lib/landing'
import BrandHeader from '../components/BrandHeader'
import LoginForm from '../components/LoginForm'

function LoginPage() {
  const { customer, loading } = useAuth();

  // Someone with a live session has no reason to see this form again.
  if (!loading && customer) {
    return <Navigate to={landingPathFor(customer)} replace />;
  }

  return (
    <div className="min-h-screen bg-navy flex items-center justify-center px-4">
      <div className="w-full max-w-sm rounded-xl border border-white/10 bg-navy-surface p-8">
        <BrandHeader />
        <LoginForm />
      </div>
    </div>
  );
}

export default LoginPage;
