import { Link } from 'react-router-dom'
import { useAuth } from '../useAuth'

function MobileMenu({ open }) {
  const { customer, logout } = useAuth();

  return (
    open && (
      <div className="flex flex-col gap-2 bg-slate-900 text-white item-center p-4 sm:hidden">
        {customer ? (
          <>
            <Link to="/accounts">My accounts</Link>
            {customer.role === 'admin' && <Link to="/admin/accounts">All accounts</Link>}
            <button onClick={logout} className="text-left text-pink-300 cursor-pointer">
              Log out
            </button>
          </>
        ) : (
          <Link to="/login">Log In</Link>
        )}
      </div>
    )
  )
}

export default MobileMenu
