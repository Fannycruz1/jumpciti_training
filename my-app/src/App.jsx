import { useState } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import Navbar from './components/Navbar'
import MobileMenu from './components/MobileMenu'
import RequireAuth from './components/RequireAuth'
import LoginPage from './pages/LoginPage'
import AccountsPage from './pages/AccountsPage'
import MyAccountsPage from './pages/MyAccountsPage'
import { useAuth } from './useAuth'
import { landingPathFor } from './lib/landing'
import './index.css'

function App() {
  const [open, setOpen] = useState(false);
  const { customer } = useAuth();

  return (
    <div>
      <Navbar open={open} setOpen={setOpen} />
      <MobileMenu open={open} />

      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route
          path="/accounts"
          element={
            <RequireAuth>
              <MyAccountsPage />
            </RequireAuth>
          }
        />
        <Route
          path="/admin/accounts"
          element={
            <RequireAuth role="admin">
              <AccountsPage />
            </RequireAuth>
          }
        />
        {/* Unknown URLs fall through by role, or to /login when there is no
            session (RequireAuth on the target route handles that redirect). */}
        <Route path="*" element={<Navigate to={landingPathFor(customer)} replace />} />
      </Routes>
    </div>
  )
};

export default App
