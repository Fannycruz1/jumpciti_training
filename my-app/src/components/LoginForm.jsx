import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../useAuth'
import { landingPathFor } from '../lib/landing'
import InputField from './InputField'
import LoginButton from './LoginButton'
import ErrorAlert from './ErrorAlert'

function LoginForm() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const signedInCustomer = await login(username, password);
      // replace, so the back button doesn't return to the login form.
      navigate(landingPathFor(signedInCustomer), { replace: true });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-7">
      <ErrorAlert message={error} />

      <InputField
        label="Username"
        value={username}
        onChange={(e) => setUsername(e.target.value)}
        placeholder="Enter your username"
      />
      <InputField
        label="Password"
        type="password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        placeholder="Enter your password"
      />

      <div className="flex items-center justify-between text-sm">
        <label className="flex items-center gap-2 text-slate-400">
          <input
            type="checkbox"
            checked={rememberMe}
            onChange={(e) => setRememberMe(e.target.checked)}
            className="accent-pink-400"
          />
          Remember me
        </label>
        <a href="#" className="text-pink-400 hover:text-pink-300">
          Forgot password?
        </a>
      </div>

      <LoginButton loading={loading} />
    </form>
  );
}

export default LoginForm;
