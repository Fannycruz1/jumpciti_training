import { Link } from 'react-router-dom'
import { useAuth } from '../useAuth'
import { landingPathFor } from '../lib/landing'

function Navbar({ setOpen }) {
  const { customer, logout } = useAuth();

  return (
    <div className="flex justify-between items-center h-12 bg-slate-900 text-slate-50 px-4">
      <Link to={customer ? landingPathFor(customer) : '/login'} className="font-bold text-pink-200">
        Pinky Bank
      </Link>
      {/* Desktop Nav */}
      <div className="hidden sm:flex items-center gap-4 text-sm">
        {customer ? (
          <>
            <Link to="/accounts" className="hover:text-pink-200">My accounts</Link>
            {customer.role === 'admin' && (
              <Link to="/admin/accounts" className="hover:text-pink-200">All accounts</Link>
            )}
            <button onClick={logout} className="text-pink-300 hover:text-pink-200 cursor-pointer">
              Log out
            </button>
          </>
        ) : (
          <Link to="/login" className="hover:text-pink-200">Log In</Link>
        )}
      </div>
      <button className="text-xl cursor-pointer sm:hidden" onClick={() => setOpen(prev => !prev)}>=</button>
    </div>
  )
}

export default Navbar
