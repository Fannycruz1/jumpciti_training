import BrandHeader from './BrandHeader'
import LoginForm from './LoginForm'

function LoginPage() {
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
